import os
from PyQt6.QtWidgets import (
    QDialog, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton,
    QLineEdit, QTextEdit, QComboBox, QProgressBar, QFileDialog,
    QMessageBox, QFrame, QScrollArea, QCheckBox, QSpinBox, QSizePolicy,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from ui.styles import CP, PANDORA_STYLESHEET
from ui.icons import claude_icon_pixmap, install_hover_icon
from ui.creative_panel import NanoBananaControlsPanel
from core.i18n import translate, to_source
import core.decors as decors_api
from core.decors import CATEGORIES
from api.nano_banana import (
    OptimizeDecorPromptWorker, OptimizeDecorWithReferencesWorker,
    OptimizeStyleReferenceWorker, GenerateItemWorker, GenerateDecorSheetWorker,
    GenerateFloorPlanWorker,
)


def _lbl(text, size=11, color=None):
    l = QLabel(text)
    l.setStyleSheet(
        f"color:{color or CP['text_secondary']};font-size:{size}px;background:transparent;border:none;"
    )
    return l


def _combo_ss():
    return (
        f"QComboBox{{background:{CP['bg3']};border:1px solid {CP['border']};"
        f"border-radius:6px;color:{CP['text_primary']};font-size:11px;padding:0 8px;}}"
        f"QComboBox:focus{{border-color:{CP['accent_dim']};}}"
        f"QComboBox:disabled{{color:{CP['text_dim']};border-color:{CP['border']};"
        f"background:{CP['bg2']};}}"
        f"QComboBox::drop-down{{border:none;width:20px;}}"
        f"QComboBox QAbstractItemView{{background:{CP['bg3']};border:1px solid {CP['border_bright']};"
        f"color:{CP['text_primary']};selection-background-color:{CP['accent_dim']};font-size:11px;padding:4px;}}"
    )


def _input(placeholder=""):
    e = QLineEdit()
    e.setPlaceholderText(placeholder)
    e.setFixedHeight(36)
    e.setStyleSheet(
        f"QLineEdit{{background:{CP['bg3']};border:1px solid {CP['border']};"
        f"border-radius:6px;color:{CP['text_primary']};font-size:12px;padding:0 10px;}}"
        f"QLineEdit:focus{{border-color:{CP['accent']};}}"
    )
    return e


class DecorDialog(QDialog):

    def __init__(self, parent=None, item: dict | None = None):
        super().__init__(parent)
        self._item            = item or {}
        from ui.visual_identity import prepare_owner
        prepare_owner(self, "decor", self._item)
        self._image_path      = self._item.get("image_path", "")
        self._ref_paths       = list(self._item.get("ref_paths", []))
        self._assigned_shots  = list(self._item.get("assigned_shots", []))
        self._assigned_sequences = [x for x in self._item.get("assigned_sequences", []) if isinstance(x, int)]
        self._worker_opt      = None
        self._worker_refs     = None
        self._worker_gen      = None
        self._floor_plan_worker = None   # plan vu de dessus généré avec le décor
        # Gallery of all generated image paths for this decor
        self._generated_images: list[str] = list(self._item.get("generated_images", []))
        if self._image_path and self._image_path not in self._generated_images and os.path.isfile(self._image_path):
            self._generated_images.insert(0, self._image_path)
        self._preview_idx: int = self._generated_images.index(self._image_path) if self._image_path in self._generated_images else 0
        self._saved_data      = None

        self.setWindowTitle("Créer un décor" if not item else "Modifier le décor")
        self.setStyleSheet(PANDORA_STYLESHEET + f"QDialog{{background:{CP['bg1']};}}")
        from ui.widgets import fit_dialog_to_screen
        fit_dialog_to_screen(self, 0.75, 0.84, 860, 540)

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_form(), 1)

        sep = QFrame()
        sep.setFixedWidth(1)
        sep.setStyleSheet(f"background:{CP['border']};")
        root.addWidget(sep)

        root.addWidget(self._build_panel(), 0)

        # Chat DA repliable (améliorer le prompt + réfs) — panneau droit partagé.
        from ui.element_chat_panel import ElementChatPanel
        self._chat_panel = ElementChatPanel(
            "decor", lambda p: self._prompt.setPlainText(p), self)
        root.addWidget(self._chat_panel, 0)

        from core.i18n import retranslate_widget
        retranslate_widget(self)
        if self._image_path:
            from ui.visual_identity import analyze_active_image
            analyze_active_image(self, self._image_path)

    # ── Formulaire ────────────────────────────────────────────────────────────

    def _build_form(self):
        # Conteneur extérieur : scroll (stretch) + boutons fixes en bas
        outer = QWidget()
        outer.setStyleSheet(f"background:{CP['bg1']};")
        outer_lay = QVBoxLayout(outer)
        outer_lay.setContentsMargins(0, 0, 0, 0)
        outer_lay.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(f"""
            QScrollArea{{background:{CP['bg1']};border:none;}}
            QScrollBar:vertical{{width:6px;background:{CP['bg2']};border-radius:3px;margin:0;}}
            QScrollBar::handle:vertical{{background:{CP['border_bright']};border-radius:3px;min-height:20px;}}
            QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{{height:0;}}
        """)

        w = QWidget()
        w.setStyleSheet(f"background:{CP['bg1']};")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(28, 24, 24, 24)
        lay.setSpacing(10)

        title = QLabel("Nouveau décor" if not self._item else "Modifier le décor")
        title.setStyleSheet(
            f"color:{CP['text_primary']};font-size:18px;font-weight:700;background:transparent;"
        )
        lay.addWidget(title)
        lay.addSpacing(2)

        # Nom + Catégorie
        row = QHBoxLayout()
        row.setSpacing(12)

        col_name = QVBoxLayout()
        col_name.setSpacing(4)
        col_name.addWidget(_lbl("Nom du décor"))
        self._name = _input("Ex: Château médiéval en ruines")
        self._name.setText(self._item.get("name", ""))
        col_name.addWidget(self._name)

        col_cat = QVBoxLayout()
        col_cat.setSpacing(4)
        col_cat.addWidget(_lbl("Catégorie"))
        self._cat = QComboBox()
        self._cat.addItems(CATEGORIES)
        self._cat.setCurrentText(self._item.get("category", CATEGORIES[0]))
        self._cat.setFixedHeight(36)
        self._cat.setStyleSheet(
            f"QComboBox{{background:{CP['bg3']};border:1px solid {CP['border']};"
            f"border-radius:6px;color:{CP['text_primary']};font-size:12px;padding:0 10px;}}"
            f"QComboBox::drop-down{{border:none;width:20px;}}"
            f"QComboBox QAbstractItemView{{background:{CP['bg3']};border:1px solid {CP['border_bright']};"
            f"color:{CP['text_primary']};selection-background-color:{CP['accent_dim']};}}"
        )
        col_cat.addWidget(self._cat)

        row.addLayout(col_name, 2)
        row.addLayout(col_cat, 1)
        lay.addLayout(row)

        # ── Sections REPLIABLES (2026-07-31) ─────────────────────────────────
        # La fiche accumulait une douzaine de contrôles empilés : illisible, et
        # le prompt se retrouvait noyé. Le nom, la catégorie et le prompt
        # restent visibles ; tout le reste est rangé dans des sections repliées
        # par défaut. Les 5 menus (usage des références, style, mode, moteur,
        # format) sont réunis dans UNE section « Réglages de génération ».
        from ui.collapsible import CollapsibleSection
        self._sec_refs = CollapsibleSection("🖼  Références visuelles", expanded=False)
        self._sec_settings = CollapsibleSection("⚙  Réglages de génération", expanded=False)
        self._sec_creative = CollapsibleSection("🎨  Contrôles créatifs", expanded=False)

        # Avertissement
        warn = QLabel(
            "⚠  Nano Banana applique des filtres de contenu (ByteDance / fal.ai). "
            "Reformule le prompt en cas d'erreur."
        )
        warn.setWordWrap(True)
        warn.setStyleSheet(
            f"color:{CP['orange']};font-size:10px;font-family:'Consolas',monospace;"
            f"background:rgba(255,140,66,0.08);border:1px solid rgba(255,140,66,0.25);"
            f"border-radius:6px;padding:8px 10px;"
        )
        lay.addWidget(warn)

        # Prompt + cloud
        ph = QHBoxLayout()
        ph.setContentsMargins(0, 0, 0, 0)
        ph.addWidget(_lbl("Prompt pour Nano Banana"))
        ph.addStretch()

        self._btn_cloud = QPushButton()
        self._btn_cloud.setFixedSize(26, 26)
        self._btn_cloud.setToolTip("Optimiser avec Claude\nAdapté aux décors de production cinéma.")
        self._btn_cloud.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_cloud.setStyleSheet("""
            QPushButton{background:transparent;border:none;border-radius:5px;padding:0;}
            QPushButton:hover{background:rgba(78,205,196,0.12);}
            QPushButton:pressed{background:rgba(78,205,196,0.22);}
            QPushButton:disabled{opacity:0.3;}
        """)
        pix_n = claude_icon_pixmap(15, CP["text_dim"])
        pix_h = claude_icon_pixmap(15, CP["accent"])
        if not pix_n.isNull():
            install_hover_icon(self._btn_cloud, pix_n, pix_h, icon_size=15)
        else:
            self._btn_cloud.setText("☁")
        self._btn_cloud.clicked.connect(self._on_optimize)
        # « Améliorer le prompt » (☁) RETIRÉ — fonction jugée inutile/instable.
        # _btn_cloud reste créé (non affiché) pour ne casser aucune autre référence.
        self._btn_cloud.setVisible(False)
        lay.addLayout(ph)

        self._prompt = QTextEdit()
        self._prompt.setPlaceholderText(
            "Décris le décor / lieu de tournage…\n"
            "Ex: Medieval castle ruins at golden hour, overgrown stone walls, dramatic fog.\n\n"
            "Clique sur ☁ pour optimiser via Claude."
        )
        self._prompt.setPlainText(self._item.get("prompt", ""))
        # ÉLASTIQUE (demande Matthieu 2026-07-31) : le prompt prend toute la
        # place laissée libre quand les sections sont repliées, et revient à
        # sa hauteur minimale quand on les déplie. Hauteur FIXE auparavant :
        # 100 px même sur une fiche vide, alors qu'un prompt de décor fait
        # facilement dix lignes.
        self._prompt.setMinimumHeight(100)
        self._prompt.setSizePolicy(QSizePolicy.Policy.Preferred,
                                   QSizePolicy.Policy.Expanding)
        self._prompt.setStyleSheet(
            f"QTextEdit{{background:{CP['bg3']};border:1px solid {CP['border']};"
            f"border-radius:6px;color:{CP['text_primary']};font-size:12px;padding:8px;}}"
            f"QTextEdit:focus{{border-color:{CP['accent']};}}"
        )
        lay.addWidget(self._prompt, 1)   # 1 = c'est LUI qui absorbe l'espace libre

        # Références visuelles — dans leur section repliable
        lay.addWidget(self._sec_refs)
        rh = QHBoxLayout()
        rh.addStretch()
        self._refs_hint_lbl = _lbl("Claude enrichit le prompt", size=10, color=CP["text_dim"])
        rh.addWidget(self._refs_hint_lbl)
        self._sec_refs.add_layout(rh)

        self._refs_scroll = QScrollArea()
        self._refs_scroll.setFixedHeight(76)
        self._refs_scroll.setWidgetResizable(True)
        self._refs_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._refs_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._refs_scroll.setStyleSheet(f"""
            QScrollArea{{background:{CP['bg2']};border:1px solid {CP['border']};border-radius:8px;}}
            QScrollBar:horizontal{{height:4px;background:{CP['bg3']};border-radius:2px;}}
            QScrollBar::handle:horizontal{{background:{CP['border_bright']};border-radius:2px;min-width:20px;}}
            QScrollBar::add-line:horizontal,QScrollBar::sub-line:horizontal{{width:0;}}
        """)
        self._refs_container = QWidget()
        self._refs_container.setStyleSheet(f"background:{CP['bg2']};")
        self._refs_layout = QHBoxLayout(self._refs_container)
        self._refs_layout.setContentsMargins(8, 8, 8, 8)
        self._refs_layout.setSpacing(8)
        self._refs_scroll.setWidget(self._refs_container)
        self._refresh_refs()
        self._sec_refs.add_widget(self._refs_scroll)

        # ── Réglages de génération : les 5 menus réunis ──────────────────────
        lay.addWidget(self._sec_settings)

        # Usage des références
        _ur = QHBoxLayout()
        _ur.setSpacing(8)
        _ur_lbl = _lbl("Usage des références")
        _ur_lbl.setFixedWidth(130)
        _ur.addWidget(_ur_lbl)
        self._ref_usage_combo = QComboBox()
        self._ref_usage_combo.addItem("🌟  Inspiration  —  Claude enrichit le prompt", "inspiration")
        self._ref_usage_combo.addItem("🎨  Style pictural  —  extrait et applique le style visuel", "style")
        self._ref_usage_combo.addItem("🎯  Fidélité exacte  —  la photo part au moteur (NB2 Edit)", "fidelity")
        self._ref_usage_combo.setFixedHeight(30)
        self._ref_usage_combo.setStyleSheet(_combo_ss())
        _saved_usage = self._item.get("ref_usage_key", "inspiration")
        for _i in range(self._ref_usage_combo.count()):
            if self._ref_usage_combo.itemData(_i) == _saved_usage:
                self._ref_usage_combo.setCurrentIndex(_i)
                break
        self._ref_usage_combo.currentIndexChanged.connect(self._on_ref_usage_changed)
        _ur.addWidget(self._ref_usage_combo, 1)
        self._sec_settings.add_layout(_ur)

        # Style d'image
        style_row = QHBoxLayout()
        style_row.setSpacing(8)
        style_lbl = _lbl("Style d'image")
        style_lbl.setFixedWidth(130)
        style_row.addWidget(style_lbl)
        from ui.style_combo import populate as _populate_styles
        self._style_combo = QComboBox()
        # Liste partagée (ui/style_combo) : « Style de la note de réalisation »
        # en tête, puis le style du projet, puis les styles par famille.
        _populate_styles(self._style_combo,
                         saved_key=self._item.get("decor_style_key", ""))
        self._style_combo.setFixedHeight(36)
        self._style_combo.setStyleSheet(
            f"QComboBox{{background:{CP['bg3']};border:1px solid {CP['border']};"
            f"border-radius:6px;color:{CP['text_primary']};font-size:11px;padding:0 8px;}}"
            f"QComboBox:focus{{border-color:{CP['accent']};}}"
            f"QComboBox::drop-down{{border:none;width:20px;}}"
            f"QComboBox QAbstractItemView{{background:{CP['bg3']};border:1px solid {CP['border_bright']};"
            f"color:{CP['text_primary']};selection-background-color:{CP['accent_dim']};"
            f"font-size:11px;padding:4px;}}"
        )
        style_row.addWidget(self._style_combo, 1)
        self._sec_settings.add_layout(style_row)
        # Appliquer l'état initial selon l'usage de référence sauvegardé
        self._on_ref_usage_changed()

        # Mode de génération + bouton
        mode_row = QHBoxLayout()
        mode_row.setSpacing(8)
        _mode_lbl = _lbl("Mode")
        _mode_lbl.setFixedWidth(130)
        mode_row.addWidget(_mode_lbl)
        self._gen_mode = QComboBox()
        self._gen_mode.addItem("🖼  Image unique", "single")
        self._gen_mode.addItem("🗺  Sheet 4 vues  (avant · arrière · gauche · droite)", "sheet")
        # « Les 7 vues de la pièce » RETIRÉ (Matthieu 29/10/2026 : « la partie 7 vues
        # ne marche vraiment pas du tout, on l'enlève ; on garde la génération de
        # décors classique avec les plans des décors »). Le plan d'architecte vu
        # de dessus reste généré avec le décor (« Créer le plan du décor »).
        self._gen_mode.setCurrentIndex(0)   # Image unique par défaut
        self._gen_mode.setFixedHeight(34)
        self._gen_mode.setToolTip(
            "Image unique (défaut) : vue principale du décor.\n"
            "Sheet 4 vues : image 2×2 montrant le même lieu depuis 4 angles.\n"
            "Le plan d'architecte vu de dessus est créé avec le décor."
        )
        self._gen_mode.setStyleSheet(
            f"QComboBox{{background:{CP['bg3']};border:1px solid {CP['border']};"
            f"border-radius:6px;color:{CP['text_primary']};font-size:12px;padding:0 10px;}}"
            f"QComboBox::drop-down{{border:none;width:20px;}}"
            f"QComboBox QAbstractItemView{{background:{CP['bg3']};border:1px solid {CP['border_bright']};"
            f"color:{CP['text_primary']};selection-background-color:{CP['accent_dim']};}}"
        )
        mode_row.addWidget(self._gen_mode, 1)
        self._sec_settings.add_layout(mode_row)

        # Deux choix explicites pour le workflow « 7 vues » : le premier moteur
        # crée l'image maîtresse ; le second doit savoir ÉDITER des références et
        # produit le plan d'architecture puis les six vues raccordées.
        from core.config import load_config as _lc_m
        from core.image_engines import engine_choices as _eng_choices
        from core.image_engines import reference_engine_choices as _ref_eng_choices

        _m_row = QHBoxLayout()
        _m_row.setSpacing(8)
        _m_lbl = _lbl("Modèle")   # « Image de départ » datait des 7 vues (retirées le 29/10/2026)
        _m_lbl.setFixedWidth(130)
        _m_row.addWidget(_m_lbl)
        self._model_combo = QComboBox()
        for _mk, _mlbl in _eng_choices():
            self._model_combo.addItem(_mlbl, _mk)
        _mi = self._model_combo.findData(
            self._item.get("image_model_key") or _lc_m().get("image_model", "nb2"))
        if _mi >= 0:
            self._model_combo.setCurrentIndex(_mi)
        self._model_combo.setFixedHeight(30)
        self._model_combo.setStyleSheet(_combo_ss())
        _m_row.addWidget(self._model_combo, 1)
        self._sec_settings.add_layout(_m_row)
        # UNE entrée « ComfyUI » + la ligne Gabarit / Calcul (ui/comfy_choice).
        from ui.comfy_choice import attach_comfy
        attach_comfy(self._model_combo, "image", layout=self._sec_settings)

        # Format (ratio) + Définition (résolution) — composants PARTAGÉS
        # (ui/widgets.py), identiques dans tous les dialogues d'éléments.
        # « Automatique » laisse la règle historique du décor : 16:9.
        from ui.widgets import RatioCombo, ResolutionCombo
        _fmt_row = QHBoxLayout()
        _fmt_row.setSpacing(8)
        _fmt_lbl = _lbl("Format")
        _fmt_lbl.setFixedWidth(130)
        _fmt_row.addWidget(_fmt_lbl)
        self._ratio_combo = RatioCombo(auto_hint="16:9")
        _fmt_row.addWidget(self._ratio_combo, 1)
        _def_lbl = _lbl("Définition")
        _fmt_row.addWidget(_def_lbl)
        self._res_combo = ResolutionCombo()
        _fmt_row.addWidget(self._res_combo, 1)
        self._sec_settings.add_layout(_fmt_row)

        self._reference_model_row = QWidget()
        self._reference_model_row.setStyleSheet("background:transparent;")
        _rm_row = QHBoxLayout(self._reference_model_row)
        _rm_row.setContentsMargins(0, 0, 0, 0)
        _rm_row.setSpacing(8)
        _rm_lbl = _lbl("Plan + raccords")
        _rm_lbl.setFixedWidth(130)
        _rm_row.addWidget(_rm_lbl)
        self._reference_model_combo = QComboBox()
        for _mk, _mlbl in _ref_eng_choices():
            self._reference_model_combo.addItem(_mlbl, _mk)
        _ri = self._reference_model_combo.findData(
            self._item.get("room_reference_model") or "nb2")
        if _ri >= 0:
            self._reference_model_combo.setCurrentIndex(_ri)
        self._reference_model_combo.setFixedHeight(30)
        self._reference_model_combo.setStyleSheet(_combo_ss())
        self._reference_model_combo.setToolTip(
            "Uniquement les moteurs fal.ai dotés d'un endpoint d'édition : "
            "ils reprennent l'image maîtresse, puis le plan d'architecture."
        )
        _rm_row.addWidget(self._reference_model_combo, 1)
        self._sec_settings.add_widget(self._reference_model_row)

        self._reference_model_hint = QLabel(
            "Le premier moteur crée le plan d'ensemble. Le second reprend cette "
            "image pour le plan vu de dessus, puis reprend les deux références "
            "pour conserver la même pièce dans les 6 vues."
        )
        self._reference_model_hint.setWordWrap(True)
        self._reference_model_hint.setStyleSheet(
            f"color:{CP['text_dim']};font-size:9px;background:transparent;border:none;"
        )
        self._sec_settings.add_widget(self._reference_model_hint)
        self._gen_mode.currentIndexChanged.connect(self._on_generation_mode_changed)
        self._style_combo.currentIndexChanged.connect(self._update_suffix_edit)
        _sfx_lbl = QLabel("↓  Suffix de style injecté (modifiable) :")
        _sfx_lbl.setStyleSheet(
            f"color:{CP['text_dim']};font-size:9px;background:transparent;border:none;"
        )
        self._sec_settings.add_widget(_sfx_lbl)
        self._suffix_edit = QTextEdit()
        self._suffix_edit.setFixedHeight(54)
        self._suffix_edit.setStyleSheet(
            f"QTextEdit{{background:{CP['bg2']};border:1px solid {CP['border']};"
            f"border-radius:6px;color:#ff8c69;font-size:9px;"
            f"font-family:'Consolas',monospace;padding:4px;}}"
            f"QTextEdit:focus{{border-color:{CP['accent']};}}"
        )
        self._suffix_edit.setPlaceholderText(
            "Vide — sélectionnez un Style d'image ci-dessus ou définissez le Style du projet"
        )
        self._suffix_edit.setToolTip(
            "Suffixe de style ajouté automatiquement au prompt (affiché en orange).\n"
            "Inclut la caméra/optique définie dans Image & Son si configurée.\n"
            "Modifiable librement — ce texte est envoyé tel quel à l'API."
        )
        self._sec_settings.add_widget(self._suffix_edit)
        self._update_suffix_edit()

        # Contrôles créatifs — leur propre section repliable
        self._creative = NanoBananaControlsPanel()
        self._sec_creative.add_widget(self._creative)
        lay.addWidget(self._sec_creative)

        _gen_row = QHBoxLayout()
        _gen_row.setSpacing(8)
        btn_gen = QPushButton("🎨  Générer l'image")
        btn_gen.setFixedHeight(40)
        btn_gen.setStyleSheet(
            f"QPushButton{{background:{CP['accent']};color:#07080f;"
            f"border:none;border-radius:8px;font-size:12px;font-weight:700;}}"
            f"QPushButton:hover{{background:#6eded6;}}"
            f"QPushButton:pressed{{background:{CP['accent_dim']};color:#fff;}}"
            f"QPushButton:disabled{{background:{CP['bg3']};color:{CP['text_dim']};}}"
        )
        btn_gen.clicked.connect(self._on_generate)
        self._btn_gen = btn_gen
        _gen_row.addWidget(btn_gen, 1)
        _x_lbl = QLabel("×")
        _x_lbl.setFixedWidth(14)
        _x_lbl.setStyleSheet(f"color:{CP['text_dim']};font-size:12px;background:transparent;")
        _gen_row.addWidget(_x_lbl)
        self._spinbox_count = QSpinBox()
        self._spinbox_count.setRange(1, 4)
        self._spinbox_count.setValue(1)
        self._spinbox_count.setFixedSize(50, 40)
        self._spinbox_count.setToolTip("Nombre d'images à générer (1–4) — choisir parmi les résultats")
        self._spinbox_count.setStyleSheet(
            f"QSpinBox{{background:{CP['bg3']};border:1px solid {CP['border']};"
            f"border-radius:6px;color:{CP['text_primary']};font-size:12px;font-weight:700;"
            f"padding:0 4px;}}"
            f"QSpinBox::up-button,QSpinBox::down-button{{width:16px;border:none;"
            f"background:{CP['bg4']};border-radius:3px;}}"
        )
        _gen_row.addWidget(self._spinbox_count)
        self._on_generation_mode_changed()

        from core.config import get_image_price, load_config as _lc
        _price = get_image_price(_lc())
        price_lbl = QLabel(f"Génération décor  ·  {_price} / image  ·  Voir Manuel → Doublage & Tarifs")
        price_lbl.setStyleSheet(
            f"color:{CP['text_dim']};font-size:9px;"
            f"font-family:'Consolas',monospace;background:transparent;"
        )

        self._progress = QProgressBar()
        self._progress.setRange(0, 100)
        self._progress.setFixedHeight(4)
        self._progress.setVisible(False)
        self._progress.setStyleSheet(
            f"QProgressBar{{background:{CP['bg3']};border:none;border-radius:2px;}}"
            f"QProgressBar::chunk{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {CP['accent_dim']},stop:1 {CP['accent']});border-radius:2px;}}"
        )

        self._status = QLabel("")
        self._status.setWordWrap(True)
        self._status.setStyleSheet(
            f"color:{CP['text_dim']};font-size:10px;font-family:'Consolas',monospace;background:transparent;"
        )

        # PAS de addStretch() ici : l'espace libre doit aller au PROMPT
        # (addWidget(self._prompt, 1) plus haut), pas à un ressort en fin de
        # colonne qui le laisserait à 100 px sur une fiche presque vide.

        # Mise en page COMMUNE des fenêtres « Éditer » (ui/element_form_layout, 19/11/2026) :
        # les anciennes sections du décor sont vidées et leurs contrôles rangés comme ailleurs.
        from ui.element_form_layout import harmonize_form
        harmonize_form(self, lay,
                       extra_sources=(self._sec_refs.body_layout(), self._sec_settings.body_layout(),
                                      self._sec_creative.body_layout()),
                       gen_extras=(self._gen_mode, self._reference_model_row,
                                   self._reference_model_hint),
                       drop_widgets=(self._sec_refs, self._sec_settings, self._sec_creative))
        scroll.setWidget(w)
        outer_lay.addWidget(scroll, 1)

        # ── Barre d'action fixe (toujours visible — pas besoin de scroller) ──
        _action = QWidget()
        _action.setStyleSheet(f"background:{CP['bg1']};border-top:1px solid {CP['border']};")
        _action_lay = QVBoxLayout(_action)
        _action_lay.setContentsMargins(28, 10, 24, 4)
        _action_lay.setSpacing(6)
        _action_lay.addLayout(_gen_row)

        # Import direct d'une photo (sans génération) — parité avec les
        # personnages et les accessoires (demande utilisateur 2026-07-16). Pas de détourage ici :
        # un décor (lieu) se garde avec son fond.
        self._btn_import_photo = QPushButton("📁  Importer une photo")
        self._btn_import_photo.setFixedHeight(32)
        self._btn_import_photo.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_import_photo.setStyleSheet(
            f"QPushButton{{background:transparent;color:{CP['text_secondary']};"
            f"border:1px solid {CP['border']};border-radius:8px;"
            f"font-size:11px;font-weight:700;padding:0 14px;}}"
            f"QPushButton:hover{{background:{CP['bg3']};color:{CP['text_primary']};"
            f"border-color:{CP['border_bright']};}}"
        )
        self._btn_import_photo.setToolTip(translate("Utiliser une photo existante du décor plutôt que de le générer"))
        self._btn_import_photo.clicked.connect(self._import_photo)

        # Créer/régénérer le PLAN D'ARCHITECTE vu de dessus à la demande —
        # même plan que la section « Plan des décors » (page Décors), lu en
        # direct par la Mise en scène et le Plan de feu.
        self._btn_floor_plan = QPushButton("▦  Créer le plan du décor")
        self._btn_floor_plan.setFixedHeight(32)
        self._btn_floor_plan.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_floor_plan.setStyleSheet(
            f"QPushButton{{background:transparent;color:{CP['text_secondary']};"
            f"border:1px solid {CP['border']};border-radius:8px;"
            f"font-size:11px;font-weight:700;padding:0 14px;}}"
            f"QPushButton:hover{{background:{CP['bg3']};color:{CP['text_primary']};"
            f"border-color:{CP['border_bright']};}}"
            f"QPushButton:disabled{{color:{CP['text_dim']};border-color:{CP['border']};}}"
        )
        self._btn_floor_plan.setToolTip(translate(
            "Générer le plan d'architecte du décor (vu de dessus) — "
            "utilisé par la Mise en scène et le Plan de feu"))
        self._btn_floor_plan.clicked.connect(self._on_create_floor_plan)

        # Aligné sur « Générer l'image » : on réserve à droite la largeur du
        # « × » (14) + spinbox (50) + leurs espacements (8+8) = 80 px.
        _import_row = QHBoxLayout()
        _import_row.setSpacing(8)
        _import_row.addWidget(self._btn_import_photo, 1)
        _import_row.addWidget(self._btn_floor_plan, 1)
        _import_row.addSpacing(72)
        _action_lay.addLayout(_import_row)

        _action_lay.addWidget(price_lbl)
        from ui.style_engine_price import follow_style_engine_price
        follow_style_engine_price(price_lbl, self._model_combo)
        _action_lay.addWidget(self._progress)
        _action_lay.addWidget(self._status)
        from ui.visual_identity import make_identity_button
        _action_lay.addWidget(make_identity_button(self))
        outer_lay.addWidget(_action)

        # ── Boutons fixes en bas (hors scroll) ────────────────────────────────
        btn_bar = QWidget()
        btn_bar.setStyleSheet(
            f"background:{CP['bg1']};border-top:1px solid {CP['border']};"
        )
        btn_row = QHBoxLayout(btn_bar)
        btn_row.setContentsMargins(28, 12, 24, 12)
        btn_row.setSpacing(10)

        btn_cancel = QPushButton("Annuler")
        btn_cancel.setFixedHeight(40)
        btn_cancel.setStyleSheet(
            f"QPushButton{{background:transparent;color:{CP['text_secondary']};"
            f"border:1px solid {CP['border']};border-radius:8px;font-size:12px;font-weight:700;padding:0 18px;}}"
            f"QPushButton:hover{{background:{CP['bg3']};color:{CP['text_primary']};}}"
        )
        btn_cancel.clicked.connect(self.reject)

        btn_save = QPushButton("✓  Sauvegarder le décor")
        btn_save.setFixedHeight(40)
        btn_save.setStyleSheet(
            f"QPushButton{{background:{CP['accent2']};color:#ffffff;"
            f"border:none;border-radius:8px;font-size:12px;font-weight:700;padding:0 18px;}}"
            f"QPushButton:hover{{background:#9d8fff;}}"
        )
        btn_save.clicked.connect(self._on_save)

        btn_row.addWidget(btn_cancel)
        btn_row.addStretch()
        btn_row.addWidget(btn_save)
        outer_lay.addWidget(btn_bar)

        return outer

    # ── Panneau droit ─────────────────────────────────────────────────────────

    def _build_panel(self):
        w = QWidget()
        w.setFixedWidth(360)
        w.setStyleSheet(f"background:{CP['bg0']};")

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea{background:transparent;border:none;}")

        inner = QWidget()
        inner.setStyleSheet("background:transparent;")
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(20, 24, 20, 24)
        lay.setSpacing(12)

        lay.addWidget(_lbl("Aperçu", color=CP["text_secondary"]))

        self._preview = QLabel()
        self._preview.setFixedSize(260, 170)
        self._preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._preview.setStyleSheet(
            f"background:{CP['bg2']};border:1px solid {CP['border']};"
            f"border-radius:10px;color:{CP['text_dim']};font-size:13px;"
        )
        self._preview.setText("Aucune image\ngénérée")
        self._preview.setWordWrap(True)
        self._preview.setCursor(Qt.CursorShape.PointingHandCursor)
        self._preview.mousePressEvent = lambda e: self._show_fullsize()
        lay.addWidget(self._preview)

        # Navigation sous l'aperçu
        nav_row = QHBoxLayout()
        nav_row.setSpacing(6)
        self._btn_prev = QPushButton("‹")
        self._btn_prev.setFixedSize(26, 22)
        self._btn_prev.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_prev.setStyleSheet(
            f"QPushButton{{background:{CP['bg3']};color:{CP['text_secondary']};"
            f"border:1px solid {CP['border']};border-radius:5px;font-size:13px;font-weight:700;}}"
            f"QPushButton:hover{{color:{CP['text_primary']};border-color:{CP['border_bright']};}}"
            f"QPushButton:disabled{{opacity:0.3;}}"
        )
        self._btn_prev.clicked.connect(lambda: self._navigate_preview(-1))
        self._preview_counter = QLabel("")
        self._preview_counter.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._preview_counter.setStyleSheet(
            f"color:{CP['text_dim']};font-size:10px;background:transparent;"
        )
        self._btn_next = QPushButton("›")
        self._btn_next.setFixedSize(26, 22)
        self._btn_next.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_next.setStyleSheet(
            f"QPushButton{{background:{CP['bg3']};color:{CP['text_secondary']};"
            f"border:1px solid {CP['border']};border-radius:5px;font-size:13px;font-weight:700;}}"
            f"QPushButton:hover{{color:{CP['text_primary']};border-color:{CP['border_bright']};}}"
            f"QPushButton:disabled{{opacity:0.3;}}"
        )
        self._btn_next.clicked.connect(lambda: self._navigate_preview(1))
        nav_row.addStretch()
        nav_row.addWidget(self._btn_prev)
        nav_row.addWidget(self._preview_counter)
        nav_row.addWidget(self._btn_next)
        nav_row.addStretch()
        lay.addLayout(nav_row)

        self._btn_activate = QPushButton("✓  Activer")
        self._btn_activate.setFixedHeight(30)
        self._btn_activate.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_activate.setVisible(False)
        self._btn_activate.clicked.connect(self._activate_current)
        lay.addWidget(self._btn_activate)

        self._refresh_preview_nav()

        _act_row = QHBoxLayout()
        _act_row.setSpacing(6)
        self._btn_del_img = QPushButton("🗑  Supprimer cette image")
        self._btn_del_img.setFixedHeight(28)
        self._btn_del_img.setVisible(False)
        self._btn_del_img.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_del_img.setStyleSheet(
            f"QPushButton{{background:transparent;color:{CP['red']};"
            f"border:1px solid rgba(255,79,106,0.40);border-radius:7px;"
            f"font-size:10px;font-weight:600;padding:0 8px;}}"
            f"QPushButton:hover{{background:rgba(255,79,106,0.12);border-color:{CP['red']};}}"
        )
        self._btn_del_img.clicked.connect(self._on_delete_current_image)
        _act_row.addWidget(self._btn_del_img, 1)

        self._btn_panel_variation = QPushButton("🎲  Variation")
        self._btn_panel_variation.setFixedHeight(28)
        self._btn_panel_variation.setVisible(False)
        self._btn_panel_variation.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_panel_variation.setStyleSheet(
            f"QPushButton{{background:{CP['bg3']};color:{CP['text_secondary']};"
            f"border:1px solid {CP['border']};border-radius:7px;"
            f"font-size:10px;font-weight:600;padding:0 8px;}}"
            f"QPushButton:hover{{background:{CP['bg4']};color:{CP['text_primary']};"
            f"border-color:{CP['border_bright']};}}"
            f"QPushButton:disabled{{opacity:0.4;}}"
        )
        self._btn_panel_variation.clicked.connect(self._on_generate)
        _act_row.addWidget(self._btn_panel_variation, 1)
        lay.addLayout(_act_row)

        lay.addSpacing(8)

        # Utilisé dans les séquences
        lay.addWidget(_lbl("Utilisé dans les séquences :", color=CP["text_secondary"]))
        self._seqs_ctn = QWidget()
        self._seqs_ctn.setStyleSheet(
            f"QWidget{{background:{CP['bg2']};border:1px solid {CP['border']};"
            f"border-radius:6px;}}"
        )
        self._seqs_lay = QVBoxLayout(self._seqs_ctn)
        self._seqs_lay.setContentsMargins(8, 8, 8, 8)
        self._seqs_lay.setSpacing(4)
        lay.addWidget(self._seqs_ctn)

        lay.addSpacing(6)

        # Utilisé dans les plans
        lay.addWidget(_lbl("Utilisé dans les plans :", color=CP["text_secondary"]))
        self._shots_ctn = QWidget()
        self._shots_ctn.setStyleSheet(
            f"QWidget{{background:{CP['bg2']};border:1px solid {CP['border']};"
            f"border-radius:6px;}}"
        )
        self._shots_lay = QVBoxLayout(self._shots_ctn)
        self._shots_lay.setContentsMargins(8, 8, 8, 8)
        self._shots_lay.setSpacing(4)
        lay.addWidget(self._shots_ctn)
        self._refresh_shots_list()
        self._refresh_sequences_list()

        lay.addStretch()

        scroll.setWidget(inner)

        # ── Bouton importer — fixe en bas du panneau, hors scroll ─────────────
        btn_import = QPushButton("📁  Importer une image depuis le disque")
        btn_import.setFixedHeight(32)
        btn_import.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_import.setStyleSheet(
            f"QPushButton{{background:transparent;color:{CP['text_secondary']};"
            f"border:1px solid {CP['border']};border-radius:7px;"
            f"font-size:10px;font-weight:600;padding:0 8px;}}"
            f"QPushButton:hover{{background:{CP['bg3']};color:{CP['text_primary']};"
            f"border-color:{CP['border_bright']};}}"
        )
        btn_import.clicked.connect(self._on_import_image)

        outer = QVBoxLayout(w)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        outer.addWidget(scroll, 1)

        import_wrap = QWidget()
        import_wrap.setStyleSheet(
            f"background:{CP['bg0']};border-top:1px solid {CP['border']};"
        )
        import_wrap_lay = QHBoxLayout(import_wrap)
        import_wrap_lay.setContentsMargins(12, 8, 12, 10)
        import_wrap_lay.addWidget(btn_import)
        outer.addWidget(import_wrap)

        if self._image_path and os.path.isfile(self._image_path):
            self._load_preview(self._image_path)

        return w

    # ── Shots + Sequences lists (checkboxes) ─────────────────────────────────

    def _refresh_shots_list(self):
        while self._shots_lay.count():
            item = self._shots_lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        import core.storyboard as sb_api
        shots = sb_api.list_shots()
        if not shots:
            lbl = QLabel("Aucun plan dans le storyboard")
            lbl.setStyleSheet(
                f"color:{CP['text_dim']};font-size:10px;background:transparent;"
            )
            self._shots_lay.addWidget(lbl)
            return

        self._shot_checks: dict[str, QCheckBox] = {}
        for shot in shots:
            sid  = shot.get("id", "")
            num  = shot.get("number", "?")
            name = shot.get("scene_title", "") or f"Plan {num}"
            _lbl = f"Plan {num} — {name}"
            if len(_lbl) > 45:
                _lbl = _lbl[:44] + "…"
            cb   = QCheckBox(_lbl)
            cb.setChecked(sid in self._assigned_shots)
            cb.setStyleSheet(
                f"QCheckBox{{color:{CP['text_secondary']};font-size:10px;background:transparent;}}"
                f"QCheckBox::indicator{{width:14px;height:14px;border:1px solid {CP['border_bright']};"
                f"border-radius:3px;background:{CP['bg3']};}}"
                f"QCheckBox::indicator:checked{{background:{CP['accent']};border-color:{CP['accent']};}}"
            )
            self._shot_checks[sid] = cb
            self._shots_lay.addWidget(cb)
        self._shots_lay.addStretch()

    def _refresh_sequences_list(self):
        while self._seqs_lay.count():
            item = self._seqs_lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        import core.storyboard as sb_api
        shots = sb_api.list_shots()
        seen: dict[int, str] = {}
        for shot in shots:
            seq_num = shot.get("seq_num", 1)
            if seq_num not in seen:
                seen[seq_num] = shot.get("seq_name", "") or ""

        if not seen:
            lbl = QLabel("Aucune séquence dans le storyboard")
            lbl.setStyleSheet(
                f"color:{CP['text_dim']};font-size:10px;background:transparent;"
            )
            self._seqs_lay.addWidget(lbl)
            return

        self._seq_checks: dict[int, QCheckBox] = {}
        for seq_num in sorted(seen.keys()):
            seq_name = seen[seq_num]
            label = f"Séq. {seq_num}" + (f" — {seq_name}" if seq_name else "")
            cb = QCheckBox(label)
            cb.setChecked(seq_num in self._assigned_sequences)
            cb.setStyleSheet(
                f"QCheckBox{{color:{CP['text_secondary']};font-size:10px;background:transparent;}}"
                f"QCheckBox::indicator{{width:14px;height:14px;border:1px solid {CP['border_bright']};"
                f"border-radius:3px;background:{CP['bg3']};}}"
                f"QCheckBox::indicator:checked{{background:{CP['accent2']};border-color:{CP['accent2']};}}"
            )
            cb.stateChanged.connect(lambda state, sn=seq_num: self._on_seq_toggle(sn, state == 2))
            self._seq_checks[seq_num] = cb
            self._seqs_lay.addWidget(cb)
        self._seqs_lay.addStretch()

    def _on_seq_toggle(self, seq_num: int, checked: bool):
        import core.storyboard as sb_api
        shots = sb_api.list_shots()
        for shot in shots:
            if shot.get("seq_num") == seq_num:
                sid = shot.get("id", "")
                if hasattr(self, "_shot_checks") and sid in self._shot_checks:
                    self._shot_checks[sid].setChecked(checked)

    # ── Références ────────────────────────────────────────────────────────────

    def _refresh_refs(self):
        while self._refs_layout.count():
            item = self._refs_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for path in self._ref_paths:
            self._refs_layout.addWidget(self._make_ref_thumb(path))

        btn_add = QPushButton("+")
        btn_add.setFixedSize(56, 56)
        btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_add.setToolTip("Ajouter des images de référence")
        btn_add.setStyleSheet(f"""
            QPushButton{{background:transparent;color:{CP['text_dim']};
                border:1px dashed {CP['border_bright']};border-radius:8px;
                font-size:22px;font-weight:300;padding:0;}}
            QPushButton:hover{{color:{CP['accent']};border-color:{CP['accent']};
                background:rgba(78,205,196,0.08);}}
        """)
        btn_add.clicked.connect(self._on_add_refs)
        self._refs_layout.addWidget(btn_add)
        self._refs_layout.addStretch()

    def _make_ref_thumb(self, path):
        c = QWidget()
        c.setFixedSize(64, 56)
        lbl = QLabel(c)
        lbl.setGeometry(0, 0, 56, 56)
        pix = QPixmap(path)
        if not pix.isNull():
            pix = pix.scaled(56, 56, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                             Qt.TransformationMode.SmoothTransformation)
            pix = pix.copy((pix.width()-56)//2, (pix.height()-56)//2, 56, 56)
            lbl.setPixmap(pix)
        else:
            lbl.setStyleSheet(f"background:{CP['bg3']};border-radius:6px;")
        btn = QPushButton("×", c)
        btn.setGeometry(44, 0, 20, 20)
        btn.setStyleSheet(
            "QPushButton{background:#992222;color:#fff;border:none;"
            "border-radius:10px;font-size:12px;font-weight:700;padding:0;}"
            "QPushButton:hover{background:#cc3333;}"
        )
        btn.clicked.connect(lambda checked=False, p=path: self._remove_ref(p))
        return c

    def _remove_ref(self, path):
        if path in self._ref_paths:
            self._ref_paths.remove(path)
            self._refresh_refs()

    # ── Actions ───────────────────────────────────────────────────────────────

    def _on_optimize(self):
        text = self._prompt.toPlainText().strip()
        if not text:
            self._status.setText("Décris le décor avant d'optimiser.")
            return
        self._btn_cloud.setEnabled(False)
        ref_usage = self._ref_usage_combo.currentData() if hasattr(self, "_ref_usage_combo") else "inspiration"
        valid_refs = [p for p in self._ref_paths if p and os.path.isfile(p)]
        if ref_usage == "style" and valid_refs:
            self._status.setText("Analyse du style de référence en cours…")
            self._worker_opt = OptimizeStyleReferenceWorker(text, valid_refs)
        else:
            self._status.setText("Optimisation en cours…")
            self._worker_opt = OptimizeDecorPromptWorker(text)
        self._worker_opt.finished.connect(lambda p: (self._prompt.setPlainText(p),
                                                      self._btn_cloud.setEnabled(True),
                                                      self._status.setText(translate("Prompt optimisé ✓"))))
        self._worker_opt.failed.connect(lambda e: (self._btn_cloud.setEnabled(True),
                                                    self._status.setText(f"Erreur : {e[:80]}")))
        self._worker_opt.start()

    def _on_ref_usage_changed(self):
        usage = self._ref_usage_combo.currentData() if hasattr(self, "_ref_usage_combo") else "inspiration"
        is_style = usage == "style"
        if hasattr(self, "_style_combo"):
            combo = self._style_combo
            if is_style:
                if not hasattr(self, "_saved_style_idx"):
                    self._saved_style_idx = combo.currentIndex()
                if combo.itemData(0) != "__style_ref__":
                    combo.insertItem(0, "🎨  Style extrait de la référence", "__style_ref__")
                combo.setCurrentIndex(0)
                combo.setEnabled(False)
                combo.setToolTip("Désactivé — le style est extrait de l'image de référence")
            else:
                combo.setEnabled(True)
                combo.setToolTip("")
                if combo.itemData(0) == "__style_ref__":
                    combo.removeItem(0)
                if hasattr(self, "_saved_style_idx"):
                    saved_i = self._saved_style_idx
                    if 0 <= saved_i < combo.count():
                        combo.setCurrentIndex(saved_i)
                    del self._saved_style_idx
        if hasattr(self, "_gen_mode"):
            if is_style:
                if not hasattr(self, "_saved_gen_mode_idx"):
                    self._saved_gen_mode_idx = self._gen_mode.currentIndex()
                for i in range(self._gen_mode.count()):
                    if self._gen_mode.itemData(i) == "single":
                        self._gen_mode.setCurrentIndex(i)
                        break
            else:
                if hasattr(self, "_saved_gen_mode_idx"):
                    saved = self._saved_gen_mode_idx
                    if 0 <= saved < self._gen_mode.count():
                        self._gen_mode.setCurrentIndex(saved)
                    del self._saved_gen_mode_idx

        if hasattr(self, "_refs_hint_lbl"):
            hints = {
                "inspiration": "Claude enrichit le prompt",
                "style":       "1re image → style visuel extrait par IA",
                "fidelity":    "1re image → envoyée au moteur (NB2 Edit)",
            }
            self._refs_hint_lbl.setText(hints.get(usage, ""))

    def _on_add_refs(self):
        from ui.dialog_image_library import ImageLibraryDialog
        paths = ImageLibraryDialog.pick(self)
        if not paths:
            return
        for p in paths:
            if p not in self._ref_paths:
                self._ref_paths.append(p)
        self._refresh_refs()
        usage = self._ref_usage_combo.currentData() if hasattr(self, "_ref_usage_combo") else "inspiration"
        if usage != "inspiration":
            _hints = {"style": "Style pictural — analysé à la génération ✓",
                      "fidelity": "Fidélité exacte — la photo sera envoyée au moteur ✓"}
            self._status.setText(_hints.get(usage, f"{len(self._ref_paths)} référence(s) ajoutée(s)."))
            return
        from core.config import load_config
        if load_config().get("anthropic_key", "").strip():
            self._btn_cloud.setEnabled(False)
            self._status.setText(f"Analyse de {len(self._ref_paths)} référence(s) via Claude…")
            self._worker_refs = OptimizeDecorWithReferencesWorker(
                self._prompt.toPlainText().strip(), self._ref_paths
            )
            self._worker_refs.finished.connect(lambda p: (self._prompt.setPlainText(p),
                                                           self._btn_cloud.setEnabled(True),
                                                           self._status.setText("Prompt enrichi ✓")))
            self._worker_refs.failed.connect(lambda e: (self._btn_cloud.setEnabled(True),
                                                         self._status.setText(f"Erreur : {e[:80]}")))
            self._worker_refs.start()
        else:
            self._status.setText(
                f"{len(self._ref_paths)} référence(s) ajoutée(s). "
                "Configurez la clé Anthropic pour optimiser via Claude."
            )

    def _update_suffix_edit(self):
        if not hasattr(self, "_suffix_edit"):
            return
        from core.camera_prefs import get_camera_prefs
        from ui.style_combo import suffix_for
        prefs = get_camera_prefs()
        cam = prefs.get("camera_body", "").strip()
        optic = prefs.get("optics_series", "").strip()
        has_cam = bool(cam or optic)
        # Résolution partagée : gère la clé « note de réalisation » comme les
        # clés de style normales (et le repli sur le style du projet).
        sfx = suffix_for(getattr(self, "_style_combo", None), no_cam=has_cam)
        cam_parts = []
        if cam:
            cam_parts.append(f"shot on {cam}")
        if optic:
            cam_parts.append(f"{optic} lenses")
        if cam_parts:
            cam_str = ', '.join(cam_parts)
            sfx = f"{sfx}\n{cam_str}" if sfx else cam_str
        self._suffix_edit.setPlainText(sfx)

    # ── Import direct d'une photo (SANS détourage : un décor se garde avec
    #    son fond — retour Matthieu 2026-07-16) ───────────────────────────────

    def _import_photo(self):
        # QFileDialog.getOpenFileName est remplacé globalement par l'explorateur
        # PANDORA (ui/file_dialogs, vignettes + non-natif anti-crash COM).
        path, _ = QFileDialog.getOpenFileName(
            self, translate("Importer une photo de décor"), "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)")
        if not path or not os.path.isfile(path):
            return
        self._add_gallery_image(path, "Photo importée ✓")

    def _add_gallery_image(self, path: str, status_msg: str):
        """Ajoute une image à la galerie du dialogue et l'active (aperçu + nav)."""
        self._image_path = path
        if path not in self._generated_images:
            self._generated_images.append(path)
        self._preview_idx = self._generated_images.index(path)
        self._load_preview(path)
        self._refresh_preview_nav()
        self._status.setText(translate(status_msg))
        from ui.visual_identity import analyze_active_image
        source = "imported" if "import" in status_msg.lower() else "generated"
        analyze_active_image(self, path, source=source)

    def _on_generation_mode_changed(self, *_):
        """N'affiche le moteur de raccord que lorsqu'il participe au workflow."""
        seven = (self._gen_mode.currentData() == "seven_views")
        if hasattr(self, "_reference_model_row"):
            self._reference_model_row.setVisible(seven)
        if hasattr(self, "_reference_model_hint"):
            self._reference_model_hint.setVisible(seven)

    def _on_generate(self):
        prompt = self._prompt.toPlainText().strip()
        if not prompt:
            self._status.setText("Remplis le prompt d'abord.")
            return
        self._btn_gen.setEnabled(False)
        self._progress.setVisible(True)
        name = self._name.text().strip() or "decor"
        mode = self._gen_mode.currentData() if hasattr(self, "_gen_mode") else "single"

        _mk    = self._model_combo.currentData() if hasattr(self, "_model_combo") else None
        _rk    = (self._reference_model_combo.currentData()
                  if hasattr(self, "_reference_model_combo") else "nb2")
        _num   = self._spinbox_count.value() if hasattr(self, "_spinbox_count") else 1
        _usage = self._ref_usage_combo.currentData() if hasattr(self, "_ref_usage_combo") else "inspiration"
        _valid_refs = [p for p in self._ref_paths if p and os.path.isfile(p)]
        _style_ref  = _valid_refs[0] if _valid_refs else ""
        from core.style_ref_engines import is_style_ref
        _style_from_refs = _usage == "style" or is_style_ref(_mk)

        if mode == "seven_views":
            from core.image_engines import short_label
            reply = QMessageBox.question(
                self, "Générer les 7 vues de la pièce",
                f"Cette option va générer le plan d'ensemble, le plan vu de dessus, "
                f"puis les 6 faces de « {name} » :\n\n"
                f"avant · arrière · gauche · droite · haut · bas · plan d'ensemble\n\n"
                f"Les 7 vues deviennent 7 décors de la même pièce, regroupés dans un "
                f"bandeau dépliable de la page Décors ; le plan vu de dessus sert à la "
                f"Mise en scène / au Plan de feu.\n"
                f"\nImage de départ : {short_label(_mk or 'nb2')}"
                f"\nPlan + raccords : {short_label(_rk or 'nb2')}\n"
                f"Chaque vue consomme des crédits.\n\nContinuer ?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes,
            )
            if reply != QMessageBox.StandardButton.Yes:
                self._btn_gen.setEnabled(True)
                self._progress.setVisible(False)
                return
            import core.style as style_api
            if _style_from_refs:
                suffix = ""
            else:
                suffix = self._suffix_edit.toPlainText().strip() if hasattr(self, "_suffix_edit") else style_api.get_image_suffix()
            self._status.setText("Génération des 7 vues → 7 décors…")
            from api.nano_banana import GenerateRoomViewsWorker
            self._seven_base_name = name
            self._seven_base_prompt = prompt
            self._item["image_model_key"] = _mk or "nb2"
            self._item["room_reference_model"] = _rk or "nb2"
            self._worker_gen = GenerateRoomViewsWorker(
                prompt, name, model_key=_mk, style_suffix=suffix,
                reference_model_key=_rk,
                style_ref_paths=_valid_refs,
                category=self._cat.currentText(),
                aspect_ratio=self._ratio_combo.ratio(),
                resolution=self._res_combo.resolution_key())
            self._worker_gen.progress.connect(
                lambda pct, msg: (self._progress.setValue(pct),
                                  self._status.setText(translate(msg))))
            self._worker_gen.views_finished.connect(self._on_room_decors_done)
            self._worker_gen.failed.connect(self._on_gen_fail)
            self._worker_gen.start()
            return
        elif mode == "sheet":
            self._status.setText("Génération du sheet 4 vues…")
            self._worker_gen = GenerateDecorSheetWorker(prompt, name, model_key=_mk,
                                                        num_images=_num,
                                                        style_ref_paths=_valid_refs,
                                                        aspect_ratio=self._ratio_combo.ratio(),
                                                        resolution=self._res_combo.resolution_key())
        else:
            import core.style as style_api
            if _style_from_refs:
                # Le style vient de l'image de référence — pas de suffix style combo
                suffix = ""
            else:
                suffix = self._suffix_edit.toPlainText().strip() if hasattr(self, "_suffix_edit") else style_api.get_image_suffix()
            full_prompt = f"{prompt}, {suffix}" if suffix else prompt
            _cs = self._creative.get_prompt_suffix()
            if _cs:
                full_prompt = f"{full_prompt}, {_cs}"
            full_prompt = f"{full_prompt}, no people, no characters, no persons, empty location"
            self._worker_gen = GenerateItemWorker(
                full_prompt, name, subdir="decors",
                model_key=_mk, num_images=_num,
                ref_usage=_usage, style_ref_path=_style_ref,
                style_ref_paths=_valid_refs,
                subject_hint="film location / decor",
                aspect_ratio=self._ratio_combo.ratio(),
                resolution=self._res_combo.resolution_key(),
            )

        self._worker_gen.progress.connect(lambda pct, msg: (self._progress.setValue(pct),
                                                              self._status.setText(translate(msg))))
        self._worker_gen.finished.connect(self._on_gen_done)
        if hasattr(self._worker_gen, "multi_finished"):
            self._worker_gen.multi_finished.connect(self._on_multi_gen_done)
        self._worker_gen.failed.connect(self._on_gen_fail)
        self._worker_gen.start()

    def _on_gen_done(self, path):
        self._btn_gen.setEnabled(True)
        self._progress.setVisible(False)

        if not path:
            self._status.setText("Mode mock : aucune image générée (clé fal.ai absente)")
            return

        if path not in self._generated_images:
            self._generated_images.append(path)
        self._preview_idx = self._generated_images.index(path)
        self._image_path  = path
        self._load_preview(path)
        self._refresh_preview_nav()
        self._status.setText(translate("Image ajoutée ✓"))
        from ui.visual_identity import analyze_active_image
        analyze_active_image(self, path, source="generated")
        self._maybe_gen_floor_plan()   # plan vu de dessus EN MÊME TEMPS que le décor

    def _on_multi_gen_done(self, paths: list):
        self._btn_gen.setEnabled(True)
        self._progress.setVisible(False)
        valid = [p for p in paths if p and os.path.isfile(p)]
        if not valid:
            self._status.setText("Mode mock : aucune image générée (clé fal.ai absente)")
            return
        for p in valid:
            if p not in self._generated_images:
                self._generated_images.append(p)
        self._preview_idx = self._generated_images.index(valid[0])
        self._image_path  = valid[0]
        from ui.visual_identity import analyze_active_image
        analyze_active_image(self, self._image_path, source="generated")
        self._load_preview(valid[0])
        self._refresh_preview_nav()
        n = len(valid)
        self._status.setText(
            f"{n} image{'s' if n > 1 else ''} importée{'s' if n > 1 else ''} — "
            f"supprime les non désirées dans la galerie →"
        )
        self._maybe_gen_floor_plan()   # plan vu de dessus EN MÊME TEMPS que le décor

    def _maybe_gen_floor_plan(self):
        """Génère le PLAN vu de dessus EN MÊME TEMPS que le décor. Régénère si AUCUN
        plan OU si le prompt du décor a CHANGÉ depuis le dernier plan (changer le
        décor → nouveau plan d'architecte). Worker en QThread, non bloquant ; "" en
        mock. Stocké sur self._item['floor_plan'] (persisté par _on_save)."""
        prompt = self._prompt.toPlainText().strip()
        if not prompt:
            return
        existing = self._item.get("floor_plan", "")
        if (existing and os.path.isfile(existing)
                and prompt == self._item.get("floor_plan_prompt", "")):
            return   # plan déjà à jour pour ce décor (ex. simple variation)
        self._start_floor_plan_worker(prompt, manual=False)

    def _on_create_floor_plan(self):
        """Bouton « Créer le plan du décor » : (re)génère le plan d'architecte vu
        de dessus À LA DEMANDE, même si un plan à jour existe déjà."""
        prompt = self._prompt.toPlainText().strip()
        if not prompt:
            self._status.setText(translate("Décris d'abord le décor pour générer son plan."))
            return
        self._start_floor_plan_worker(prompt, manual=True)

    def _start_floor_plan_worker(self, prompt: str, manual: bool):
        """Lance GenerateFloorPlanWorker (auto OU bouton). `manual` pilote le
        retour visuel : bouton verrouillé + statut ; le chemin auto reste muet."""
        w = self._floor_plan_worker
        if w is not None and w.isRunning():
            return
        if w is not None:
            from core.worker import abandon_thread
            abandon_thread(w)
        self._fp_manual = manual
        self._fp_pending_prompt = prompt
        if manual:
            self._btn_floor_plan.setEnabled(False)
            self._btn_floor_plan.setText("▦  " + translate("Plan en cours…"))
            self._status.setText(translate("Génération du plan vu de dessus…"))
        name = self._name.text().strip() or "decor"
        self._floor_plan_worker = GenerateFloorPlanWorker(
            prompt, name,
            resolution=self._res_combo.resolution_key())
        self._floor_plan_worker.finished.connect(self._on_floor_plan_done)
        self._floor_plan_worker.failed.connect(self._on_floor_plan_failed)
        self._floor_plan_worker.start()

    def _reset_floor_plan_btn(self):
        if hasattr(self, "_btn_floor_plan"):
            self._btn_floor_plan.setEnabled(True)
            self._btn_floor_plan.setText("▦  " + translate("Créer le plan du décor"))

    def _on_floor_plan_failed(self, err: str):
        """Échec du plan : muet pour la génération AUTO (non bloquant), affiché
        dans le statut quand le bouton « Créer le plan du décor » l'a demandé."""
        self._reset_floor_plan_btn()
        if getattr(self, "_fp_manual", False):
            self._status.setText(err)

    def _on_floor_plan_done(self, path: str):
        self._reset_floor_plan_btn()
        manual = getattr(self, "_fp_manual", False)
        if not (path and os.path.isfile(path)):
            if manual:
                self._status.setText(translate("Mode mock : aucun plan généré (clé fal.ai absente)"))
            return   # mock / échec → pas de plan (la page Décors peut le générer plus tard)
        if manual:
            self._status.setText(translate("Plan du décor généré ✓ — visible dans « Plan des décors » (page Décors)"))
        self._item["floor_plan"] = path
        self._item["floor_plan_prompt"] = getattr(self, "_fp_pending_prompt", "")
        self._item["floor_plan_thumbnail"] = ""   # l'aperçu léger visait l'ancien plan
        # Si le décor est déjà sauvegardé (édition), persiste tout de suite (plan + prompt).
        _id = self._item.get("id")
        if _id:
            try:
                import core.decors as _d
                _dec = _d.get_decor(_id)
                if _dec is not None:
                    _dec["floor_plan"] = path
                    _dec["floor_plan_prompt"] = self._item["floor_plan_prompt"]
                    _dec["floor_plan_thumbnail"] = ""
                    _d.save_decor(_dec)
                else:
                    _d.set_floor_plan(_id, path)
                # Un seul plan par PIÈCE : les vues sœurs (room_group) partagent
                # le plan, comme dans la page Décors (_apply_floor_plan_by_id).
                group = (self._item.get("room_group")
                         or (_dec or {}).get("room_group") or "")
                if group:
                    for sib in _d.list_decors():
                        if (sib.get("room_group") == group and sib.get("id")
                                and sib["id"] != _id):
                            _d.set_floor_plan(sib["id"], path)
            except Exception:
                pass

    def _on_room_decors_done(self, views: list):
        """Les 7 vues → 7 DÉCORS distincts de la même pièce (regroupés dans un
        bandeau dépliable, page Décors). CE décor devient la « vue d'ensemble » et
        porte le plan d'architecture, partagé par les 7 vues (Mise en scène / Plan
        de feu) ; chaque face est enregistrée comme un décor frère (room_group)."""
        self._btn_gen.setEnabled(True)
        self._progress.setVisible(False)
        all_views = [v for v in (views or []) if v.get("path") and os.path.isfile(v["path"])]
        fp_entry = next((v for v in all_views if v.get("is_floor_plan")), None)
        view_entries = [v for v in all_views if not v.get("is_floor_plan")]
        if not view_entries:
            self._status.setText("Mode mock : aucune image générée (clé fal.ai absente)")
            return
        overview = next((v for v in view_entries if v.get("code") == "ensemble"),
                        view_entries[0])
        base    = self._name.text().strip() or self._item.get("name", "Décor")
        cat     = self._cat.currentText() or self._item.get("category", "Autre")
        self._item["category"] = cat
        fp_path = fp_entry["path"] if fp_entry else ""
        fp_thumb = fp_entry.get("thumbnail_path", "") if fp_entry else ""
        # CE décor = la vue d'ensemble (id conservé → reste assigné aux plans).
        self._image_path = overview["path"]
        self._generated_images = [overview["path"]]
        self._preview_idx = 0
        self._item["room_group"] = base
        self._item["room_view"]  = "Ensemble"
        self._item["room_base_prompt"] = self._seven_base_prompt
        self._item["image_path"] = overview["path"]
        self._item["thumbnail_path"] = overview.get("thumbnail_path", "")
        self._item["generated_images"] = [overview["path"]]
        self._item["image_model_key"] = (
            self._model_combo.currentData() if hasattr(self, "_model_combo") else "nb2")
        self._item["room_reference_model"] = (
            self._reference_model_combo.currentData()
            if hasattr(self, "_reference_model_combo") else "nb2")
        if fp_path:
            self._item["floor_plan"] = fp_path
            self._item["floor_plan_thumbnail"] = fp_thumb
        decors_api.save_decor(self._item)   # persiste l'ensemble tout de suite
        # Chaque face → un nouveau décor frère de la même pièce.
        for v in view_entries:
            if v is overview:
                continue
            label = v.get("label", "")
            decors_api.save_decor({
                "name":             f"{base} · {label}" if label else base,
                "room_group":       base,
                "room_view":        label,
                "prompt":           v.get("prompt", "") or self._item.get("prompt", ""),
                "room_base_prompt": self._seven_base_prompt,
                "category":         cat,
                "image_path":       v["path"],
                "thumbnail_path":   v.get("thumbnail_path", ""),
                "generated_images": [v["path"]],
                "floor_plan":       fp_path,
                "floor_plan_thumbnail": fp_thumb,
                "image_model_key":  self._item.get("image_model_key", "nb2"),
                "room_reference_model": self._item.get("room_reference_model", "nb2"),
            })
        self._decors_created = True
        self._load_preview(self._image_path)
        self._refresh_preview_nav()
        # Compte RÉEL des vues : on n'annonce « 7 vues » que si elles sont vraiment
        # là (sinon l'utilisateur croyait avoir tout alors que les faces ont échoué).
        n_views = len(view_entries)
        if n_views >= 7:
            self._status.setText(
                "✓ 7 vues → 7 décors de la pièce créés (regroupés dans la page Décors).")
        else:
            w = getattr(self, "_worker_gen", None)
            err = (getattr(w, "_last_error", "") or "").strip()
            n_faces = max(0, n_views - 1)   # hors plan d'ensemble
            msg = (f"⚠ Seulement {n_views}/7 vues : plan d'ensemble + {n_faces}/6 face(s). "
                   "Les faces manquantes ont échoué côté Nano Banana.")
            if err:
                msg += f"  Cause : {err[:140]}"
            else:
                msg += "  Vérifie tes crédits / limites de débit fal.ai, puis relance."
            self._status.setText(msg)

    def _on_gen_fail(self, err):
        self._btn_gen.setEnabled(True)
        self._progress.setVisible(False)
        self._status.setText(f"Erreur : {err[:100]}")

    # ── BiRefNet — suppression de fond ────────────────────────────────────────

    def _on_remove_bg(self):
        path = self._image_path
        if not path or not os.path.isfile(path):
            QMessageBox.warning(self, "Pas d'image", "Génère ou importe une image d'abord.")
            return
        self._trigger_remove_bg_on(path)

    def _trigger_remove_bg_on(self, path: str):
        if not path or not os.path.isfile(path):
            QMessageBox.warning(self, "Pas d'image", "Image introuvable.")
            return
        if hasattr(self, "_biref_worker") and self._biref_worker and self._biref_worker.isRunning():
            return
        from api.tts import RemoveBackgroundWorker
        out_dir = os.path.dirname(path)
        self._biref_worker = RemoveBackgroundWorker(path, out_dir)
        self._biref_worker.progress.connect(lambda pct, msg: self._status.setText(translate(msg)))
        self._biref_worker.finished.connect(self._on_bg_removed)
        self._biref_worker.failed.connect(lambda e: QMessageBox.critical(self, "Erreur BiRefNet", e))
        self._biref_worker.start()
        self._status.setText("Suppression du fond en cours…")

    def _on_bg_removed(self, path: str):
        if not path or not os.path.isfile(path):
            self._status.setText("Fond supprimé (mode mock)")
            return
        if path not in self._generated_images:
            self._generated_images.append(path)
        self._preview_idx = self._generated_images.index(path)
        self._image_path  = path
        self._load_preview(path)
        self._refresh_preview_nav()
        self._status.setText(f"Fond supprimé ✓  →  {os.path.basename(path)}")

    def _on_delete_current_image(self):
        if not self._generated_images:
            return
        self._generated_images.pop(self._preview_idx)
        n = len(self._generated_images)
        if n == 0:
            self._preview_idx = 0
            self._image_path = ""
            self._preview.clear()
            self._preview.setText("Aucune image\ngénérée")
        else:
            self._preview_idx = min(self._preview_idx, n - 1)
            self._image_path = self._generated_images[self._preview_idx]
            self._load_preview(self._image_path)
        self._refresh_preview_nav()

    def _navigate_preview(self, delta: int):
        n = len(self._generated_images)
        if n <= 1:
            return
        self._preview_idx = (self._preview_idx + delta) % n
        path = self._generated_images[self._preview_idx]
        self._image_path = path
        self._load_preview(path)
        self._refresh_preview_nav()

    def _activate_current(self):
        if not self._generated_images:
            return
        path = self._generated_images[min(self._preview_idx, len(self._generated_images) - 1)]
        self._image_path = path
        self._load_preview(path)
        self._refresh_preview_nav()
        self._status.setText("Image active ✓")
        from ui.visual_identity import analyze_active_image
        analyze_active_image(self, path, source="selected")

    def _view_label_for(self, path: str) -> str:
        """Libellé de la vue (ex. « Vue d'ensemble ») pour une image de la galerie,
        d'après room_views — pour se repérer dans les 7 vues d'une pièce."""
        for v in (self._item.get("room_views") or []):
            if v.get("path") == path:
                return v.get("label", "")
        return ""

    def _refresh_preview_nav(self):
        n = len(self._generated_images)
        has_multi = n > 1
        self._btn_prev.setVisible(has_multi)
        self._btn_next.setVisible(has_multi)
        if n == 0:
            self._preview_counter.setText("")
        else:
            cur_path = self._generated_images[min(self._preview_idx, n - 1)]
            label = self._view_label_for(cur_path)
            txt = f"{self._preview_idx + 1} / {n}"
            if label:                       # libellé de vue EN TÊTE (ex. « Vue d'ensemble · 1 / 7 »)
                txt = f"{label} · {txt}"
            self._preview_counter.setText(txt)
        self._preview_counter.setVisible(n > 0)
        has_any = n > 0
        if hasattr(self, "_btn_panel_variation"):
            self._btn_panel_variation.setVisible(has_any)
        if hasattr(self, "_btn_del_img"):
            self._btn_del_img.setVisible(has_any)
        if hasattr(self, "_btn_activate"):
            self._btn_activate.setVisible(has_any)
            if has_any:
                cur = self._generated_images[min(self._preview_idx, n - 1)]
                if cur == self._image_path:
                    self._btn_activate.setText("✓  Active")
                    self._btn_activate.setStyleSheet(
                        f"QPushButton{{background:rgba(61,220,151,0.15);color:{CP['green']};"
                        f"border:1px solid rgba(61,220,151,0.40);border-radius:7px;"
                        f"font-size:11px;font-weight:700;padding:0 6px;}}"
                        f"QPushButton:hover{{background:rgba(61,220,151,0.25);}}"
                    )
                else:
                    self._btn_activate.setText("✓  Activer")
                    self._btn_activate.setStyleSheet(
                        f"QPushButton{{background:{CP['accent2']};color:#fff;"
                        f"border:none;border-radius:7px;"
                        f"font-size:11px;font-weight:700;padding:0 6px;}}"
                        f"QPushButton:hover{{background:#9d8fff;}}"
                        f"QPushButton:pressed{{background:{CP['accent2_dim']};}}"
                    )

    def _show_fullsize(self):
        if not self._generated_images:
            return
        try:
            self._show_fullsize_impl()
        except Exception as _e:
            import traceback
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Erreur aperçu",
                                 f"Impossible d'ouvrir la prévisualisation :\n{_e}\n\n{traceback.format_exc()}")

    def _show_fullsize_impl(self):
        from ui.dialog_character import _FullscreenDialog
        entries = [{"portrait": p, "sheet": ""} for p in self._generated_images]
        active_idx = self._preview_idx

        _dlg_ref: list = []

        def _on_create_sheet():
            _dlg_ref[0].accept()
            self._gen_mode.setCurrentIndex(1)   # sélectionne "Sheet 4 vues"
            self._on_generate()

        def _remove_bg_from_fullscreen():
            d = _dlg_ref[0] if _dlg_ref else None
            if d and 0 <= d._idx < len(d._data):
                _path = d._data[d._idx][2]
                d.accept()
                self._trigger_remove_bg_on(_path)

        dlg = _FullscreenDialog(
            self, entries, start_idx=self._preview_idx, active_idx=active_idx,
            extra_buttons=[
                ("🗺  Sheet 4 vues",      _on_create_sheet),
                ("✂  Supprimer le fond", _remove_bg_from_fullscreen),
            ],
        )
        _dlg_ref.append(dlg)
        dlg.setWindowTitle("Aperçu du décor")
        dlg.exec()
        # Apply deletions
        deleted = dlg.deleted_indices()
        if deleted:
            self._generated_images = [p for i, p in enumerate(self._generated_images)
                                       if i not in deleted]
            if not self._generated_images:
                self._image_path = ""
                self._preview.setPixmap(QPixmap())
                self._preview.setText("Aucune image\ngénérée")
                self._preview_idx = 0
                self._refresh_preview_nav()
                return
            self._preview_idx = min(self._preview_idx, len(self._generated_images) - 1)
        # Apply selection ("Utiliser")
        entry, orig_idx = dlg.chosen_entry()
        if entry is not None:
            chosen_path = entry.get("portrait", "")
            if chosen_path and chosen_path in self._generated_images:
                self._preview_idx = self._generated_images.index(chosen_path)
                self._image_path  = chosen_path
        path = self._generated_images[self._preview_idx] if self._generated_images else ""
        if path:
            self._load_preview(path)
            if self._image_path not in self._generated_images:
                self._image_path = path
        self._refresh_preview_nav()

    def _load_preview(self, path):
        pix = QPixmap(path)
        if not pix.isNull():
            pix = pix.scaled(260, 170, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                             Qt.TransformationMode.SmoothTransformation)
            pix = pix.copy((pix.width()-260)//2, (pix.height()-170)//2, 260, 170)
            self._preview.setPixmap(pix)
            self._preview.setText("")

    def _on_import_image(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Importer une image", "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp *.gif)"
        )
        added = False
        for path in paths:
            if os.path.isfile(path) and path not in self._generated_images:
                self._generated_images.append(path)
                added = True
        if added:
            last = paths[-1]
            if last in self._generated_images:
                self._preview_idx = self._generated_images.index(last)
            else:
                self._preview_idx = len(self._generated_images) - 1
            self._image_path = self._generated_images[self._preview_idx]
            self._load_preview(self._image_path)
            self._refresh_preview_nav()

    def _on_save(self):
        name = self._name.text().strip()
        if not name:
            QMessageBox.warning(self, "Nom manquant", "Entre le nom du décor.")
            return

        if hasattr(self, "_shot_checks"):
            self._assigned_shots = [sid for sid, cb in self._shot_checks.items() if cb.isChecked()]
        if hasattr(self, "_seq_checks"):
            self._assigned_sequences = [sn for sn, cb in self._seq_checks.items() if cb.isChecked()]
        assigned_seq = self._assigned_sequences

        data = dict(self._item)
        data.update({
            "name":               name,
            "category":           to_source(self._cat.currentText()),
            "prompt":             self._prompt.toPlainText().strip(),
            "image_path":         self._image_path,
            "ref_paths":          self._ref_paths,
            "generated_images":   self._generated_images,
            "assigned_sequences": assigned_seq,
            "assigned_shots":     self._assigned_shots,
            "decor_style_key":    self._style_combo.currentData() if hasattr(self, "_style_combo") else "",
            "ref_usage_key":      self._ref_usage_combo.currentData() if hasattr(self, "_ref_usage_combo") else "inspiration",
            "image_model_key":    self._model_combo.currentData() if hasattr(self, "_model_combo") else "nb2",
            "room_reference_model": self._reference_model_combo.currentData() if hasattr(self, "_reference_model_combo") else "nb2",
        })
        from core.visual_identity import prepare_identity_for_save
        data["visual_identity"] = prepare_identity_for_save(
            getattr(self, "_visual_identity", {}), self._image_path
        )
        self._saved_data = decors_api.save_decor(data)
        from ui.visual_identity import offer_analysis_after_save
        offer_analysis_after_save(self, "decor", self._saved_data or data,
                                  decors_api.save_decor)

        # Propagate decor image + name to assigned storyboard shots
        if self._assigned_shots and self._image_path:
            import core.storyboard as sb_api
            decor_id   = self._saved_data.get("id", "")
            decor_name = name
            for shot_id in self._assigned_shots:
                shot = sb_api.get_shot(shot_id)
                if shot:
                    shot["image_path"]  = self._image_path
                    shot["decor_id"]    = decor_id
                    shot["decor_name"]  = decor_name
                    sb_api.save_shot(shot)

        self.accept()

    def get_item(self):
        return self._saved_data
