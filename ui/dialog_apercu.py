"""Modal dialog — Mood storyboard : voir, naviguer, générer des variations."""

import os
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QWidget, QProgressBar, QSizePolicy, QFrame, QTextEdit,
    QComboBox, QSpinBox, QCheckBox,
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QThread
from core.i18n import translate
from PyQt6.QtGui import QPixmap
from ui.styles import CP, PANDORA_STYLESHEET
import core.storyboard as sb_api


def _btn(text: str, accent: bool = False, danger: bool = False) -> QPushButton:
    b = QPushButton(text)
    b.setFixedHeight(36)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    if accent:
        b.setStyleSheet(
            f"QPushButton{{background:{CP['accent']};color:#07080f;"
            f"border:none;border-radius:8px;font-size:11px;font-weight:700;padding:0 14px;}}"
            f"QPushButton:hover{{background:#6eded6;}}"
            f"QPushButton:disabled{{background:{CP['bg3']};color:{CP['text_dim']};}}"
        )
    elif danger:
        b.setStyleSheet(
            f"QPushButton{{background:transparent;color:{CP['red']};"
            f"border:1px solid {CP['red']};border-radius:8px;"
            f"font-size:11px;font-weight:700;padding:0 14px;}}"
            f"QPushButton:hover{{background:rgba(255,79,106,0.12);}}"
        )
    else:
        b.setStyleSheet(
            f"QPushButton{{background:transparent;color:{CP['text_secondary']};"
            f"border:1px solid {CP['border']};border-radius:8px;"
            f"font-size:11px;font-weight:700;padding:0 14px;}}"
            f"QPushButton:hover{{background:{CP['bg3']};color:{CP['text_primary']};}}"
            f"QPushButton:disabled{{color:{CP['text_dim']};border-color:{CP['bg3']};}}"
        )
    return b


# Le choix du MOTEUR se fait désormais DANS la fenêtre Mood (combo au-dessus du
# prompt) : le prompt affiché est écrit dans la grammaire du moteur sélectionné, donc
# le moteur doit être connu AVANT de générer, pas au moment du clic. L'ancienne
# fenêtre intermédiaire `choose_mood_engine` a été retirée (demande Matthieu
# 2026-07-25).


class _MoodPromptWorker(QThread):
    """Compose le prompt final IMAGE du Mood. Repli déterministe garanti.

    `done` et jamais `finished` : `finished` masquerait le signal natif de
    QThread. Une seule chose est interdite — ne rien émettre : une branche muette
    laisserait la mention « composition… » affichée pour toujours.
    """

    done = pyqtSignal(str, bool, str, bool)   # (prompt, composé, raison, du_cache)

    def __init__(self, shot: dict, style: str, engine: str,
                 building_ref: str, is_mapping: bool, fresh: bool = False,
                 cache_only: bool = False):
        super().__init__()
        self._shot   = shot or {}
        self._style  = style or ""
        self._engine = engine or ""
        self._bref   = building_ref or ""
        self._mapping = bool(is_mapping)
        self._fresh   = bool(fresh)
        # Recomposition automatique décochée : lire le cache, JAMAIS d'appel IA.
        self._cache_only = bool(cache_only)

    def run(self):
        """Délègue à `api.apercu.compose_mood_prompt` — le MÊME chemin que le lot.

        Y compris son cache sur disque : refermer puis rouvrir la fenêtre ne doit
        pas repayer un aller-retour IA quand rien n'a changé dans le plan.
        """
        try:
            from api.apercu import compose_mood_prompt
            _p, _ok, _why, _cache = compose_mood_prompt(
                self._shot, self._style, self._engine, self._bref,
                is_mapping=self._mapping, force_fresh=self._fresh,
                cache_only=self._cache_only)
            self.done.emit(_p, _ok, _why, _cache)
        except Exception as exc:
            self.done.emit("", False, str(exc)[:200], False)


class _RaccordWorker(QThread):
    """Analyse de raccord d'UN plan (core/mood_raccord) hors du thread UI.
    `done` et jamais `finished` (signal natif) ; émet TOUJOURS un dict."""

    done = pyqtSignal(dict)

    def __init__(self, shot: dict):
        super().__init__()
        self._shot = dict(shot or {})

    def run(self):
        try:
            from core import mood_raccord as _mrc
            self.done.emit(_mrc.analyze(self._shot, model=_mrc.DEFAULT_MODEL))
        except Exception as exc:
            self.done.emit({"status": "erreur", "reason_fr": str(exc)[:160]})


class _StartImageWorker(QThread):
    """Génère l'image de DÉPART (état 0) du premier plan — chaîne d'images.

    Passe par `api.apercu.run_start_image`, le MÊME chemin que le lot
    (spec Matthieu 2026-07-30). `done` et jamais `finished` (signal natif).
    Émet TOUJOURS : "" si échec — une branche muette gèlerait la barre.
    """

    done = pyqtSignal(str)   # chemin du sidecar ("" si échec)

    def __init__(self, shot: dict, style: str, options: dict | None = None):
        super().__init__()
        self._shot    = shot or {}
        self._style   = style or ""
        self._options = dict(options or {})

    def run(self):
        try:
            from api.apercu import run_start_image, _resolve_building_ref
            from core.config import load_config
            key = load_config().get("api_key", "").strip()
            self.done.emit(run_start_image(
                self._shot, self._style, key, lambda *_: None,
                _resolve_building_ref(), options=self._options) or "")
        except Exception:
            self.done.emit("")


class MoodDialog(QDialog):
    apercu_changed = pyqtSignal(str, str)   # shot_id, active_image_path

    def __init__(self, parent, shot: dict):
        super().__init__(parent)
        # COPIE : on y pose des clés transitoires (cases des références, mood du
        # plan précédent) que l'envoi, le compositeur et l'encart lisent tous les
        # trois (core/mood_refs) ; elles ne doivent jamais toucher la ligne du
        # storyboard, ni le disque (save_shot les retire de toute façon).
        self._shot        = dict(shot)
        self._shot["_ref_opts"] = {"chars": True, "decor": True, "props": True,
                                   "vehicles": True, "hmc": True, "floor_plan": True}
        self._raccord_worker = None
        self._paths: list[str] = []
        self._active_idx  = 0
        self._current_idx = 0
        self._worker      = None
        self._pulse_timer = QTimer(self)
        self._pulse_val   = 0
        self._pulse_dir   = 1
        # Le prompt a-t-il été retouché à la main ? Si oui, changer de moteur
        # ADAPTE le texte de l'utilisateur au lieu de l'écraser.
        self._prompt_dirty  = False
        self._prompt_quiet  = False   # garde anti-boucle sur setPlainText()
        # Composition IA du prompt final (2026-07-27). Le cache évite de repayer
        # un aller-retour quand on rouvre le même plan sans rien changer.
        self._compose_worker = None
        self._compose_cache: dict = {}
        self._compose_why    = ""
        self._compose_done   = False
        self._compose_from_cache = False
        # Posé par « Réinitialiser » : la PROCHAINE composition ignore le cache
        # (un refus mémorisé doit pouvoir être retenté). Consommé par
        # _start_compose, un seul envoi.
        self._compose_fresh  = False
        # Recomposition automatique décochée (04/10/2026) : la prochaine
        # composition ne fait que LIRE le cache ; consommé par _start_compose.
        self._compose_cache_only = False
        self._compose_off_note   = False
        # Barre de chargement de la composition : pulsation MANUELLE, comme la
        # barre de génération — le mode indéterminé de Qt ne s'anime pas
        # toujours avec un chunk stylé. Timer dédié : celui de la génération
        # est arrêté par _stop_loading, qui ne doit pas geler cette barre-ci.
        self._composing          = False
        self._compose_pulse      = QTimer(self)
        self._compose_pulse.setInterval(25)
        self._compose_pulse.timeout.connect(self._compose_pulse_step)
        self._compose_pulse_val  = 0
        self._compose_pulse_dir  = 1
        self._compose_timer  = QTimer(self)
        self._compose_timer.setSingleShot(True)
        self._compose_timer.setInterval(250)
        self._compose_timer.timeout.connect(self._start_compose)

        n = shot.get("number", "?")
        title_text = (shot.get("scene_title") or "")[:60]
        self.setWindowTitle(f"Mood — Plan {n}")
        self.setStyleSheet(PANDORA_STYLESHEET + f"QDialog{{background:{CP['bg1']};}}")
        from ui.widgets import fit_dialog_to_screen
        fit_dialog_to_screen(self, 0.70, 0.92, 760, 580)
        self.setModal(True)

        self._load()
        self._build_ui(n, title_text)
        self._refresh()

        from core.i18n import retranslate_widget
        retranslate_widget(self)

    # ── Data ──────────────────────────────────────────────────────────────────

    def _load(self):
        data = sb_api.load_apercus(self._shot["id"])
        self._paths = [p for p in data.get("paths", []) if os.path.isfile(p)]
        self._active_idx = min(
            data.get("active_idx", 0), max(0, len(self._paths) - 1)
        )
        self._current_idx = self._active_idx

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self, plan_num, title_text: str):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(10)

        # ── Titre ─────────────────────────────────────────────────────────────
        hdr = QHBoxLayout()
        lbl_title = QLabel(
            f"Plan {plan_num}  ·  {title_text}" if title_text else f"Plan {plan_num}"
        )
        lbl_title.setStyleSheet(
            f"color:{CP['text_primary']};font-size:14px;font-weight:700;background:transparent;"
        )
        hdr.addWidget(lbl_title, 1)
        btn_close = _btn("Fermer")
        btn_close.clicked.connect(self.accept)
        hdr.addWidget(btn_close)
        root.addLayout(hdr)

        # ── Bandeau description (déroulant) ───────────────────────────────────
        desc_frame = QFrame()
        desc_frame.setStyleSheet(
            f"QFrame{{background:rgba(78,205,196,0.07);border:1px solid rgba(78,205,196,0.22);"
            f"border-radius:8px;}}"
        )
        desc_lay = QVBoxLayout(desc_frame)
        desc_lay.setContentsMargins(14, 8, 14, 8)
        desc_lay.setSpacing(4)

        desc_title = QPushButton("▶  Qu'est-ce qu'un Mood ?")
        desc_title.setCheckable(True)
        desc_title.setChecked(False)
        desc_title.setCursor(Qt.CursorShape.PointingHandCursor)
        desc_title.setStyleSheet(
            f"QPushButton{{color:{CP['accent']};font-size:11px;font-weight:700;"
            f"background:transparent;border:none;text-align:left;padding:0;}}"
            f"QPushButton:hover{{color:#6eded6;}}"
        )
        desc_lay.addWidget(desc_title)

        desc_body = QLabel(
            "Teste le prompt et l'ambiance du plan avant de lancer Seedance 2.0. "
            "L'image est générée à partir du prompt Seedance, de la valeur de plan, "
            "la focale, l'axe caméra, le mouvement, le lieu, l'heure et le style visuel du film. "
            "Ce n'est pas une pré-visualisation fidèle — c'est un outil pour valider "
            "l'atmosphère, l'éclairage et le prompt. Une fois validée, l'image active "
            "pourra être injectée comme référence dans Seedance 2.0."
        )
        desc_body.setWordWrap(True)
        desc_body.setStyleSheet(
            f"color:{CP['text_secondary']};font-size:10px;line-height:1.5;"
            f"background:transparent;border:none;"
        )
        desc_body.setVisible(False)
        desc_lay.addWidget(desc_body)

        def _toggle_desc(checked: bool):
            desc_body.setVisible(checked)
            desc_title.setText(
                "▼  Qu'est-ce qu'un Mood ?" if checked else "▶  Qu'est-ce qu'un Mood ?"
            )
        desc_title.toggled.connect(_toggle_desc)
        root.addWidget(desc_frame)

        # ── Zone prompt modifiable ─────────────────────────────────────────────
        # Sections REPLIABLES Prompt / Prévisualisation (demande Matthieu
        # 2026-07-30) : replier l'aperçu déploie le prompt EN GRAND — il se
        # relit sans défiler. Fenêtre PARTAGÉE → le Cinéma en profite tel quel.
        def _fold_btn(text):
            b = QPushButton("▼  " + translate(text))
            b.setCheckable(True)
            b.setChecked(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setStyleSheet(
                f"QPushButton{{color:{CP['accent']};font-size:11px;font-weight:700;"
                f"background:transparent;border:none;text-align:left;padding:0;}}"
                f"QPushButton:hover{{color:#6eded6;}}")
            return b

        prompt_hdr = QHBoxLayout()
        self._tog_prompt = _fold_btn("Prompt")
        self._tog_prompt.toggled.connect(lambda *_: self._apply_fold_state())
        prompt_hdr.addWidget(self._tog_prompt)

        # Moteur de génération — CHOISI ICI, avant de générer. Le prompt ci-dessous
        # est réécrit dans la grammaire du moteur sélectionné : un brief à champs
        # pour Nano Banana / GPT Image, une prose sans interdit pour Seedream (son
        # API n'a plus de prompt négatif), un objet JSON pour FLUX.2.
        prompt_hdr.addSpacing(14)
        _eng_lbl = QLabel("Moteur")
        _eng_lbl.setStyleSheet(
            f"color:{CP['text_dim']};font-size:11px;background:transparent;")
        prompt_hdr.addWidget(_eng_lbl)
        self._engine_combo = self._build_engine_combo()
        prompt_hdr.addWidget(self._engine_combo)

        # (Pas de sélecteur d'instant : le Mood rend l'état d'ARRIVÉE pour TOUS
        # les plans — décision Matthieu 2026-07-28, après essai d'un combo
        # auto/début/fin retiré le jour même : « c'est l'action même du plan
        # qui nous intéresse, pas le début, qui est la continuité du plan
        # précédent ». La doctrine vit dans api.apercu._build_mood_prompt_live.)

        # Définition — juste après le moteur, les deux réglages du RENDU côte à
        # côte. C'est ici que ça compte le plus : le Mood sert d'image de départ
        # à la génération vidéo, donc son ratio est celui qui décide si la façade
        # se superposera au bâtiment réel ou s'il faudra la recaler à la main.
        prompt_hdr.addSpacing(10)
        _res_lbl = QLabel("Définition")
        _res_lbl.setStyleSheet(
            f"color:{CP['text_dim']};font-size:11px;background:transparent;")
        prompt_hdr.addWidget(_res_lbl)
        from ui.widgets import ResolutionCombo
        self._res_combo = ResolutionCombo(compact=True)
        prompt_hdr.addWidget(self._res_combo)

        prompt_hdr.addSpacing(10)
        _fmt_lbl = QLabel(translate("Format"))
        _fmt_lbl.setStyleSheet(
            f"color:{CP['text_dim']};font-size:11px;background:transparent;")
        prompt_hdr.addWidget(_fmt_lbl)
        from ui.widgets import RatioCombo
        self._ratio_combo = RatioCombo(compact=True, auto_hint="16:9")
        prompt_hdr.addWidget(self._ratio_combo)

        prompt_hdr.addStretch()
        btn_reset_prompt = QPushButton("↺  Réinitialiser")
        btn_reset_prompt.setFixedHeight(24)
        btn_reset_prompt.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_reset_prompt.setToolTip("Recharger le prompt depuis les données du plan")
        btn_reset_prompt.setStyleSheet(
            f"QPushButton{{background:transparent;color:{CP['text_dim']};"
            f"border:1px solid {CP['border']};border-radius:5px;"
            f"font-size:10px;padding:0 8px;}}"
            f"QPushButton:hover{{color:{CP['text_primary']};border-color:{CP['border_bright']};}}"
        )
        prompt_hdr.addWidget(btn_reset_prompt)
        root.addLayout(prompt_hdr)
        # UNE entrée « ComfyUI » au lieu des 101 gabarits, et sous l'en-tête la
        # ligne Gabarit / Calcul (ui/comfy_choice, 22/10/2026).
        from ui.comfy_choice import attach_comfy
        attach_comfy(self._engine_combo, "image", layout=root, after=prompt_hdr,
                     on_template=self._on_comfy_template)

        # Barre de chargement de la COMPOSITION — à la place du libellé
        # « composition du prompt… » : un texte gris ne se voit pas, une barre
        # qui pulse dit clairement qu'un aller-retour IA est en cours
        # (demande Matthieu 2026-07-28).
        self._compose_row = QWidget()
        _cl = QHBoxLayout(self._compose_row)
        _cl.setContentsMargins(0, 2, 0, 0)
        _cl.setSpacing(8)
        self._compose_bar = QProgressBar()
        self._compose_bar.setFixedHeight(6)
        self._compose_bar.setFixedWidth(180)
        self._compose_bar.setTextVisible(False)
        self._compose_bar.setRange(0, 100)
        self._compose_bar.setValue(0)
        self._compose_bar.setStyleSheet(
            f"QProgressBar{{background:{CP['bg3']};border:none;border-radius:3px;}}"
            f"QProgressBar::chunk{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {CP['accent']},stop:1 #6eded6);border-radius:3px;}}"
        )
        _cl.addWidget(self._compose_bar)
        _compose_lbl = QLabel(translate("composition du prompt par l'IA…"))
        _compose_lbl.setStyleSheet(
            f"color:{CP['text_dim']};font-size:10px;background:transparent;")
        _cl.addWidget(_compose_lbl)
        _cl.addStretch()
        self._compose_row.setVisible(False)
        root.addWidget(self._compose_row)

        # Ligne d'état de la composition — SOUS l'en-tête, pleine largeur.
        # Dans l'en-tête, la grammaire et surtout la RAISON d'un échec étaient
        # tronquées à quelques lettres (« ⚠ comp… ») : une erreur illisible ne
        # se corrige pas (constat Matthieu 2026-07-28).
        self._grammar_lbl = QLabel("")
        self._grammar_lbl.setWordWrap(True)
        self._grammar_lbl.setStyleSheet(
            f"color:{CP['text_dim']};font-size:10px;background:transparent;")
        root.addWidget(self._grammar_lbl)

        self._prompt_edit = QTextEdit()
        # Plus haut qu'avant : le brief à champs des moteurs Nano Banana / GPT
        # Image fait 6 à 8 lignes, et ce prompt est fait pour être RELU et corrigé
        # avant de générer, pas seulement deviné à travers une fente.
        self._prompt_edit.setFixedHeight(132)
        self._prompt_edit.setStyleSheet(
            f"QTextEdit{{background:{CP['bg3']};border:1px solid {CP['border']};"
            f"border-radius:6px;color:{CP['text_primary']};font-size:11px;padding:6px;}}"
            f"QTextEdit:focus{{border-color:{CP['accent']};}}"
        )
        self._prompt_edit.textChanged.connect(self._on_prompt_typed)
        # « Réinitialiser » RETENTE la composition (fraîche) si l'automatique
        # est coché ; sinon il ne fait que recharger le texte du plan.
        btn_reset_prompt.clicked.connect(lambda: self._reset_prompt(fresh=True))

        # Recomposer à la demande + case « automatique » MÉMORISÉE, au-dessus du
        # prompt (demande Matthieu 2026-10-04 : la recomposition partait seule à
        # chaque ouverture, avec parfois un refus « information perdue »).
        from ui.compose_controls import ComposeControls
        self._compose_ctl = ComposeControls("mood_auto_compose", compact=True)
        self._compose_ctl.recompose_requested.connect(self._recompose_now)
        self._compose_ctl.auto_changed.connect(self._on_auto_compose_changed)
        root.addWidget(self._compose_ctl)
        root.addWidget(self._prompt_edit)
        # Raccord IA (19/11/2026) : ce que l'assistant réalisateur a relevé.
        self._raccord_lbl = QLabel("")
        self._raccord_lbl.setWordWrap(True)
        self._raccord_lbl.setStyleSheet(
            f"color:{CP['accent']};font-size:10px;background:transparent;")
        self._raccord_lbl.setVisible(False)
        root.addWidget(self._raccord_lbl)
        self._show_raccord(self._shot.get("raccord") or {})

        # Premier remplissage : prompt écrit pour le moteur sélectionné.
        self._reset_prompt()
        self._engine_combo.currentIndexChanged.connect(self._on_engine_changed)

        # ── Images envoyées au moteur (demande Matthieu 2026-07-31) ────────────
        # « Pour qu'on sache quelles images sont envoyées, ça me permettra de
        # vérifier que toutes les images sont bien envoyées. » La perte était
        # jusque-là parfaitement silencieuse : trois fiches partaient, aucune
        # n'était annoncée au compositeur, et rien à l'écran ne le disait. Cette
        # rangée lit le MÊME plan que l'envoi (core/mood_refs) — ce qui s'affiche
        # ici est donc, par construction, ce qui part.
        self._refs_row = QFrame()
        self._refs_row.setStyleSheet(
            f"QFrame{{background:{CP['bg2']};"
            f"border:1px solid {CP['border']};border-radius:8px;}}")
        _rf_outer = QVBoxLayout(self._refs_row)
        _rf_outer.setContentsMargins(10, 6, 10, 6)
        _rf_outer.setSpacing(4)
        self._refs_title = QLabel(translate("🖼  Images envoyées au moteur"))
        self._refs_title.setStyleSheet(
            f"color:{CP['accent']};font-size:10px;font-weight:800;"
            f"background:transparent;border:none;")
        _rf_outer.addWidget(self._refs_title)
        # Cases de cette fenêtre (19/11/2026) : le lot avait « Envoyer la
        # référence du décor », pas le Mood d'un seul plan — l'image du décor
        # partait toujours. Et le mood du plan précédent, joint pour le raccord.
        _cb_css = (f"QCheckBox{{color:{CP['text_secondary']};font-size:10px;"
                   f"background:transparent;border:none;spacing:6px;}}")
        _opt_row = QHBoxLayout()
        _opt_row.setContentsMargins(0, 0, 0, 0)
        _opt_row.setSpacing(16)
        self._cb_decor_ref = QCheckBox(translate("Envoyer la référence du décor"))
        self._cb_decor_ref.setChecked(True)
        self._cb_decor_ref.setStyleSheet(_cb_css)
        self._cb_decor_ref.toggled.connect(self._on_ref_options_changed)
        _opt_row.addWidget(self._cb_decor_ref)
        self._cb_prev_mood = QCheckBox(translate("Joindre le mood du plan précédent (raccord)"))
        self._cb_prev_mood.setChecked(False)
        self._cb_prev_mood.setStyleSheet(_cb_css)
        self._cb_prev_mood.setToolTip(translate(
            "Envoie aussi au moteur le mood actif du plan précédent, pour garder la "
            "lumière, la météo et le décor. Peut figer la composition."))
        self._cb_prev_mood.toggled.connect(self._on_ref_options_changed)
        _opt_row.addWidget(self._cb_prev_mood)
        _opt_row.addStretch()
        _rf_outer.addLayout(_opt_row)
        _rf_scroll = QScrollArea()
        _rf_scroll.setFixedHeight(74)
        _rf_scroll.setWidgetResizable(True)
        _rf_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        _rf_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        _rf_scroll.setStyleSheet("background:transparent;border:none;")
        self._refs_inner = QWidget()
        self._refs_inner.setStyleSheet("background:transparent;border:none;")
        self._refs_lay = QHBoxLayout(self._refs_inner)
        self._refs_lay.setContentsMargins(0, 0, 0, 0)
        self._refs_lay.setSpacing(8)
        self._refs_lay.addStretch()
        _rf_scroll.setWidget(self._refs_inner)
        _rf_outer.addWidget(_rf_scroll)
        # Sans image envoyée, la bande de vignettes se replie : 74 px vides
        # poussaient les boutons sous l'aperçu (constat Matthieu 27/10/2026).
        self._refs_scroll = _rf_scroll
        root.addWidget(self._refs_row)
        self._refresh_refs_row()

        # ── Image principale ───────────────────────────────────────────────────
        self._tog_preview = _fold_btn("Prévisualisation")
        self._tog_preview.toggled.connect(lambda *_: self._apply_fold_state())
        root.addWidget(self._tog_preview)
        self._img_lbl = QLabel()
        self._img_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        # Minimum abaissé (760×427 → 640×360) pour compenser l'encart prompt plus
        # haut : la fenêtre doit rester ouvrable sur un écran de portable. L'aperçu
        # reste en Expanding et occupe tout l'espace disponible dès qu'il y en a.
        # 27/10/2026 : la ligne « Moteur IA / Calcul » de ComfyUI ajoute une
        # rangée ; avec 360 px de minimum l'aperçu ne cédait plus et ÉCRASAIT
        # les boutons du bas (tronqués, aperçu par-dessus). Il cède désormais.
        self._img_lbl.setMinimumSize(480, 160)
        self._img_lbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._img_lbl.setStyleSheet(
            f"background:{CP['bg0']};border:1px solid {CP['border']};border-radius:8px;"
        )
        root.addWidget(self._img_lbl, 1)

        # ── Chaîne d'images (mapping, spec Matthieu 2026-07-30) ───────────────
        # DEUX vignettes : DÉPART → ARRIVÉE. Plan 1 : départ = image d'état 0
        # (générée par le lot « Générer les Moods ») ; plans N>1 : départ =
        # image ACTIVE du plan précédent, résolue à l'ouverture — jamais une
        # frame vidéo. L'arrivée est toujours l'image ACTIVE de CE plan (la
        # soulignée de vert dans la galerie). Visible en Mapping + mode chaîne.
        # Fond OPAQUE : un fond translucide laissait transparaître l'aperçu
        # pendant le recalage du pixmap (« l'encart chaîne mord sur l'image »).
        self._chain_row = QFrame()
        self._chain_row.setStyleSheet(
            f"QFrame{{background:{CP['bg2']};"
            f"border:1px solid {CP['border']};border-radius:8px;}}")
        _ch_lay = QHBoxLayout(self._chain_row)
        _ch_lay.setContentsMargins(10, 6, 10, 6)
        _ch_lay.setSpacing(12)
        _ch_title = QLabel(translate("⛓  Chaîne"))
        _ch_title.setStyleSheet(
            f"color:{CP['accent']};font-size:10px;font-weight:800;"
            f"background:transparent;border:none;")
        _ch_lay.addWidget(_ch_title)

        def _chain_cell():
            w = QWidget()
            w.setStyleSheet("background:transparent;border:none;")
            v = QVBoxLayout(w)
            v.setContentsMargins(0, 0, 0, 0)
            v.setSpacing(2)
            t = QLabel()
            t.setFixedSize(106, 62)
            t.setAlignment(Qt.AlignmentFlag.AlignCenter)
            t.setStyleSheet(
                f"background:{CP['bg0']};border:1px solid {CP['border']};"
                f"border-radius:4px;color:{CP['text_dim']};font-size:9px;")
            c = QLabel("")
            c.setAlignment(Qt.AlignmentFlag.AlignHCenter)
            c.setStyleSheet(
                f"color:{CP['text_dim']};font-size:9px;"
                f"background:transparent;border:none;")
            v.addWidget(t)
            v.addWidget(c)
            return w, t, c

        _w_s, self._chain_start_thumb, self._chain_start_cap = _chain_cell()
        _ch_arrow = QLabel("→")
        _ch_arrow.setStyleSheet(
            f"color:{CP['accent']};font-size:16px;font-weight:800;"
            f"background:transparent;border:none;")
        _w_e, self._chain_end_thumb, self._chain_end_cap = _chain_cell()
        _ch_lay.addWidget(_w_s)
        _ch_lay.addWidget(_ch_arrow)
        _ch_lay.addWidget(_w_e)
        _ch_lay.addStretch()
        root.addWidget(self._chain_row)
        self._chain_row.setVisible(False)

        # ── Bande de miniatures ────────────────────────────────────────────────
        self._thumb_scroll = QScrollArea()
        self._thumb_scroll.setFixedHeight(72)
        self._thumb_scroll.setWidgetResizable(True)
        self._thumb_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._thumb_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._thumb_scroll.setStyleSheet(
            "background:transparent;border:none;"
            "QScrollBar:horizontal{height:4px;}"
        )
        self._thumb_inner = QWidget()
        self._thumb_inner.setStyleSheet("background:transparent;")
        self._thumb_lay = QHBoxLayout(self._thumb_inner)
        self._thumb_lay.setContentsMargins(0, 4, 0, 4)
        self._thumb_lay.setSpacing(6)
        self._thumb_lay.addStretch()
        self._thumb_scroll.setWidget(self._thumb_inner)
        root.addWidget(self._thumb_scroll)

        # ── Navigation ────────────────────────────────────────────────────────
        nav = QHBoxLayout()
        self._btn_prev = _btn("◀")
        self._btn_prev.setFixedWidth(48)
        self._btn_prev.clicked.connect(lambda: self._nav(-1))
        nav.addWidget(self._btn_prev)

        self._count_lbl = QLabel("— / —")
        self._count_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._count_lbl.setStyleSheet(
            f"color:{CP['text_dim']};font-size:11px;background:transparent;"
        )
        nav.addWidget(self._count_lbl, 1)

        self._btn_next = _btn("▶")
        self._btn_next.setFixedWidth(48)
        self._btn_next.clicked.connect(lambda: self._nav(1))
        nav.addWidget(self._btn_next)
        root.addLayout(nav)

        # ── Boutons d'action ──────────────────────────────────────────────────
        acts = QHBoxLayout()
        self._btn_activate = _btn("✓  Activer cette image", accent=True)
        self._btn_activate.clicked.connect(self._activate)
        acts.addWidget(self._btn_activate)

        self._btn_delete = _btn("🗑  Supprimer", danger=True)
        self._btn_delete.clicked.connect(self._delete)
        acts.addWidget(self._btn_delete)

        acts.addStretch()
        self._btn_import = _btn("⬆  Importer une image")
        self._btn_import.setToolTip(translate(
            "Utiliser une image à toi comme mood — choisie dans la\n"
            "bibliothèque ou sur le disque (copiée dans le plan)."))
        self._btn_import.clicked.connect(self._import_image)
        acts.addWidget(self._btn_import)
        self._btn_inspire = _btn("◎  Mood inspiré d'une image")
        self._btn_inspire.setToolTip(translate(
            "Choisis une image d'inspiration (bibliothèque ou disque) :\n"
            "son univers — palette, lumière, matières, style — est transposé\n"
            "sur la façade (mapping) ou réinterprété pour le plan.\n"
            "L'image n'est jamais collée telle quelle."))
        self._btn_inspire.clicked.connect(self._generate_from_image)
        acts.addWidget(self._btn_inspire)
        # « ▦ Rogner à la façade » RETIRÉ le 2026-07-27 sur demande de Matthieu :
        # le bouton ne rendait pas le service attendu. Le masquage du mood avant
        # l'envoi comme image-clé de mapping (`core.live_mapping.masked_keyframe`)
        # existe toujours, mais il est DÉBRAYABLE depuis le 2026-07-30 — case
        # « Confiner les keyframes au masque de façade » du Studio IA Live,
        # décochée par défaut (l'audit a montré que le masque ne s'était en fait
        # jamais appliqué : façade RGBA refusée en silence, réparée depuis).

        self._btn_raccord = _btn("🎬  Raccord IA")
        self._btn_raccord.setToolTip(translate(
            "L'assistant réalisateur relit le mood du plan précédent et ajoute au "
            "prompt ce qui doit rester raccord (lumière, météo, décor, costumes, "
            "côté des personnages). Analyse par Opus 5.5."))
        self._btn_raccord.clicked.connect(self._on_raccord)
        acts.addWidget(self._btn_raccord)

        self._btn_generate = _btn("✦  Générer une variation")
        self._btn_generate.clicked.connect(self._generate)
        acts.addWidget(self._btn_generate)

        # Annuler — une génération peut durer et coûter. Le bouton n'apparaît que
        # PENDANT, à la place occupée par le regard : juste après « Générer ».
        self._btn_cancel_gen = _btn("✕  Annuler", danger=True)
        self._btn_cancel_gen.setToolTip(translate(
            "Arrête la génération en cours. Les variations déjà obtenues sont "
            "conservées."))
        self._btn_cancel_gen.clicked.connect(self._cancel_generation)
        self._btn_cancel_gen.setVisible(False)
        acts.addWidget(self._btn_cancel_gen)

        # ×N — plusieurs variations d'un coup. Chaque variation est un appel
        # facturé : le compteur reste donc à 1 par défaut, et le bouton dit
        # combien partent réellement plutôt que de laisser la surprise à la
        # facture.
        _x = QLabel("×")
        _x.setStyleSheet(
            f"color:{CP['text_dim']};font-size:12px;background:transparent;")
        acts.addWidget(_x)
        self._spin_variations = QSpinBox()
        self._spin_variations.setRange(1, 8)
        self._spin_variations.setValue(1)
        self._spin_variations.setFixedSize(52, 34)
        self._spin_variations.setToolTip(translate(
            "Nombre de variations à générer d'affilée. "
            "Chaque variation est une génération facturée."))
        self._spin_variations.setStyleSheet(
            f"QSpinBox{{background:{CP['bg3']};border:1px solid {CP['border']};"
            f"border-radius:8px;color:{CP['text_primary']};font-size:12px;"
            f"padding:0 4px;}}"
            f"QSpinBox::up-button, QSpinBox::down-button{{width:16px;}}")
        self._spin_variations.valueChanged.connect(self._sync_generate_label)
        acts.addWidget(self._spin_variations)
        self._sync_generate_label()
        root.addLayout(acts)

        # ── Barre de progression ───────────────────────────────────────────────
        progress_wrap = QWidget()
        progress_wrap.setFixedHeight(28)
        progress_wrap.setStyleSheet("background:transparent;")
        pw_lay = QVBoxLayout(progress_wrap)
        pw_lay.setContentsMargins(0, 4, 0, 0)
        pw_lay.setSpacing(3)

        self._progress = QProgressBar()
        self._progress.setFixedHeight(8)
        self._progress.setTextVisible(False)
        self._progress.setRange(0, 100)
        self._progress.setValue(0)
        self._progress.setStyleSheet(
            f"QProgressBar{{background:{CP['bg3']};border:none;border-radius:4px;}}"
            f"QProgressBar::chunk{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {CP['accent']},stop:1 #6eded6);border-radius:4px;}}"
        )
        self._progress.hide()
        pw_lay.addWidget(self._progress)

        self._status_lbl = QLabel("")
        self._status_lbl.setStyleSheet(
            f"color:{CP['text_dim']};font-size:10px;background:transparent;"
        )
        self._status_lbl.hide()
        pw_lay.addWidget(self._status_lbl)

        root.addWidget(progress_wrap)

        # Timer pour animation de la barre (pulsation 0→80→0)
        self._pulse_timer.timeout.connect(self._pulse_step)

        # État initial des sections repliables (les deux ouvertes = compact).
        self._apply_fold_state()

    def _refresh_refs_row(self):
        """Vignettes des images qui partent AU MOTEUR, dans l'ordre d'envoi.

        Lit `core.mood_refs.reference_plan` — la même liste que l'envoi et que la
        fiche du compositeur. Le plafond dépend du moteur choisi : Seedream en
        accepte dix, FLUX.2 et GPT Image aucune. Un moteur sans référence n'est
        pas une anomalie, mais il doit se DIRE : c'est ce silence qui a fait
        croire que les fiches étaient prises en compte alors qu'elles ne
        partaient pas (constat Matthieu 2026-07-31).
        """
        if not hasattr(self, "_refs_lay"):
            return
        # Purge (le stretch final est reposé à la fin).
        while self._refs_lay.count():
            _it = self._refs_lay.takeAt(0)
            _w = _it.widget()
            if _w is not None:
                _w.setParent(None)

        _eng = self._current_engine()
        try:
            from core import image_engines as _ie
            _sup = _ie.ref_support(_eng)
            _max = int(_sup.get("max", 0) or 0)
            _style_only = bool(_sup.get("style_only"))
        except Exception:
            _max, _style_only = 0, False
        try:
            from core import mood_refs as _mr
            from api.apercu import _resolve_building_ref
            _plan = _mr.reference_plan(self._shot,
                                       building_ref=_resolve_building_ref(),
                                       is_mapping=self._is_mapping(),
                                       max_refs=_max, style_only=_style_only)
        except Exception:
            _plan = []

        if hasattr(self, "_refs_scroll"):
            self._refs_scroll.setVisible(bool(_plan) and _max > 0)
        if _max <= 0:
            self._refs_title.setText(translate(
                "🖼  Ce moteur n'accepte aucune image de référence — "
                "il travaillera d'après le texte seul"))
        elif not _plan:
            self._refs_title.setText(translate(
                "🖼  Aucune image envoyée — ce plan n'a ni décor ni personnage "
                "avec une fiche image"))
        else:
            self._refs_title.setText(
                translate("🖼  Images envoyées au moteur")
                + f"  ({len(_plan)}/{_max})")

        for _ref in _plan:
            _cell = QWidget()
            _cell.setStyleSheet("background:transparent;border:none;")
            _v = QVBoxLayout(_cell)
            _v.setContentsMargins(0, 0, 0, 0)
            _v.setSpacing(2)
            _t = QLabel()
            _t.setFixedSize(58, 34)
            _t.setAlignment(Qt.AlignmentFlag.AlignCenter)
            _t.setStyleSheet(
                f"background:{CP['bg0']};border:1px solid {CP['border']};"
                f"border-radius:4px;color:{CP['text_dim']};font-size:8px;")
            try:
                _pm = QPixmap(_ref.path)
                if not _pm.isNull():
                    _t.setPixmap(_pm.scaled(
                        92, 34, Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation))
                else:
                    _t.setText("?")
            except Exception:
                _t.setText("?")
            # Seule la NATURE se traduit ; le nom de la fiche est un nom propre.
            _kind = translate(_ref.kind_label())
            _full = _kind + (" · " + _ref.name if _ref.name else "")
            _t.setToolTip(_full + "\n" + _ref.path)
            # Nature en clair, nom de la fiche dessous : « Décor » lisible d'un
            # coup d'œil, « Désert - traversée » pour vérifier que c'est LA bonne
            # fiche. Tout sur une ligne, la colonne était trop étroite pour être
            # lue (« Décor · Désert … » au premier rendu).
            _c = QLabel(_kind)
            _c.setFixedWidth(92)
            _c.setAlignment(Qt.AlignmentFlag.AlignHCenter)
            _c.setStyleSheet(
                f"color:{CP['text_secondary']};font-size:9px;font-weight:700;"
                f"background:transparent;border:none;")
            _n = QLabel()
            _n.setFixedWidth(92)
            _n.setAlignment(Qt.AlignmentFlag.AlignHCenter)
            _n.setStyleSheet(
                f"color:{CP['text_dim']};font-size:8px;"
                f"background:transparent;border:none;")
            _n.setText(_n.fontMetrics().elidedText(
                _ref.name or "", Qt.TextElideMode.ElideRight, 90))
            _t.setFixedSize(92, 34)
            _v.addWidget(_t)
            _v.addWidget(_c)
            _v.addWidget(_n)
            self._refs_lay.addWidget(_cell)
        self._refs_lay.addStretch()

    def _apply_fold_state(self):
        """Applique l'état des sections repliables Prompt / Prévisualisation.

        Demande Matthieu (2026-07-30) : « lorsqu'on déroule seulement le menu
        prompt, qu'on le voie en grand pour ne pas avoir à défiler ». Les deux
        dépliées = comportement historique (prompt compact 132 px, aperçu en
        vedette) ; aperçu replié → le prompt reçoit tout l'espace."""
        if not hasattr(self, "_tog_prompt") or not hasattr(self, "_img_lbl"):
            return
        _p_open = self._tog_prompt.isChecked()
        _v_open = self._tog_preview.isChecked()
        self._tog_prompt.setText(("▼  " if _p_open else "▶  ")
                                 + translate("Prompt"))
        self._tog_preview.setText(("▼  " if _v_open else "▶  ")
                                  + translate("Prévisualisation"))
        self._prompt_edit.setVisible(_p_open)
        self._img_lbl.setVisible(_v_open)
        _root = self.layout()
        if _p_open and not _v_open:
            # Prompt seul déplié : il prend TOUTE la place laissée libre.
            self._prompt_edit.setMinimumHeight(132)
            self._prompt_edit.setMaximumHeight(16777215)
            if _root is not None:
                _root.setStretchFactor(self._prompt_edit, 1)
        else:
            self._prompt_edit.setMinimumHeight(132)
            self._prompt_edit.setMaximumHeight(132)
            if _root is not None:
                _root.setStretchFactor(self._prompt_edit, 0)
        # La hauteur de l'aperçu change sans resizeEvent (la fenêtre ne bouge
        # pas) : recaler le pixmap une fois le layout posé.
        QTimer.singleShot(0, self._rescale_preview)

    # ── Moteur de génération + prompt écrit pour lui ──────────────────────────

    def _build_engine_combo(self) -> QComboBox:
        """Liste des moteurs proposables ici. En séquence MAPPING FAÇADE elle se
        restreint aux moteurs qui savent éditer une image de référence (la
        géométrie du bâtiment doit être préservée)."""
        from api.apercu import mood_engine_choices, current_mood_is_mapping
        combo = QComboBox()
        combo.setFixedHeight(26)
        combo.setMinimumWidth(210)
        combo.setCursor(Qt.CursorShape.PointingHandCursor)
        combo.setStyleSheet(
            f"QComboBox{{background:{CP['bg3']};border:1px solid {CP['border']};"
            f"border-radius:6px;color:{CP['text_primary']};font-size:10px;padding:0 8px;}}"
            f"QComboBox::drop-down{{border:none;width:18px;}}"
            f"QComboBox QAbstractItemView{{background:{CP['bg3']};"
            f"border:1px solid {CP['border_bright']};color:{CP['text_primary']};"
            f"selection-background-color:{CP['accent_dim']};}}"
        )
        for _k, _lbl in mood_engine_choices(current_mood_is_mapping()):
            combo.addItem(_lbl, _k)
        # Reprend le dernier moteur utilisé, s'il est proposable dans ce contexte.
        _want = ""
        try:
            from core.config import load_config
            _want = (load_config().get("mood_engine") or "").strip()
        except Exception:
            pass
        _idx = combo.findData(_want) if _want else -1
        if _idx < 0:
            _idx = combo.findData("nb2")
        combo.setCurrentIndex(_idx if _idx >= 0 else 0)
        combo.setToolTip(translate(
            "Le prompt ci-dessous est réécrit dans la grammaire de ce moteur.\n"
            "Changer de moteur met le prompt à jour."))
        return combo

    def _current_engine(self) -> str:
        return self._engine_combo.currentData() or "nb2"

    # ── Raccord IA et cases des références (19/11/2026) ──────────────────────

    def _on_ref_options_changed(self, *_a):
        self._shot.setdefault("_ref_opts", {})["decor"] = self._cb_decor_ref.isChecked()
        self._shot.pop("_continuity_ref", None)
        if self._cb_prev_mood.isChecked():
            from core import mood_raccord as _mrc
            _prev = _mrc.previous_shot(self._shot)
            _img = _mrc.active_mood(_prev) if _prev else ""
            if _img:
                self._shot["_continuity_ref"] = _img
        self._refresh_refs_row()
        # Les images annoncées changent : la composition doit les redécrire.
        if not self._prompt_dirty:
            self._reset_prompt()

    def _show_raccord(self, r: dict):
        if not hasattr(self, "_raccord_lbl"):
            return
        if not r or not r.get("status"):
            self._raccord_lbl.setVisible(False)
            return
        from core.mood_raccord import status_line
        _t = translate(status_line(r))
        if r.get("status") == "raccord" and not r.get("applied"):
            _t += "  " + translate("— proposé : clique « Raccord IA » pour l'ajouter au prompt.")
        if r.get("issues_fr"):
            _t += "\n⚠ " + r["issues_fr"]
        self._raccord_lbl.setText(_t)
        self._raccord_lbl.setVisible(True)

    def _apply_raccord(self, r: dict):
        from core.mood_raccord import apply_to_prompt, record
        if r.get("status") == "raccord" and r.get("directives_en"):
            self._set_prompt_text(apply_to_prompt(
                self._prompt_edit.toPlainText(), r["directives_en"]))
            # Le texte est désormais celui de l'utilisateur : une recomposition
            # automatique ne doit pas l'effacer.
            self._prompt_dirty = True
            r = dict(r, applied=True)
        self._shot["raccord"] = r
        record(self._shot.get("id", ""), r, applied=bool(r.get("applied")))
        self._show_raccord(r)

    def _on_raccord(self):
        _r = self._shot.get("raccord") or {}
        # Une proposition laissée par le lot : on l'applique sans repayer.
        if _r.get("status") == "raccord" and not _r.get("applied") and _r.get("directives_en"):
            self._apply_raccord(_r)
            return
        if self._raccord_worker is not None and self._raccord_worker.isRunning():
            return
        self._btn_raccord.setEnabled(False)
        self._raccord_lbl.setText(translate("🎬 Raccord IA — analyse du mood du plan précédent…"))
        self._raccord_lbl.setVisible(True)
        w = _RaccordWorker(self._shot)
        w.done.connect(self._on_raccord_done)
        self._raccord_worker = w
        w.start()

    def _on_raccord_done(self, r: dict):
        try:
            self._btn_raccord.setEnabled(True)
            self._apply_raccord(r or {})
        except Exception:
            pass

    def _set_prompt_text(self, text: str):
        """Écrit le prompt SANS le marquer comme retouché à la main."""
        self._prompt_quiet = True
        try:
            self._prompt_edit.setPlainText(text)
        finally:
            self._prompt_quiet = False

    def _refresh_grammar_label(self, status: str = ""):
        """Grammaire du moteur + verdict de la composition.

        Le verdict doit se LIRE : un repli silencieux passerait pour un bug de
        l'application, et c'est précisément ce qui a rendu le diagnostic si long
        du côté vidéo.
        """
        from core.image_grammar import grammar_label
        _txt = "· " + translate(grammar_label(self._current_engine()))
        if getattr(self, "_composing", False):
            # La barre de chargement dit déjà « en cours » : afficher en plus
            # l'ancien verdict (un ⚠ périmé, surtout) ferait croire que
            # l'erreur persiste pendant qu'on recompose.
            self._grammar_lbl.setText(_txt)
            self._grammar_lbl.setToolTip(_txt)
            return
        if status:
            _txt += "  ·  " + status
        elif self._prompt_dirty:
            _txt += "  ·  " + translate("prompt retouché à la main")
        elif self._compose_done:
            _txt += "  ·  " + (translate("♻ déjà composé") if self._compose_from_cache
                               else translate("✓ composé pour ce moteur"))
        elif self._compose_why:
            # La raison COMPLÈTE : la ligne d'état est en pleine largeur avec
            # retour à la ligne — une erreur tronquée à quelques lettres ne se
            # corrige pas (constat Matthieu 2026-07-28 : « ⚠ comp… »).
            _txt += "  ·  ⚠ " + self._compose_why[:240]
        elif getattr(self, "_compose_off_note", False):
            _txt += "  ·  " + translate("texte du plan — recomposition automatique "
                                        "désactivée (« Recomposer » pour la lancer)")
        self._grammar_lbl.setText(_txt)
        # Le texte intégral reste consultable au survol, verdict compris.
        self._grammar_lbl.setToolTip(
            _txt + (("\n\n" + self._compose_why) if self._compose_why else ""))

    def _auto_compose(self) -> bool:
        ctl = getattr(self, "_compose_ctl", None)
        if ctl is not None:
            return ctl.is_auto()
        from ui.compose_controls import auto_compose_enabled
        return auto_compose_enabled("mood_auto_compose")

    def _reset_prompt(self, fresh: bool = False):
        """(Re)construit le prompt depuis les données du plan, pour le moteur choisi.

        `fresh` (bouton « Réinitialiser ») : RETENTE la composition au lieu de
        resservir le cache — un refus du contrôle y est mémorisé, et le
        resservir réaffichait la même erreur (constat Matthieu 2026-07-28).
        Recomposition automatique DÉCOCHÉE (04/10/2026) : aucun appel IA — on
        affiche la composition déjà faite s'il y en a une, sinon le texte du plan."""
        from api.apercu import build_mood_prompt
        import core.style as _style_mod
        self._set_prompt_text(build_mood_prompt(
            self._shot, _style_mod.get_image_suffix() or "",
            self._current_engine()))
        self._prompt_dirty = False
        self._refresh_grammar_label()
        # Le texte déterministe s'affiche TOUT DE SUITE — l'encart n'est jamais
        # vide — puis la composition (ou le cache) le remplace quand elle revient.
        auto = self._auto_compose()
        self._compose_fresh = bool(fresh) and auto
        self._compose_cache_only = not auto
        self._schedule_compose()

    def _on_auto_compose_changed(self, on: bool):
        """Cocher « automatique » sur un prompt pas encore composé (et pas
        retouché) le compose aussitôt ; décocher ne retire rien d'affiché."""
        try:
            if on and not self._prompt_dirty and not self._compose_done:
                self._reset_prompt()
            else:
                self._refresh_grammar_label()
        except Exception:
            pass

    def _recompose_now(self):
        """Bouton « Recomposer le prompt » : composition IA FRAÎCHE, même si
        l'automatique est décoché — et même par-dessus un texte retouché, puisque
        c'est précisément ce qui est demandé."""
        from api.apercu import build_mood_prompt
        import core.style as _style_mod
        self._set_prompt_text(build_mood_prompt(
            self._shot, _style_mod.get_image_suffix() or "",
            self._current_engine()))
        self._prompt_dirty = False
        self._compose_fresh = True
        self._compose_cache_only = False
        self._schedule_compose()

    # ── Composition IA du prompt final image ─────────────────────────────────
    # (Pas de _compose_inputs ici : TOUT passe par le worker, qui délègue à
    # api.apercu.compose_mood_prompt — un seul chemin, un seul cache, partagé
    # avec le lot. Une construction locale de la fiche n'a plus d'appelant
    # depuis cette délégation, et en garder une inviterait à composer sur le
    # thread UI.)

    def _schedule_compose(self):
        """Programme la composition. Débounce : changer de moteur en cascade ne
        doit lancer qu'UN appel, pas un par cran du combo."""
        try:
            self._compose_timer.start()
        except Exception:
            pass

    def _start_compose(self):
        try:
            # L'utilisateur a repris la main : son texte prime, on ne l'écrase pas.
            if self._prompt_dirty:
                return
            try:
                import core.style as _sm
                _style = _sm.get_image_suffix() or ""
            except Exception:
                _style = ""
            _bref = ""
            if self._is_mapping():
                try:
                    from api.apercu import _resolve_building_ref
                    _bref = _resolve_building_ref()
                except Exception:
                    _bref = ""
            # Parquer le worker précédent AVANT de réassigner : un QThread qui
            # surcharge run() n'a pas de boucle d'événements, et le laisser au
            # ramasse-miettes pendant qu'il tourne fait planter l'application.
            if self._compose_worker is not None:
                try:
                    from core.worker import abandon_thread
                    abandon_thread(self._compose_worker)
                except Exception:
                    pass
                self._compose_worker = None

            # La barre remplace le libellé « composition du prompt… » : elle
            # pulse tant que l'aller-retour IA n'est pas revenu.
            self._composing = True
            self._compose_row.setVisible(True)
            self._compose_pulse_val = 0
            self._compose_pulse_dir = 1
            self._compose_pulse.start()
            self._refresh_grammar_label()
            _fresh = bool(getattr(self, "_compose_fresh", False))
            self._compose_fresh = False   # le drapeau ne vaut que pour UN envoi
            _cache_only = bool(getattr(self, "_compose_cache_only", False))
            self._compose_cache_only = False
            self._compose_worker = _MoodPromptWorker(
                self._shot, _style, self._current_engine(), _bref,
                self._is_mapping(), fresh=_fresh, cache_only=_cache_only)
            self._compose_worker._cache_only_request = _cache_only
            self._compose_worker.done.connect(self._on_composed)
            self._compose_worker.start()
        except Exception:
            # Une exception non gérée dans un slot PyQt6 fait ABORT toute l'app.
            self._refresh_grammar_label()

    def _on_composed(self, prompt: str, composed: bool, why: str,
                     from_cache: bool = False):
        try:
            self._composing = False
            self._compose_pulse.stop()
            self._compose_row.setVisible(False)
            self._compose_why  = why or ""
            self._compose_done = bool(composed)
            self._compose_from_cache = bool(from_cache)
            # Lecture du cache seule et rien de composé : dire pourquoi l'IA
            # n'a pas réécrit le prompt (automatique décoché), pas un échec.
            _w = self.sender()
            self._compose_off_note = bool(
                getattr(_w, "_cache_only_request", False) and not composed and not why)
            if self._prompt_dirty:
                self._refresh_grammar_label()
                return
            if (prompt or "").strip():
                _r = self._shot.get("raccord") or {}
                if _r.get("status") == "raccord" and _r.get("applied"):
                    # Le lot a appliqué le raccord à ce plan : ce qui s'affiche
                    # (et repart si on régénère) doit l'inclure — WYSIWYG.
                    from core.mood_raccord import apply_to_prompt
                    prompt = apply_to_prompt(prompt.strip(), _r.get("directives_en", ""))
                self._set_prompt_text(prompt.strip())
            self._refresh_grammar_label()
        except Exception:
            pass

    def _on_prompt_typed(self):
        if not self._prompt_quiet:
            self._prompt_dirty = True

    def _on_engine_changed(self):
        """Changer de moteur change le prompt.

        Prompt jamais retouché → on le reconstruit entièrement. Prompt retouché à
        la main → on ADAPTE le texte de l'utilisateur (interdits convertis en
        positif si le moteur ne sait pas interdire, mots de qualité et termes
        vidéo retirés) plutôt que d'effacer son travail."""
        from core.image_grammar import adapt_prompt
        self._save_engine_pref()
        # Le plafond de références dépend du moteur (Seedream 10, FLUX.2 aucune) :
        # la rangée « images envoyées » doit suivre le changement.
        self._refresh_refs_row()
        if not self._prompt_dirty:
            self._reset_prompt()
            return
        _txt, _ = adapt_prompt(self._prompt_edit.toPlainText().strip(),
                               self._current_engine())
        self._set_prompt_text(_txt)
        self._prompt_dirty = True   # le texte reste celui de l'utilisateur
        self._refresh_grammar_label()
        # Pas de composition ici : le texte appartient à l'utilisateur, on
        # l'ADAPTE au nouveau moteur sans le réécrire.

    def _on_comfy_template(self, _key: str):
        """Un autre gabarit ComfyUI : même grammaire (« plain »), le prompt reste
        tel quel — pas de recomposition ; la préférence et les références suivent
        (le nombre d'images que lit le gabarit change)."""
        self._save_engine_pref()
        self._refresh_refs_row()
        self._refresh_grammar_label()

    def _save_engine_pref(self):
        try:
            from core.config import load_config, save_config
            cfg = load_config()
            if (cfg.get("mood_engine") or "") != self._current_engine():
                cfg["mood_engine"] = self._current_engine()
                save_config(cfg)
        except Exception:
            pass

    # ── Pulsation de la barre ─────────────────────────────────────────────────

    def _compose_pulse_step(self):
        self._compose_pulse_val += self._compose_pulse_dir * 3
        if self._compose_pulse_val >= 80:
            self._compose_pulse_val = 80
            self._compose_pulse_dir = -1
        elif self._compose_pulse_val <= 0:
            self._compose_pulse_val = 0
            self._compose_pulse_dir = 1
        self._compose_bar.setValue(self._compose_pulse_val)

    def _pulse_step(self):
        self._pulse_val += self._pulse_dir * 3
        if self._pulse_val >= 80:
            self._pulse_val = 80
            self._pulse_dir = -1
        elif self._pulse_val <= 0:
            self._pulse_val = 0
            self._pulse_dir = 1
        self._progress.setValue(self._pulse_val)

    def _start_loading(self, msg: str = ""):
        self._progress.show()
        self._status_lbl.show()
        self._status_lbl.setText(translate(msg))
        self._pulse_val = 0
        self._pulse_dir = 1
        self._pulse_timer.start(25)

    def _stop_loading(self):
        self._pulse_timer.stop()
        self._progress.hide()
        self._status_lbl.hide()
        self._progress.setValue(0)

    # ── Affichage ─────────────────────────────────────────────────────────────

    def _refresh(self):
        has      = bool(self._paths)
        is_active = has and self._current_idx == self._active_idx

        # Image principale
        if has and 0 <= self._current_idx < len(self._paths):
            pix = QPixmap(self._paths[self._current_idx])
            if not pix.isNull():
                scaled = pix.scaled(
                    self._img_lbl.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                self._img_lbl.setPixmap(scaled)
                self._img_lbl.setText("")
            else:
                self._img_lbl.clear()
                self._img_lbl.setText("Image introuvable")
        else:
            self._img_lbl.clear()
            self._img_lbl.setText(
                "Aucun Mood disponible\n\nCliquez sur  ✦  Générer une variation  pour créer le premier"
            )
            self._img_lbl.setStyleSheet(
                f"background:{CP['bg0']};border:1px solid {CP['border']};border-radius:8px;"
                f"color:{CP['text_dim']};font-size:12px;"
            )

        # Navigation
        total = len(self._paths)
        self._count_lbl.setText(f"{self._current_idx + 1} / {total}" if has else "— / —")
        self._btn_prev.setEnabled(has and self._current_idx > 0)
        self._btn_next.setEnabled(has and self._current_idx < total - 1)
        self._btn_activate.setEnabled(has and not is_active)
        self._btn_activate.setText("✓  Image active" if is_active else "✓  Activer cette image")
        self._btn_delete.setEnabled(has)

        # Miniatures (rebuild)
        while self._thumb_lay.count() > 1:
            item = self._thumb_lay.takeAt(0)
            if item and item.widget():
                item.widget().deleteLater()
        for i, path in enumerate(self._paths):
            thumb = QLabel()
            thumb.setFixedSize(106, 62)
            thumb.setCursor(Qt.CursorShape.PointingHandCursor)
            pix = QPixmap(path).scaled(
                106, 62,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            pix = pix.copy((pix.width() - 106) // 2, (pix.height() - 62) // 2, 106, 62)
            thumb.setPixmap(pix)
            # ACTIVE = SOULIGNÉE d'un trait vert néon ; SÉLECTIONNÉE = rectangle
            # néon (demande Matthieu 2026-07-28 : l'encadré de l'active se
            # confondait avec la sélection — impossible de savoir laquelle
            # partirait comme plaque du plan). Une vignette peut être les deux :
            # rectangle néon ET souligné vert.
            _cadre = CP["accent"] if i == self._current_idx else CP["border"]
            _style = f"border:2px solid {_cadre};border-radius:4px;"
            if i == self._active_idx:
                _style += f"border-bottom:4px solid {CP['green']};"
            thumb.setStyleSheet(_style)
            thumb.setToolTip(
                translate("Image active du plan") if i == self._active_idx
                else "")

            def _make_jump(idx):
                def _handler(_e):
                    self._current_idx = idx
                    self._refresh()
                return _handler
            thumb.mousePressEvent = _make_jump(i)
            self._thumb_lay.insertWidget(i, thumb)

        self._refresh_chain_row()

    def _refresh_chain_row(self):
        """Rangée CHAÎNE (mapping + mode chaîne) : DÉPART → ARRIVÉE.

        Demande Matthieu 2026-07-30 : « dans le mood du premier plan en mode
        I2V on doit avoir deux vignettes, l'une pour start et l'autre pour
        end. Pareil pour les autres plans mais start reprend l'image end
        active du plan précédent. » Le départ est RÉSOLU à l'affichage
        (core/live_chain) — jamais stocké, jamais une frame vidéo."""
        if not hasattr(self, "_chain_row"):
            return
        from core import live_chain as _lc
        try:
            show = self._is_mapping() and _lc.get_gen_mode() == _lc.MODE_CHAIN
        except Exception:
            show = False
        _was = not self._chain_row.isHidden()
        self._chain_row.setVisible(show)
        if _was != show:
            # La rangée qui (dis)paraît change la hauteur de l'aperçu SANS
            # resizeEvent : recaler le pixmap une fois le layout posé.
            QTimer.singleShot(0, self._rescale_preview)
        if not show:
            return
        _premier = _lc.previous_shot(self._shot) is None
        start = _lc.chain_start_for(self._shot)
        end = self._paths[self._active_idx] if self._paths else ""

        def _fill(lbl, path, empty_txt):
            if path and os.path.isfile(path):
                pix = QPixmap(path).scaled(
                    106, 62,
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    Qt.TransformationMode.SmoothTransformation)
                pix = pix.copy((pix.width() - 106) // 2,
                               (pix.height() - 62) // 2, 106, 62)
                lbl.setPixmap(pix)
                lbl.setText("")
            else:
                lbl.clear()
                lbl.setText(translate(empty_txt))

        _fill(self._chain_start_thumb, start,
              "État 0\nà générer" if _premier
              else "Mood du plan\nprécédent absent")
        self._chain_start_cap.setText(
            translate("Départ — état 0 (plan 1)") if _premier
            else translate("Départ — arrivée du plan précédent"))
        _fill(self._chain_end_thumb, end, "Aucun Mood\nactif")
        self._chain_end_cap.setText(translate("Arrivée — image active"))

        # La vignette DÉPART du premier plan est un point d'ACTION (demande
        # Matthieu 2026-07-30 : générer ou importer sans passer par le lot).
        # Pour les plans suivants, le départ appartient au plan précédent.
        if _premier:
            self._chain_start_thumb.setCursor(Qt.CursorShape.PointingHandCursor)
            self._chain_start_thumb.setToolTip(translate(
                "Image de DÉPART du plan 1 (état 0)\n"
                "Cliquer : ✦ Générer l'état 0  ou  ⬆ Importer une image"))

            def _start_menu(_e, _self=self):
                from PyQt6.QtWidgets import QMenu
                m = QMenu(_self)
                m.addAction(translate("✦  Générer l'état 0"),
                            _self._generate_start_image)
                m.addAction(translate("⬆  Importer une image"),
                            _self._import_start_image)
                try:
                    _pos = _self._chain_start_thumb.mapToGlobal(_e.pos())
                except Exception:
                    _pos = _self._chain_start_thumb.mapToGlobal(
                        _self._chain_start_thumb.rect().center())
                m.exec(_pos)
            self._chain_start_thumb.mousePressEvent = _start_menu
        else:
            self._chain_start_thumb.setCursor(Qt.CursorShape.ArrowCursor)
            self._chain_start_thumb.setToolTip(translate(
                "Départ = arrivée du plan précédent — il se génère depuis la "
                "fenêtre Mood du plan précédent"))
            self._chain_start_thumb.mousePressEvent = lambda _e: None

    def _generate_start_image(self):
        """Génère l'image de DÉPART (état 0) du premier plan — même chemin que
        le lot (`api.apercu.run_start_image`), sans passer par lui."""
        if getattr(self, "_start_worker", None) and self._start_worker.isRunning():
            return
        import core.style as style_api
        try:
            _style = style_api.get_image_suffix() or ""
        except Exception:
            _style = ""
        _opts = {"resolution": self._res_combo.resolution_key(),
                 "aspect_ratio": self._ratio_combo.ratio(),
                 "engine": self._current_engine()}
        self._start_worker = _StartImageWorker(self._shot, _style, _opts)
        self._start_worker.done.connect(self._on_start_image_done)
        self._start_loading("Image de départ (état 0)…")
        self._start_worker.start()

    def _on_start_image_done(self, path: str):
        self._stop_loading()
        self._status_lbl.setText(
            translate("Image de départ générée ✓") if path else
            translate("Échec de l'image de départ — réessaie."))
        self._status_lbl.show()
        self._refresh_chain_row()

    def _import_start_image(self):
        """Importer une image comme DÉPART (état 0) — demande Matthieu
        2026-07-30 : réutiliser une image déjà générée ou un fichier à soi.
        Copiée dans le dossier du plan, référencée par le sidecar (jamais
        dans la galerie)."""
        from ui.dialog_image_library import ImageLibraryDialog
        paths = ImageLibraryDialog.pick(self)
        if not paths or not (paths[0] and os.path.isfile(paths[0])):
            return
        import shutil
        dest = sb_api.get_apercu_dir(self._shot["id"])
        os.makedirs(dest, exist_ok=True)
        base, ext = os.path.splitext(os.path.basename(paths[0]))
        dst = os.path.join(dest, f"start_import_{base}{ext}")
        i = 1
        while os.path.exists(dst):
            dst = os.path.join(dest, f"start_import_{base}_{i}{ext}")
            i += 1
        try:
            shutil.copy2(paths[0], dst)
        except OSError:
            return
        from core import live_chain as _lc
        _lc.set_start_image(self._shot["id"], dst)
        self._status_lbl.setText(translate("Image de départ importée ✓"))
        self._status_lbl.show()
        self._refresh_chain_row()

    def _maybe_chain_start(self):
        """« Générer une variation » du PREMIER plan produit AUSSI son image de
        DÉPART quand elle manque (constat Matthieu 2026-07-30 : seule la fin
        sortait). Garde stricte : jamais de re-génération si elle existe —
        pas de coût caché."""
        try:
            from core import live_chain as _lc
            if not (self._is_mapping()
                    and _lc.get_gen_mode() == _lc.MODE_CHAIN):
                return
            if _lc.previous_shot(self._shot) is not None:
                return
            if _lc.get_start_image(self._shot.get("id", "")):
                return
            self._generate_start_image()
        except Exception:
            pass

    def _rescale_preview(self):
        """Recale le pixmap de l'aperçu sur la taille COURANTE du label.

        Appelé par resizeEvent, mais AUSSI quand la rangée chaîne
        apparaît/disparaît : la fenêtre ne bouge alors pas d'un pixel (aucun
        resizeEvent) alors que la hauteur du label change — l'image restait
        calibrée pour l'ancienne hauteur et MORDAIT sur la rangée (constat
        Matthieu 2026-07-30, capture à l'appui)."""
        if getattr(self, "_img_lbl", None) is None or self._img_lbl.isHidden():
            return   # aperçu replié : rien à recaler (refait au dépliage)
        if self._paths and 0 <= self._current_idx < len(self._paths):
            pix = QPixmap(self._paths[self._current_idx])
            if not pix.isNull():
                scaled = pix.scaled(
                    self._img_lbl.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                self._img_lbl.setPixmap(scaled)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._rescale_preview()

    # ── Actions ───────────────────────────────────────────────────────────────

    def _nav(self, delta: int):
        new_idx = self._current_idx + delta
        if 0 <= new_idx < len(self._paths):
            self._current_idx = new_idx
            self._refresh()

    # ── Rognage à la façade (Mapping) ─────────────────────────────────────────

    @staticmethod
    def _is_mapping() -> bool:
        """Séquence Mapping courante ? (le rognage n'a de sens que là)."""
        try:
            return sb_api.get_namespace() == "live_seq_mapping"
        except Exception:
            return False

    def _activate(self):
        if not self._paths:
            return
        self._active_idx = self._current_idx
        sb_api.save_apercus(self._shot["id"], self._paths, self._active_idx)
        self.apercu_changed.emit(self._shot["id"], self._paths[self._active_idx])
        self._refresh()

    def _delete(self):
        if not self._paths or not (0 <= self._current_idx < len(self._paths)):
            return
        path = self._paths[self._current_idx]
        # Supprimer le fichier sur disque
        try:
            if os.path.isfile(path):
                os.remove(path)
        except OSError:
            pass
        self._paths.pop(self._current_idx)
        # Recalculer l'index actif
        if self._paths:
            self._active_idx = min(self._active_idx, len(self._paths) - 1)
            self._current_idx = min(self._current_idx, len(self._paths) - 1)
        else:
            self._active_idx  = 0
            self._current_idx = 0
        sb_api.save_apercus(self._shot["id"], self._paths, self._active_idx)
        active_path = self._paths[self._active_idx] if self._paths else ""
        self.apercu_changed.emit(self._shot["id"], active_path)
        self._refresh()

    def _sync_generate_label(self, *_):
        """Le bouton dit ce qu'il va faire : « une » ou « N » variations."""
        try:
            n = self._spin_variations.value()
        except Exception:
            n = 1
        self._btn_generate.setText(
            translate("✦  Générer une variation") if n == 1
            else translate("✦  Générer") + f" {n} " + translate("variations"))

    def _disconnect_worker(self):
        if self._worker is None:
            return
        try:
            self._worker.progress.disconnect(self._on_progress)
            self._worker.finished.disconnect(self._on_generated)
            self._worker.multi_finished.disconnect(self._on_generated_multi)
            self._worker.failed.disconnect(self._on_failed)
        except Exception:
            pass

    def _park_compose_worker(self):
        """Un worker de composition qui survit au dialogue émettrait vers un
        objet détruit. JAMAIS terminate() : état Qt corrompu et segfault sur le
        worker suivant."""
        try:
            self._compose_timer.stop()
        except Exception:
            pass
        if getattr(self, "_compose_worker", None) is not None:
            try:
                from core.worker import abandon_thread
                abandon_thread(self._compose_worker)
            except Exception:
                pass
            self._compose_worker = None

    def accept(self):
        self._disconnect_worker()
        self._park_compose_worker()
        super().accept()

    def reject(self):
        self._disconnect_worker()
        self._park_compose_worker()
        super().reject()

    def _import_image(self):
        """Importer un mood (bibliothèque ou disque) — copié dans le dossier du plan,
        au même titre qu'un mood généré : navigable, activable, supprimable."""
        from ui.dialog_image_library import ImageLibraryDialog
        paths = ImageLibraryDialog.pick(self)
        if not paths:
            return
        import shutil
        dest = sb_api.get_apercu_dir(self._shot["id"])
        os.makedirs(dest, exist_ok=True)
        added = 0
        for src in paths:
            if not (src and os.path.isfile(src)):
                continue
            base, ext = os.path.splitext(os.path.basename(src))
            dst = os.path.join(dest, f"import_{base}{ext}")
            i = 1
            while os.path.exists(dst):
                dst = os.path.join(dest, f"import_{base}_{i}{ext}")
                i += 1
            try:
                shutil.copy2(src, dst)
            except OSError:
                continue
            self._paths.append(dst)
            added += 1
        if not added:
            return
        self._current_idx = len(self._paths) - 1
        sb_api.save_apercus(self._shot["id"], self._paths, self._active_idx)
        self._status_lbl.setText(translate("Image(s) importée(s) — clique « Activer » pour en faire le mood du plan."))
        self._status_lbl.show()
        self._refresh()

    def _cancel_generation(self):
        """Arrête la génération en cours SANS perdre ce qui est déjà obtenu.

        JAMAIS `QThread.terminate()` : l'état Qt/Python en ressort corrompu et le
        worker SUIVANT part en segfault. `abandon_thread` bloque les signaux,
        demande l'interruption et garde une référence anti-GC — la boucle des
        variations la teste entre deux tirages et sort proprement.

        Les variations déjà enregistrées restent : elles ont été écrites au fil
        de l'eau, elles sont valides, et les jeter parce qu'on interrompt la
        suite n'aurait aucun sens.
        """
        try:
            if self._worker is not None:
                self._disconnect_worker()
                try:
                    from core.worker import abandon_thread
                    abandon_thread(self._worker)
                except Exception:
                    pass
                self._worker = None
            self._stop_loading()
            self._status_lbl.setText(translate("Génération annulée."))
            self._status_lbl.show()
            self._restore_after_generation()
            # Ce qui a été produit avant l'arrêt doit apparaître.
            self._load()
            self._refresh()
        except Exception:
            self._restore_after_generation()

    def _restore_after_generation(self):
        """Rend la main : boutons réactivés, « Annuler » masqué."""
        try:
            self._btn_cancel_gen.setVisible(False)
            self._btn_generate.setEnabled(True)
            self._btn_inspire.setEnabled(True)
        except Exception:
            pass

    def _generate(self):
        # Le moteur est choisi DANS la fenêtre (combo au-dessus du prompt) : plus
        # de fenêtre intermédiaire, et le prompt affiché est déjà écrit pour lui.
        self._start_generation(engine=self._current_engine())

    def _generate_from_image(self):
        """Mood inspiré : l'image choisie sert de DA (transposée, jamais collée)."""
        from ui.dialog_image_library import ImageLibraryDialog
        paths = ImageLibraryDialog.pick(self)
        if not paths:
            return
        self._start_generation(inspiration_ref=paths[0], engine=self._current_engine())

    def _start_generation(self, inspiration_ref: str = "", engine: str = ""):
        from api.apercu import MoodGenerationWorker
        apercu_dir  = sb_api.get_apercu_dir(self._shot["id"])
        custom_prompt = self._prompt_edit.toPlainText().strip()
        self._disconnect_worker()
        # La définition part TOUJOURS, même sans moteur explicite : l'ancien
        # `options=None` quand `engine` était vide aurait fait retomber le Mood
        # sur le défaut de l'API et rendu le sélecteur inopérant une fois sur deux.
        _opts = {"resolution": self._res_combo.resolution_key(),
                 "aspect_ratio": self._ratio_combo.ratio()}
        # Cases des références (même liste que l'encart et le compositeur).
        _opts.update(self._shot.get("_ref_opts") or {})
        if engine:
            _opts["engine"] = engine
        self._worker = MoodGenerationWorker(self._shot, apercu_dir,
                                            custom_prompt=custom_prompt,
                                            inspiration_ref=inspiration_ref,
                                            options=_opts,
                                            variations=self._spin_variations.value())
        self._worker.progress.connect(self._on_progress)
        self._worker.finished.connect(self._on_generated)
        self._worker.multi_finished.connect(self._on_generated_multi)
        self._worker.failed.connect(self._on_failed)
        self._btn_cancel_gen.setVisible(True)
        self._btn_generate.setEnabled(False)
        self._btn_inspire.setEnabled(False)
        self._btn_activate.setEnabled(False)
        self._start_loading("Mood inspiré de l'image…" if inspiration_ref
                            else "Génération du Mood…")
        self._worker.start()

    def _on_progress(self, msg: str):
        self._status_lbl.setText(translate(msg))

    def _on_generated(self, path: str):
        self._stop_loading()
        self._restore_after_generation()
        if path and os.path.isfile(path):
            self._paths.append(path)
            self._current_idx = len(self._paths) - 1
            sb_api.save_apercus(self._shot["id"], self._paths, self._active_idx)
        self._refresh()
        if path and os.path.isfile(path):
            self._maybe_chain_start()

    def _on_generated_multi(self, paths: list):
        """Série de variations. On se place sur la PREMIÈRE des nouvelles : c'est
        celle qu'on vient de demander, et la navigation permet de parcourir les
        suivantes sans en manquer une."""
        self._stop_loading()
        self._restore_after_generation()
        _new = [p for p in (paths or []) if p and os.path.isfile(p)]
        if _new:
            _first = len(self._paths)
            self._paths.extend(_new)
            self._current_idx = _first
            sb_api.save_apercus(self._shot["id"], self._paths, self._active_idx)
        self._refresh()
        if _new:
            self._maybe_chain_start()

    def _on_failed(self, error: str):
        self._stop_loading()
        self._status_lbl.setText(f"Erreur : {error[:120]}")
        self._status_lbl.show()
        self._btn_generate.setEnabled(True)
        self._btn_inspire.setEnabled(True)
        self._btn_activate.setEnabled(bool(self._paths) and self._current_idx != self._active_idx)
