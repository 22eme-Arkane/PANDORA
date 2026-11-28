"""
Fenêtre principale de Studio Images.

Gauche  : génération d'image (format, modèle, prompt, références, aperçu).
Droite  : dialogue avec Claude + bouton de synthèse du prompt.
"""

import json
import os
import time

from PyQt6.QtCore import Qt, QPoint, QSize, QTimer, QUrl, pyqtSignal
from PyQt6.QtGui import QDesktopServices, QImageReader, QKeySequence, QPixmap
from PyQt6.QtWidgets import (
    QAbstractSpinBox, QApplication, QCheckBox, QComboBox, QDialog, QFileDialog, QFormLayout, QHBoxLayout,
    QInputDialog, QLabel, QLineEdit, QMainWindow, QMenu, QMessageBox, QProgressBar,
    QPushButton, QScrollArea, QSpinBox, QSplitter, QTextEdit, QVBoxLayout, QWidget,
)


def _tr(text: str) -> str:
    """Texte dans la langue de PANDORA quand le Studio y est embarqué ;
    inchangé en Studio autonome (pas de core)."""
    try:
        from core.i18n import translate
        return translate(text)
    except Exception:
        return text


class _Bubble(QLabel):
    """Bulle de la discussion avec Claude, COPIABLE.

    Constat Matthieu 26/09/2026 : cliquer un message puis « Copier » ne copiait
    rien — il fallait clic droit → Tout sélectionner → Ctrl+C. Cause : avec le
    seul drapeau TextSelectableByMouse, QLabel refuse le focus clavier, donc
    Ctrl+C ne lui parvenait jamais, et le menu de Qt ne copie qu'une sélection.
    Ici : sélection souris ET clavier (le clic donne le focus), Ctrl+C sans
    sélection = le message entier, et un menu « Copier le message »."""

    def __init__(self, text: str):
        super().__init__(text)
        self.setWordWrap(True)
        self.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse
                                     | Qt.TextInteractionFlag.TextSelectableByKeyboard)
        self.setToolTip(_tr("Ctrl+C ou clic droit : copier le message"))

    def copy_all(self):
        QApplication.clipboard().setText(self.text())

    def keyPressEvent(self, e):
        if e.matches(QKeySequence.StandardKey.Copy) and not self.hasSelectedText():
            self.copy_all()
            e.accept()
            return
        super().keyPressEvent(e)

    def contextMenuEvent(self, e):
        menu = QMenu(self)
        a_msg = menu.addAction(_tr("Copier le message"))
        a_sel = menu.addAction(_tr("Copier la sélection"))
        a_sel.setEnabled(self.hasSelectedText())
        menu.addSeparator()
        a_all = menu.addAction(_tr("Tout sélectionner"))
        chosen = menu.exec(e.globalPos())
        if chosen is a_msg:
            self.copy_all()
        elif chosen is a_sel:
            QApplication.clipboard().setText(self.selectedText())
        elif chosen is a_all:
            self.setSelection(0, len(self.text()))


# ── Combo dont la liste s'ouvre TOUJOURS vers le bas ─────────────────────────
class DownComboBox(QComboBox):
    """QComboBox dont le menu déroulant s'ouvre toujours SOUS le champ.

    Par défaut Qt positionne le popup pour que l'élément sélectionné chevauche le
    champ : sélectionner un élément en bas de liste fait « remonter » le popup
    (il s'ouvre vers le haut, parfois tronqué). On force ici le haut du popup à
    s'aligner sur le bas du champ — il déroule donc toujours vers le bas."""

    def showPopup(self):
        super().showPopup()
        view = self.view()
        popup = view.window() if view is not None else None
        if popup is None:
            return
        below = self.mapToGlobal(self.rect().bottomLeft())
        popup.move(QPoint(below.x(), below.y()))

import config as cfg_mod
import engines
import projects
import prompts as prompt_lib
from chat import ChatWorker, SynthPromptWorker, text_of
from imagegen import ImageWorker
from styles import CP, BUBBLE_AI, BUBBLE_USER


# ── Zone de dépôt d'images (drag & drop, demande Matthieu 2026-07-23) ────────
_DROP_IMG_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".bmp")


class _ImageDropZone(QWidget):
    """Conteneur qui accepte le glisser-déposer de fichiers image et transmet la
    liste des chemins valides à ``on_files``."""

    def __init__(self, on_files, parent=None):
        super().__init__(parent)
        self._on_files = on_files
        self.setAcceptDrops(True)

    @staticmethod
    def _image_files(mime) -> list:
        return [u.toLocalFile() for u in mime.urls()
                if u.isLocalFile()
                and u.toLocalFile().lower().endswith(_DROP_IMG_EXTS)
                and os.path.isfile(u.toLocalFile())]

    def dragEnterEvent(self, e):
        if self._image_files(e.mimeData()):
            e.acceptProposedAction()

    def dragMoveEvent(self, e):
        e.acceptProposedAction()

    def dropEvent(self, e):
        files = self._image_files(e.mimeData())
        if files:
            try:
                self._on_files(files)
            except Exception:
                pass
            e.acceptProposedAction()


# ── Champ de saisie chat : Ctrl+Entrée pour envoyer ──────────────────────────
class ChatInput(QTextEdit):
    submit = pyqtSignal()

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            # Maj+Entrée → nouvelle ligne ; Entrée seule → envoie
            if e.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                super().keyPressEvent(e)
                return
            self.submit.emit()
            return
        super().keyPressEvent(e)


# ── Poignée d'ouverture/fermeture de la discussion Claude (à droite) ─────────
class _ChatToggleStrip(QWidget):
    """Bande verticale pour ouvrir/fermer la discussion Claude — IDENTIQUE au chat
    du Storyboard de PANDORA (poignée + flèche), placée à DROITE (bord droit)."""

    def __init__(self, panel, start_open: bool = False):
        super().__init__()
        self._panel = panel
        self._open = start_open   # fermé par défaut (comme le chat Storyboard)
        panel.setVisible(start_open)
        self.setFixedWidth(42)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("Ouvrir / fermer l'IA (actions sur le projet)")
        # QWidget custom : sans WA_StyledBackground, le « background » du
        # stylesheet n'est jamais peint → la bande apparaissait NOIRE dans
        # l'onglet Image IA (fond du parent au travers) au lieu du bg1 raccord
        # avec le Storyboard — retour Matthieu 2026-07-03.
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(f"background:{CP['bg1']};")

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        lay.addStretch()
        self._lbl = QLabel("IA")
        self._lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._lbl.setStyleSheet(
            f"color:{CP['accent']};font-size:8px;font-weight:900;"
            f"letter-spacing:1px;background:transparent;")
        lay.addWidget(self._lbl)
        self._arrow = QLabel(self._arrow_char())
        self._arrow.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._arrow.setStyleSheet(
            f"color:{CP['accent']};font-size:18px;font-weight:700;background:transparent;")
        lay.addWidget(self._arrow)
        lay.addStretch()

    def _arrow_char(self) -> str:
        # Chat à DROITE (identique au Storyboard) : ouvert → flèche ❮ (replier vers
        # la droite) ; fermé → ❯ (déplier vers la gauche, là où le chat apparaît).
        return "❮" if self._open else "❯"

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self._open = not self._open
            self._panel.setVisible(self._open)
            self._arrow.setText(self._arrow_char())

    def enterEvent(self, e):
        self._lbl.setStyleSheet(
            "color:#ffffff;font-size:8px;font-weight:900;letter-spacing:1px;background:transparent;")
        self._arrow.setStyleSheet(
            "color:#ffffff;font-size:18px;font-weight:700;background:transparent;")

    def leaveEvent(self, e):
        self._lbl.setStyleSheet(
            f"color:{CP['accent']};font-size:8px;font-weight:900;letter-spacing:1px;background:transparent;")
        self._arrow.setStyleSheet(
            f"color:{CP['accent']};font-size:18px;font-weight:700;background:transparent;")


# ── Dialogue de configuration des clés ───────────────────────────────────────
# URLs consoles (identiques à PANDORA)
_ANT_KEYS    = "https://console.anthropic.com/settings/keys"
_ANT_BILLING = "https://console.anthropic.com/settings/billing"
_FAL_KEYS    = "https://fal.ai/dashboard/keys"
_FAL_BILLING = "https://fal.ai/dashboard/billing"


class KeysDialog(QDialog):
    def __init__(self, cfg, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Clés API & dossier de sortie")
        self.setMinimumWidth(560)
        self._cfg = cfg

        form = QFormLayout(self)
        form.setSpacing(12)

        self._anthropic = QLineEdit(cfg.get("anthropic_key", ""))
        self._anthropic.setEchoMode(QLineEdit.EchoMode.Password)
        self._anthropic.setPlaceholderText("sk-ant-…")
        form.addRow("Clé Anthropic (Claude)",
                    self._key_field(self._anthropic, _ANT_KEYS, _ANT_BILLING))

        self._fal = QLineEdit(cfg.get("fal_key", ""))
        self._fal.setEchoMode(QLineEdit.EchoMode.Password)
        self._fal.setPlaceholderText("fal.ai key — vide = mode mock")
        form.addRow("Clé fal.ai",
                    self._key_field(self._fal, _FAL_KEYS, _FAL_BILLING))

        out_row = QHBoxLayout()
        self._out = QLineEdit(cfg.get("output_dir", ""))
        browse = QPushButton("Parcourir…")
        browse.setObjectName("secondary")
        browse.clicked.connect(self._browse)
        out_row.addWidget(self._out, 1)
        out_row.addWidget(browse)
        form.addRow("Dossier de sortie", out_row)

        btns = QHBoxLayout()
        btns.addStretch(1)
        cancel = QPushButton("Annuler")
        cancel.setObjectName("secondary")
        cancel.clicked.connect(self.reject)
        ok = QPushButton("Enregistrer")
        ok.clicked.connect(self.accept)
        btns.addWidget(cancel)
        btns.addWidget(ok)
        form.addRow(btns)

    def _key_field(self, line_edit, keys_url, billing_url):
        """QLineEdit + liens cliquables (obtenir une clé / facturation)."""
        box = QVBoxLayout()
        box.setSpacing(3)
        box.setContentsMargins(0, 0, 0, 0)
        box.addWidget(line_edit)
        links = QHBoxLayout()
        links.setSpacing(14)
        links.addWidget(self._link("🔑 Obtenir une clé", keys_url))
        links.addWidget(self._link("💳 Recharger / facturation", billing_url))
        links.addStretch(1)
        box.addLayout(links)
        wrap = QWidget()
        wrap.setLayout(box)
        return wrap

    def _link(self, text, url):
        b = QPushButton(text)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        b.setStyleSheet(
            f"QPushButton{{background: transparent; border: none; padding: 0; "
            f"color: {CP['accent']}; font-size: 11px; font-weight: 600; text-align: left;}}"
            f"QPushButton:hover{{color: {CP['text_primary']}; text-decoration: underline;}}")
        b.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(url)))
        return b

    def _browse(self):
        d = QFileDialog.getExistingDirectory(self, "Dossier de sortie", self._out.text())
        if d:
            self._out.setText(d)

    def values(self) -> dict:
        return {
            "anthropic_key": self._anthropic.text().strip(),
            "fal_key":       self._fal.text().strip(),
            "output_dir":    self._out.text().strip() or cfg_mod.default_output_dir(),
        }


class StudioImagesPanel(QWidget):
    """Contenu complet de Studio Images, embarquable comme widget.

    SOURCE UNIQUE : utilisé tel quel par l'app autonome (StudioWindow ci-dessous,
    `python studio_images/main.py`) ET par l'onglet « Image IA » du Studio IA de
    PANDORA (ui/tab_image.py). Faire évoluer ce panneau fait évoluer les deux.
    """

    def __init__(self):
        super().__init__()
        self.cfg = cfg_mod.load_config()
        self._history = []          # conversation Claude (schéma interne chat.py)
        self._ref_paths = []        # images de référence
        self._refs_in_chat = set()  # réfs déjà transmises à Claude
        self._pending_images = []   # images (générées/réfs) à joindre au prochain message
        self._chat_attachments = [] # images jointes UNIQUEMENT à la discussion (pas la génération)
        self._current_path = ""     # dernière image générée
        self._project_id = None     # projet actif (None = session non sauvegardée)
        self._chat_worker = None
        self._synth_worker = None
        self._img_worker = None
        self._abandoned_workers = []  # threads parqués (référence anti-GC)
        # État par PROJET PANDORA (voir _project_session_file) : fichier fixé à
        # la construction, sauvegarde immédiate à chaque changement, prompt
        # tapé au clavier regroupé par un minuteur court.
        self._session_file = ""
        self._restoring = False
        self._autosave_timer = QTimer(self)
        self._autosave_timer.setSingleShot(True)
        self._autosave_timer.setInterval(700)
        self._autosave_timer.timeout.connect(self._autosave_session)

        # Quitter l'app pendant une génération/discussion détruisait le QThread
        # encore vivant → abort C sans traceback. On parque tout à la fermeture
        # (couvre l'onglet Image IA de PANDORA ET l'app autonome).
        _app = QApplication.instance()
        if _app is not None:
            _app.aboutToQuit.connect(self._park_all)
            _app.aboutToQuit.connect(self._flush_session)

        root = QVBoxLayout(self)
        # Marges DROITE et VERTICALES = 0 : la poignée du chat (et le panneau
        # ouvert) doivent toucher les bords haut/bas et droit, comme la poignée du
        # Storyboard — les marges verticales laissaient deux bandes noires
        # au-dessus/au-dessous (retour Matthieu 2026-07-22). Le confort vertical du
        # contenu de gauche est reporté sur left_wrap ci-dessous.
        root.setContentsMargins(14, 0, 0, 0)
        root.setSpacing(10)

        # Corps : génération RECENTRÉE (largeur plafonnée + centrée) dans un SCROLL
        # vertical à GAUCHE + discussion Claude repliable à DROITE (panneau + poignée
        # au bord droit, comme le chat du Storyboard).
        # (Sauvegarder/Ouvrir ont migré à côté du « Moteur de génération ».)
        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        left = self._build_left()
        # Largeur de colonne « document » : MINIMUM confortable + MAXIMUM pour
        # rester centrée sur écran large.
        left.setMinimumWidth(680)
        left.setMaximumWidth(860)
        left_wrap = QWidget()
        lw = QHBoxLayout(left_wrap)
        lw.setContentsMargins(0, 12, 0, 12)   # respiration reprise du root (2026-07-22)
        lw.setSpacing(0)
        lw.addStretch(1)
        lw.addWidget(left)
        lw.addStretch(1)
        # Barre de défilement verticale : si la fenêtre est courte, on swipe
        # haut/bas → preview, boutons et historique ne sont plus cropés.
        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        left_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        left_scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")
        left_scroll.setWidget(left_wrap)

        # Génération à GAUCHE (reste de la largeur), puis le panneau de discussion
        # Claude et SA poignée à l'EXTRÊME DROITE — disposition IDENTIQUE au chat du
        # Storyboard de PANDORA (panneau puis poignée au bord droit).
        self._chat_panel = self._build_right()
        self._chat_panel.setFixedWidth(400)   # 440 → 400 : panneau moins large (2026-07-22)
        self._chat_toggle = _ChatToggleStrip(self._chat_panel)
        body.addWidget(left_scroll, 1)
        body.addWidget(self._chat_panel)
        body.addWidget(self._chat_toggle)

        root.addLayout(body, 1)

        # État du Studio PROPRE AU PROJET PANDORA (demande Matthieu 26/09/2026) :
        # prompt, images de référence, discussion avec Claude, dernière image et
        # réglages vivent dans <projet>/data/Image IA/session_en_cours.json.
        # Avant, les références étaient GLOBALES (config du Studio) : ouvrir un
        # autre projet ramenait celles du précédent, et le prompt comme la
        # discussion disparaissaient à la réouverture. Studio autonome (sans
        # PANDORA) : comportement historique, références dans la config.
        self._session_file = self._project_session_file()
        if self._session_file:
            self._restore_project_session()
        else:
            self._ref_paths = [p for p in self.cfg.get("ref_paths", []) if p and os.path.isfile(p)]
            self._refresh_refs()
        self._prompt.textChanged.connect(self._schedule_autosave)

    # ── État du Studio par projet PANDORA ─────────────────────────────────────
    @staticmethod
    def _project_session_file() -> str:
        """Fichier d'état du Studio pour le projet PANDORA ouvert, '' hors
        PANDORA ou sans projet. Calculé UNE fois, à la construction : ouvrir un
        projet crée une nouvelle fenêtre PANDORA (donc un nouveau panneau), et
        l'ancien panneau, qui se ferme APRÈS le changement de projet, ne doit
        jamais écrire dans le projet suivant."""
        try:
            from core import context as _ctx
            if not (_ctx.get_project_path() or "").strip():
                return ""
            base = _ctx.get_data_root()
        except Exception:
            return ""
        return os.path.join(base, "Image IA", "session_en_cours.json")

    def _restore_project_session(self):
        data = {}
        try:
            with open(self._session_file, encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {}
        self._restoring = True
        try:
            if isinstance(data, dict) and data:
                self._load_session_dict(data)
            else:
                self._ref_paths = []        # projet neuf : rien ne vient d'ailleurs
                self._refresh_refs()
        finally:
            self._restoring = False

    def _schedule_autosave(self):
        if self._session_file and not self._restoring:
            self._autosave_timer.start()

    def _autosave_session(self):
        """Écrit l'état courant du Studio dans le projet (écriture atomique)."""
        if not self._session_file or self._restoring:
            return
        self._autosave_timer.stop()
        tmp = self._session_file + ".tmp"
        try:
            os.makedirs(os.path.dirname(self._session_file), exist_ok=True)
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self._session_dict(), f, ensure_ascii=False, indent=2)
            os.replace(tmp, self._session_file)
        except Exception:
            try:
                os.remove(tmp)
            except Exception:
                pass

    def _flush_session(self):
        """Écrit tout de suite ce qui attend encore (prompt en cours de frappe)."""
        try:
            if self._autosave_timer.isActive():
                self._autosave_session()
        except Exception:
            pass

    def hideEvent(self, e):
        # Changement de projet, fermeture de la fenêtre : rien ne se perd.
        self._flush_session()
        super().hideEvent(e)

    # ── Sauvegarder / Ouvrir — placés à côté du « Moteur de génération » ───────
    def _build_save_open_buttons(self):
        """Crée les boutons Sauvegarder (jaune) / Ouvrir (bleu) d'une session
        Image IA — physiquement dans <projet>/data/Image IA/. Ajoutés dans
        l'en-tête « Moteur de génération » (voir _build_left)."""
        _yellow, _blue = "#f5c518", "#4aa3ff"
        self._btn_img_save = QPushButton("💾  Sauvegarder")
        self._btn_img_save.setToolTip("Sauvegarder cette session Image IA sous un nom")
        self._btn_img_save.setStyleSheet(
            f"QPushButton{{background:transparent;color:{_yellow};"
            f"border:1px solid {_yellow};border-radius:7px;font-size:11px;font-weight:700;padding:5px 12px;}}"
            f"QPushButton:hover{{background:rgba(245,197,24,0.12);}}")
        self._btn_img_save.clicked.connect(self._on_save_session)
        self._btn_img_open = QPushButton("📂  Ouvrir")
        self._btn_img_open.setToolTip("Ouvrir une session Image IA sauvegardée")
        self._btn_img_open.setStyleSheet(
            f"QPushButton{{background:transparent;color:{_blue};"
            f"border:1px solid {_blue};border-radius:7px;font-size:11px;font-weight:700;padding:5px 12px;}}"
            f"QPushButton:hover{{background:rgba(74,163,255,0.12);}}")
        self._btn_img_open.clicked.connect(self._on_open_session)
        return self._btn_img_save, self._btn_img_open

    def _mini_label(self, text):
        lbl = QLabel(text)
        lbl.setStyleSheet(f"color: {CP['text_secondary']}; font-size: 11px; font-weight: 600;")
        return lbl

    def _dim_spin(self, value):
        """Champ de dimension (px) SANS flèches : on clique et on tape la valeur."""
        sb = QSpinBox()
        sb.setRange(64, 14000)
        sb.setValue(int(value))
        sb.setSuffix(" px")
        sb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        sb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sb.setToolTip("Clique et tape la valeur en pixels")
        sb.setStyleSheet(
            f"background:{CP['bg2']}; border:1px solid {CP['border']}; "
            f"border-radius:6px; padding:7px; color:{CP['text_primary']}; font-weight:600;")
        return sb

    # ── Sauvegarder / Ouvrir une session Image IA (dossier « Image IA ») ───────

    def _img_saves_dir(self) -> str:
        """Dossier des sessions Image IA : <projet>/data/Image IA/ si embarqué
        dans PANDORA, sinon le dossier de sortie configuré (app autonome)."""
        try:
            from core.context import get_data_root
            base = get_data_root()
        except Exception:
            base = self.cfg.get("output_dir") or cfg_mod.default_output_dir()
        d = os.path.join(base, "Image IA")
        os.makedirs(d, exist_ok=True)
        return d

    def _session_dict(self) -> dict:
        return {
            "settings": {
                "image_model": self._model.currentData(),
                "format":      self._format.currentData(),
                "custom_w":    self._cw.value(),
                "custom_h":    self._ch.value(),
                "prompt":      self._prompt.toPlainText(),
            },
            "history":    self._history,
            "last_image": self._current_path,
            "ref_paths":  self._ref_paths,
        }

    def _on_save_session(self):
        import json
        # Boîte de dialogue Windows : choisir où enregistrer (défaut = dossier Image IA).
        start = os.path.join(self._img_saves_dir(), "Image IA.json")
        path, _ = QFileDialog.getSaveFileName(
            self, "Sauvegarder la session", start, "Session Image IA (*.json)")
        if not path:
            return
        if not path.lower().endswith(".json"):
            path += ".json"
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self._session_dict(), f, ensure_ascii=False, indent=2)
            self._status.setText("Session sauvegardée ✓")
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Échec de la sauvegarde : {e}")

    def _on_open_session(self):
        import json
        path, _ = QFileDialog.getOpenFileName(
            self, "Ouvrir une session", self._img_saves_dir(),
            "Session Image IA (*.json)")
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Échec de l'ouverture : {e}")
            return
        self._load_session_dict(data)
        self._status.setText("Session ouverte ✓")

    def _load_session_dict(self, data: dict):
        s = data.get("settings", {})
        if s.get("image_model"):
            self._select_data(self._model, s["image_model"])
        if s.get("format"):
            self._select_data(self._format, s["format"])   # peut pré-remplir L/H…
        if s.get("custom_w"):
            self._cw.setValue(int(s["custom_w"]))          # …puis on restaure la taille saisie
        if s.get("custom_h"):
            self._ch.setValue(int(s["custom_h"]))
        self._prompt.setPlainText(s.get("prompt", ""))

        self._history = data.get("history", [])
        self._refs_in_chat = set()
        for m in self._history:
            c = m.get("content")
            if isinstance(c, list):
                for it in c:
                    if it.get("t") == "image":
                        self._refs_in_chat.add(it.get("path"))
        self._rebuild_chat_view()

        self._pending_images = []
        self._chat_attachments = []
        self._refresh_attach()
        self._ref_paths = [p for p in data.get("ref_paths", []) if p and os.path.isfile(p)]
        self._refresh_refs()
        self._persist_refs()
        last = data.get("last_image", "")
        if last and os.path.isfile(last):
            self._current_path = last
            self._show_preview(last)
            self._discuss_btn.setEnabled(True)
        else:
            self._current_path = ""
            self._clear_preview()
            self._discuss_btn.setEnabled(False)

    # ── Panneau gauche : génération ──────────────────────────────────────────
    def _build_left(self):
        panel = QWidget()
        lay = QVBoxLayout(panel)
        lay.setContentsMargins(0, 0, 6, 0)
        lay.setSpacing(10)

        # Moteur de génération (catalogue engines.py)
        self._model = DownComboBox()
        for key, spec in engines.ENGINES.items():
            self._model.addItem(spec["label"], key)
        self._select_data(self._model, self.cfg.get("image_model", engines.DEFAULT_ENGINE))
        self._model.currentIndexChanged.connect(self._on_engine_changed)
        # En-tête : libellé à gauche + Sauvegarder/Ouvrir (session) à droite.
        _eng_head = QHBoxLayout()
        _eng_head.setContentsMargins(0, 0, 0, 0)
        _eng_head.setSpacing(6)
        _eng_head.addWidget(self._section_label("MOTEUR DE GÉNÉRATION"))
        _eng_head.addStretch(1)
        # ☰ Action (Sauvegarder / Ouvrir) — même principe que les autres pages
        # (demande Matthieu 2026-07-23) ; les boutons sources restent vivants.
        _btn_save, _btn_open = self._build_save_open_buttons()
        from ui.widgets import make_actions_menu_button
        self._btn_img_actions = make_actions_menu_button(self, [_btn_save, _btn_open])
        _eng_head.addWidget(self._btn_img_actions)
        lay.addLayout(_eng_head)
        lay.addWidget(self._model)
        # Dans PANDORA : UNE entrée « ComfyUI » au lieu des 101 gabarits, et la
        # ligne Gabarit / Calcul dessous (ui/comfy_choice). Le Studio autonome
        # n'a ni core ni ui : il garde sa liste.
        try:
            from ui.comfy_choice import attach_comfy
            attach_comfy(self._model, "image", layout=lay, after=self._model)
        except ImportError:
            pass

        # Format (templates) + nombre d'images. Choisir un template pré-remplit
        # Largeur/Hauteur ci-dessous (ils restent la source de vérité de la taille).
        row = QHBoxLayout()
        self._format = DownComboBox()
        for key, (label, _sz) in cfg_mod.FORMATS.items():
            self._format.addItem(label, key)
        self._select_data(self._format, self.cfg.get("format", "thumbnail"))
        # NB : on connecte APRÈS _select_data → le format initial ne réécrit pas
        # les Largeur/Hauteur restaurés de la config.
        self._format.currentIndexChanged.connect(self._on_format_changed)

        # Le compteur ×N vit désormais À CÔTÉ de « Générer l'image » (demande
        # Matthieu 2026-07-23) — voir plus bas.
        row.addWidget(self._format, 1)
        lay.addLayout(row)

        # Largeur × Hauteur — TOUJOURS visibles, saisie directe au clavier (pas de
        # flèches). Un template les pré-remplit ; on peut toujours taper une valeur.
        self._custom_row = QWidget()
        crow = QHBoxLayout(self._custom_row)
        crow.setContentsMargins(0, 0, 0, 0)
        crow.setSpacing(8)
        self._cw = self._dim_spin(int(self.cfg.get("custom_w", 1024)))
        self._ch = self._dim_spin(int(self.cfg.get("custom_h", 1024)))
        crow.addWidget(self._mini_label("Largeur"))
        crow.addWidget(self._cw, 1)
        crow.addWidget(self._mini_label("Hauteur"))
        crow.addWidget(self._ch, 1)
        lay.addWidget(self._custom_row)

        # Prompt — en-tête avec bibliothèque de prompts
        prompt_head = QHBoxLayout()
        prompt_head.addWidget(self._section_label("PROMPT"))
        prompt_head.addStretch(1)
        # « Prompts enregistrés » RETIRÉ de l'affichage (demande Matthieu
        # 2026-07-23) — combo vivant (bibliothèque réactivable d'un mot).
        self._prompt_lib = DownComboBox(self)
        self._prompt_lib.setMinimumWidth(150)
        self._prompt_lib.setToolTip("Prompts enregistrés — sélectionne pour charger")
        self._prompt_lib.activated.connect(self._on_prompt_selected)
        self._prompt_lib.hide()
        # Boutons 💾/🗑 RETIRÉS de l'affichage (demande Matthieu 2026-07-23) —
        # widgets vivants et branchés pour les réactiver d'un mot.
        save_p = QPushButton("💾", self)
        save_p.setObjectName("secondary")
        save_p.setFixedWidth(36)
        save_p.setToolTip("Enregistrer le prompt actuel")
        save_p.clicked.connect(self._save_prompt_clicked)
        save_p.hide()
        del_p = QPushButton("🗑", self)
        del_p.setObjectName("secondary")
        del_p.setFixedWidth(36)
        del_p.setToolTip("Supprimer le prompt sélectionné")
        del_p.clicked.connect(self._delete_prompt_clicked)
        del_p.hide()
        lay.addLayout(prompt_head)

        self._prompt = QTextEdit()
        self._prompt.setPlaceholderText(
            "Le prompt apparaît ici depuis la discussion avec Claude — "
            "ou écris/édite-le directement.")
        self._prompt.setMinimumHeight(110)
        self._prompt.setMaximumHeight(160)
        lay.addWidget(self._prompt)
        self._refresh_prompt_lib()

        # Références
        lay.addWidget(self._section_label("RÉFÉRENCES"))

        # Indication du support des références par le moteur sélectionné
        self._refs_hint = QLabel("")
        self._refs_hint.setWordWrap(True)
        self._refs_hint.setStyleSheet(f"color: {CP['text_secondary']}; font-size: 11px;")
        lay.addWidget(self._refs_hint)

        self._refs_row = QHBoxLayout()
        # Marges 0 : les marges par défaut (~11 px) coupaient le bas des tuiles
        # 56 px dans le conteneur à hauteur fixe (retour Matthieu 2026-07-23).
        self._refs_row.setContentsMargins(0, 0, 0, 0)
        self._refs_row.setSpacing(6)
        self._refs_row.addStretch(1)
        # Zone de DÉPÔT : glisser-déposer des images directement en référence.
        refs_wrap = _ImageDropZone(self._add_ref_files)
        refs_wrap.setLayout(self._refs_row)
        refs_wrap.setFixedHeight(64)
        refs_wrap.setToolTip("Glisser-déposer des images ici pour les ajouter en référence")
        lay.addWidget(refs_wrap)

        self._on_engine_changed()  # initialise le hint
        self._refresh_refs()       # construit les slots + tuile « + »

        # Génération — compteur ×N accolé au bouton (flèches ▲/▼ latérales,
        # même pattern que le dialogue personnage — demande Matthieu 2026-07-23).
        self._gen_btn = QPushButton("⚡  GÉNÉRER L'IMAGE")
        self._gen_btn.clicked.connect(self._generate)
        _cw, self._count = self._count_spin(
            int(self.cfg.get("count", 1)),
            tooltip=("Nombre d'images à générer (variations).\n"
                     "Le lot part en file d'attente ; « Annuler » interrompt le reste.\n"
                     "⚠ Chaque image du lot est facturée séparément par le moteur."))
        self._count.valueChanged.connect(self._on_count_changed)
        _gen_row = QHBoxLayout()
        _gen_row.setContentsMargins(0, 0, 0, 0)
        _gen_row.setSpacing(6)
        _gen_row.addWidget(self._gen_btn, 1)
        _gen_row.addWidget(_cw)
        lay.addLayout(_gen_row)

        # Comparatif multi-moteurs : une image par MOTEUR CHOISI (multi-sélection).
        # Style contour (jamais de suffixe hex-opacity sur fond sombre).
        self._gen_all_btn = QPushButton("🧪  Générer avec plusieurs moteurs")
        self._gen_all_btn.setObjectName("secondary")
        self._gen_all_btn.setStyleSheet(
            f"QPushButton{{background: transparent; color: {CP['accent']}; "
            f"border: 1px solid {CP['accent_dim']}; border-radius: 8px; "
            f"font-weight: 700; padding: 6px;}}"
            f"QPushButton:hover{{background: rgba(78,205,196,0.10); "
            f"border-color: {CP['accent']};}}"
            f"QPushButton:disabled{{color: {CP['text_dim']}; "
            f"border-color: {CP['border']};}}")
        self._gen_all_btn.setToolTip(
            "Choisis PLUSIEURS moteurs, puis génère ×N images par moteur sélectionné, "
            "à la suite, avec le même prompt — pour comparer les rendus.\n"
            "Le nom du moteur est ajouté à la fin de chaque fichier.\n"
            "⚠ Chaque image est facturée séparément ; « Annuler » interrompt la file.")
        self._gen_all_btn.clicked.connect(self._generate_all_engines)
        _caw, self._count_all = self._count_spin(
            int(self.cfg.get("count_all", 1)),
            tooltip=("Nombre d'images générées PAR MOTEUR sélectionné.\n"
                     "⚠ Chaque image est facturée séparément."))
        self._count_all.valueChanged.connect(self._on_count_all_changed)
        _ga_row = QHBoxLayout()
        _ga_row.setContentsMargins(0, 0, 0, 0)
        _ga_row.setSpacing(6)
        _ga_row.addWidget(self._gen_all_btn, 1)
        _ga_row.addWidget(_caw)
        lay.addLayout(_ga_row)

        # Annuler — visible uniquement pendant un travail en cours
        self._cancel_btn = QPushButton("✕  Annuler")
        self._cancel_btn.setObjectName("secondary")
        self._cancel_btn.setStyleSheet(
            f"QPushButton{{background: transparent; color: {CP.get('red', '#ff4f6a')}; "
            f"border: 1px solid rgba(255,79,106,0.40); border-radius: 8px; "
            f"font-weight: 700; padding: 6px;}}"
            f"QPushButton:hover{{background: rgba(255,79,106,0.10); "
            f"border-color: rgba(255,79,106,0.70);}}")
        self._cancel_btn.clicked.connect(self._cancel_work)
        self._cancel_btn.setVisible(False)
        lay.addWidget(self._cancel_btn)

        self._progress = QProgressBar()
        self._progress.setRange(0, 100)
        self._progress.setValue(0)
        self._progress.setVisible(False)   # visible seulement pendant le chargement
        lay.addWidget(self._progress)
        self._status = QLabel("")
        self._status.setStyleSheet(f"color: {CP['text_secondary']}; font-size: 11px;")
        lay.addWidget(self._status)

        # Aperçu : COMPACT tant qu'aucune image (petit cadre placeholder), puis
        # dimensionné EXACTEMENT à l'image générée (mise à l'échelle pour tenir
        # dans la zone) → pas de bandes noires autour. Centré ; le ressort ajouté
        # en bas de colonne absorbe l'espace libre (contenu calé en haut).
        # Actions image — AU-DESSUS de l'aperçu (demande Matthieu 2026-07-23).
        actions = QHBoxLayout()
        self._discuss_btn = QPushButton("💬  Analyser avec Claude")
        self._discuss_btn.setObjectName("secondary")
        self._discuss_btn.setToolTip("Envoie l'image générée à Claude pour qu'il l'analyse")
        self._discuss_btn.clicked.connect(self._send_result_to_claude)
        self._discuss_btn.setEnabled(False)
        self._open_dir_btn = QPushButton("📁  Dossier de destination")
        self._open_dir_btn.setObjectName("secondary")
        self._open_dir_btn.setToolTip("Ouvre le dossier de sortie avec l'image sélectionnée")
        self._open_dir_btn.clicked.connect(self._open_dir)
        actions.addWidget(self._discuss_btn, 1)
        actions.addWidget(self._open_dir_btn, 1)
        lay.addLayout(actions)

        # Outpaint FLUX.2 (2026-07-23) : étendre l'image AFFICHÉE vers un autre
        # format (marges générées par l'IA) — actif dès qu'une image existe.
        self._outpaint_btn = QPushButton("⤢  Étendre l'image (Outpaint)")
        self._outpaint_btn.setObjectName("secondary")
        self._outpaint_btn.setToolTip(
            "FLUX.2 [pro] Outpaint : étend l'image affichée au-delà de ses bords "
            "vers le format choisi (ex. 16:9 → 21:9), sans recadrer.\n"
            "~$0.03 le 1er Mpx de sortie + $0.015/Mpx supplémentaire.")
        self._outpaint_btn.clicked.connect(self._on_outpaint)
        self._outpaint_btn.setEnabled(False)
        lay.addWidget(self._outpaint_btn)

        # Aperçu : MASQUÉ tant qu'aucune image (plus de rectangle « En attente
        # d'aperçu », demande Matthieu 2026-07-23) ; dimensionné EXACTEMENT à
        # l'image générée ensuite → pas de bandes noires autour.
        self._preview = QLabel("")
        self._preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._preview.setStyleSheet(
            f"QLabel{{background: {CP['bg2']}; border: 1px solid {CP['border_bright']}; "
            f"border-radius: 12px; color: {CP['text_secondary']}; font-size: 14px;}}")
        self._preview.setVisible(False)
        lay.addWidget(self._preview, 0, Qt.AlignmentFlag.AlignHCenter)

        # Historique de session
        self._hist_row = QHBoxLayout()
        self._hist_row.setSpacing(6)
        self._hist_row.addStretch(1)
        hist_wrap = QWidget()
        hist_wrap.setLayout(self._hist_row)
        hist_scroll = QScrollArea()
        hist_scroll.setWidgetResizable(True)
        hist_scroll.setWidget(hist_wrap)
        hist_scroll.setFixedHeight(74)
        hist_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        hist_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        lay.addWidget(hist_scroll)

        # Ressort final : absorbe l'espace libre en bas → tout le contenu reste
        # calé en haut, l'aperçu garde sa taille réelle (pas de trous au milieu).
        lay.addStretch(1)

        return panel

    # ── Panneau droit : chat ─────────────────────────────────────────────────
    def _build_right(self):
        # Le fond du Studio IA est NOIR (bg0, comme Conducteur/Scénario) ; le
        # panneau IA (chat), lui, reste BLEU MARINE (bg1) — demande Matthieu
        # 2026-07-05 (« le reste noir, l'onglet IA reste bleu marine »). Sélecteur
        # par objectName + WA_StyledBackground = seul le panneau prend bg1, pas ses
        # enfants (qui gardent leurs fonds), et le fond est peint de façon fiable.
        panel = QWidget()
        panel.setObjectName("iaChatPanel")
        panel.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        # bg1 sur le panneau ET ses conteneurs directs (barre pièces jointes, indicateur
        # « Claude réfléchit »…) : sinon le global QWidget{bg0} les laisse NOIRS entre
        # les éléments stylés (retour Matthieu 2026-07-05 : « du noir sous les textes »).
        panel.setStyleSheet(
            f"QWidget#iaChatPanel, QWidget#iaChatPanel > QWidget {{background:{CP['bg1']};}}")
        lay = QVBoxLayout(panel)
        lay.setContentsMargins(6, 0, 0, 0)
        lay.setSpacing(8)

        # En-tête style chat Storyboard : icône ✦ + titre + bouton « effacer ».
        _chat_header = QWidget()
        _chat_header.setStyleSheet(
            f"background:{CP['bg2']};border:1px solid {CP['border']};border-radius:8px;")
        _chl = QHBoxLayout(_chat_header)
        _chl.setContentsMargins(12, 7, 8, 7)
        _chl.setSpacing(8)
        _ico = QLabel("✦")
        _ico.setStyleSheet(f"color:{CP['accent']};font-size:13px;background:transparent;border:none;")
        _chl.addWidget(_ico)
        _ttl = QLabel("IA")
        _ttl.setStyleSheet(
            f"color:{CP['text_primary']};font-size:12px;font-weight:700;background:transparent;border:none;")
        _chl.addWidget(_ttl)
        _chl.addStretch(1)
        _btn_clear = QPushButton("✕")
        _btn_clear.setFixedSize(20, 20)
        _btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        _btn_clear.setToolTip("Effacer la conversation")
        _btn_clear.setStyleSheet(
            f"QPushButton{{background:transparent;color:{CP['text_dim']};"
            f"border:none;font-size:10px;font-weight:700;}}"
            f"QPushButton:hover{{color:{CP['text_primary']};}}")
        _btn_clear.clicked.connect(self._clear_chat)
        _chl.addWidget(_btn_clear)
        lay.addWidget(_chat_header)

        self._chat_scroll = QScrollArea()
        self._chat_scroll.setWidgetResizable(True)
        chat_wrap = QWidget()
        # Zone de défilement du chat = BLEU MARINE (bg1) elle aussi (sinon le
        # viewport reste noir et seul le pourtour du panneau est marine).
        chat_wrap.setObjectName("iaChatWrap")
        chat_wrap.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        chat_wrap.setStyleSheet(f"QWidget#iaChatWrap{{background:{CP['bg1']};}}")
        self._chat_layout = QVBoxLayout(chat_wrap)
        self._chat_layout.setContentsMargins(2, 2, 8, 2)
        self._chat_layout.setSpacing(8)
        self._chat_layout.addStretch(1)
        self._chat_scroll.setWidget(chat_wrap)
        # Le VIEWPORT du scroll aussi en marine (sinon une bande noire subsiste en
        # haut, à droite de la bulle — le viewport interne garde le bg0 global).
        self._chat_scroll.viewport().setStyleSheet(f"background:{CP['bg1']};")
        lay.addWidget(self._chat_scroll, 1)

        self._greeting = (
            "Salut ! Décris-moi le visuel à créer pour PANDORA — logo, vignette, "
            "bannière, affiche… (sujet, usage, texte, ambiance). Tu peux aussi me "
            "joindre une image de référence. Je t'aide à le concevoir, puis je "
            "génère le prompt.")
        self._add_bubble("assistant", self._greeting)

        # Indicateur de chargement DU CHAT (« Claude réfléchit ») — distinct de la
        # barre de génération à gauche, qui ne sert qu'au prompt et à l'image.
        self._chat_busy = QWidget()
        _cb = QHBoxLayout(self._chat_busy)
        _cb.setContentsMargins(2, 0, 8, 0)
        _cb.setSpacing(8)
        self._chat_status = QLabel("")
        self._chat_status.setStyleSheet(
            f"color:{CP['accent']};font-size:11px;background:transparent;")
        _cb.addWidget(self._chat_status)
        self._chat_progress = QProgressBar()
        self._chat_progress.setRange(0, 0)        # indéterminé (animé)
        self._chat_progress.setTextVisible(False)
        self._chat_progress.setFixedHeight(6)
        _cb.addWidget(self._chat_progress, 1)
        self._chat_busy.setVisible(False)
        lay.addWidget(self._chat_busy)

        # Pièces jointes de discussion (n'entrent PAS dans la génération)
        attach_head = QHBoxLayout()
        lbl = QLabel("📎 Joindre à la discussion")
        lbl.setToolTip("Ces images accompagnent la discussion avec l'assistant — "
                       "elles ne servent pas de références de génération.")
        lbl.setStyleSheet(f"color: {CP['text_dim']}; font-size: 10px; font-weight: 600;")
        attach_head.addWidget(lbl)
        attach_head.addStretch(1)
        lay.addLayout(attach_head)

        self._attach_row = QHBoxLayout()
        # Marges 0 : les marges par défaut coupaient le bas des tuiles 56 px
        # (boutons de pièces jointes tronqués — retour Matthieu 2026-07-23).
        self._attach_row.setContentsMargins(0, 0, 0, 0)
        self._attach_row.setSpacing(6)
        self._attach_row.addStretch(1)
        attach_wrap = _ImageDropZone(self._add_attach_files)
        attach_wrap.setLayout(self._attach_row)
        attach_wrap.setFixedHeight(64)
        attach_wrap.setToolTip("Glisser-déposer des images ici pour les joindre à la discussion")
        lay.addWidget(attach_wrap)
        self._refresh_attach()

        self._input = ChatInput()
        self._input.setPlaceholderText("Ton message…  (Entrée pour envoyer · Maj+Entrée = nouvelle ligne)")
        self._input.setFixedHeight(84)
        self._input.submit.connect(self._send_chat)
        lay.addWidget(self._input)

        # Bouton d'envoi explicite, au-dessus de « Générer le prompt… » (l'envoi
        # ne se faisait plus qu'avec Entrée) — demande Matthieu 2026-07-06.
        send_btn = QPushButton("☁  Envoyer à Claude")
        send_btn.clicked.connect(lambda: self._send_chat())
        lay.addWidget(send_btn)

        synth = QPushButton("✨ Générer le prompt depuis la discussion")
        synth.setObjectName("secondary")
        synth.clicked.connect(self._synth_prompt)
        lay.addWidget(synth)

        return panel

    # ── Helpers UI ───────────────────────────────────────────────────────────
    def _section_label(self, text):
        lbl = QLabel(text)
        lbl.setStyleSheet(
            f"color: {CP['text_dim']}; font-size: 10px; font-weight: 700; letter-spacing: 1.5px;")
        return lbl

    def _select_data(self, combo, data):
        idx = combo.findData(data)
        if idx >= 0:
            combo.setCurrentIndex(idx)
            return
        # Un gabarit ComfyUI enregistré (session, projet) : une seule entrée le
        # porte, il se choisit dans la ligne Gabarit (ui/comfy_choice).
        try:
            from ui.comfy_choice import select_key
            select_key(combo, data)
        except ImportError:
            pass

    def _add_bubble(self, role, text, images=None):
        box = QVBoxLayout()
        box.setSpacing(4)
        box.setContentsMargins(0, 0, 0, 0)

        if text:
            bubble = _Bubble(text)
            bubble.setStyleSheet(BUBBLE_USER if role == "user" else BUBBLE_AI)
            box.addWidget(bubble)

        # Vignettes des images jointes au message
        if images:
            thumbs = QHBoxLayout()
            thumbs.setSpacing(4)
            if role == "user":
                thumbs.addStretch(1)
            for p in images:
                t = QLabel()
                pm = self._thumb_pixmap(p, 54)
                if pm is not None and not pm.isNull():
                    t.setPixmap(pm.scaled(54, 54, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                          Qt.TransformationMode.SmoothTransformation))
                else:
                    t.setText("?")
                    t.setAlignment(Qt.AlignmentFlag.AlignCenter)
                t.setFixedSize(54, 54)
                t.setStyleSheet(f"border: 1px solid {CP['accent_dim']}; border-radius: 5px;")
                t.setToolTip(os.path.basename(p))
                thumbs.addWidget(t)
            if role != "user":
                thumbs.addStretch(1)
            box.addLayout(thumbs)

        inner = QWidget()
        inner.setLayout(box)
        inner.setMaximumWidth(440)

        wrap = QHBoxLayout()
        if role == "user":
            wrap.addStretch(1)
            wrap.addWidget(inner)
        else:
            wrap.addWidget(inner)
            wrap.addStretch(1)
        container = QWidget()
        container.setLayout(wrap)
        self._chat_layout.insertWidget(self._chat_layout.count() - 1, container)

        # auto-scroll
        bar = self._chat_scroll.verticalScrollBar()
        bar.setMaximum(bar.maximum() + 400)
        bar.setValue(bar.maximum())

    # ── Clés API ─────────────────────────────────────────────────────────────
    def _open_keys(self):
        dlg = KeysDialog(self.cfg, self)
        if dlg.exec():
            self.cfg.update(dlg.values())
            self._persist_cfg()

    def _persist_cfg(self):
        self.cfg["image_model"] = self._model.currentData()
        self.cfg["format"] = self._format.currentData()
        self.cfg["custom_w"] = self._cw.value()
        self.cfg["custom_h"] = self._ch.value()
        self.cfg["count"] = self._count.value()
        cfg_mod.save_config(self.cfg)
        self._autosave_session()     # et les réglages du projet ouvert

    def _on_format_changed(self):
        """Sélectionner un template qui a des dimensions les reporte automatiquement
        dans Largeur/Hauteur. « Personnalisé… » ne touche pas aux valeurs saisies."""
        fmt = self._format.currentData()
        if fmt and fmt != "free" and fmt in cfg_mod.FORMATS:
            w, h = cfg_mod.FORMATS[fmt][1]
            self._cw.setValue(int(w))
            self._ch.setValue(int(h))

    def _on_engine_changed(self):
        key = self._model.currentData()
        # Support des références par ce moteur
        if hasattr(self, "_refs_hint"):
            sup = engines.ref_support(key)
            self._refs_hint.setText(_tr(sup.get("hint", "")))
            supports = sup.get("max", 0) > 0
            color = CP["text_secondary"] if supports else CP["orange"]
            self._refs_hint.setStyleSheet(f"color: {color}; font-size: 11px;")
            self._refresh_refs()  # affiche/masque la tuile « + » selon le moteur

    # ── Tuiles d'image réutilisables (style PANDORA) ─────────────────────────
    def _thumb_tile(self, path, on_remove):
        t = QLabel()
        pm = self._thumb_pixmap(path, 56)
        if pm is not None and not pm.isNull():
            t.setPixmap(pm.scaled(56, 56, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                  Qt.TransformationMode.SmoothTransformation))
        else:
            t.setText("?")
            t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        t.setFixedSize(56, 56)
        t.setStyleSheet(f"border: 1px solid {CP['border_bright']}; border-radius: 8px;")
        t.setToolTip("Cliquer pour retirer\n" + os.path.basename(path))
        t.setCursor(Qt.CursorShape.PointingHandCursor)
        t.mousePressEvent = lambda e, p=path: on_remove(p)
        return t

    def _count_spin(self, initial: int, tooltip: str = ""):
        """(widget, QSpinBox) : compteur « ×N » compact avec deux vraies flèches
        ▲/▼ latérales — les boutons natifs du QSpinBox sont invisibles sur le
        style sombre (même solution que le dialogue personnage, 2026-07-23)."""
        spin = QSpinBox()
        spin.setRange(1, 10)
        spin.setValue(max(1, min(10, initial)))
        spin.setPrefix("×")
        spin.setButtonSymbols(QSpinBox.ButtonSymbols.NoButtons)
        spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        spin.setFixedSize(52, 40)
        spin.setToolTip(tooltip)
        spin.setStyleSheet(
            f"background:{CP['bg2']};border:1px solid {CP['border']};border-radius:6px;"
            f"padding:0 4px;color:{CP['text_primary']};font-weight:600;")
        wrap = QWidget()
        h = QHBoxLayout(wrap)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(3)
        h.addWidget(spin)
        col = QVBoxLayout()
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(2)
        for _sym, _fn in (("▲", spin.stepUp), ("▼", spin.stepDown)):
            b = QPushButton(_sym)
            b.setFixedSize(20, 19)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(_fn)
            b.setStyleSheet(
                f"QPushButton{{background:{CP['bg4']};border:none;border-radius:3px;"
                f"color:{CP['text_secondary']};font-size:8px;padding:0;}}"
                f"QPushButton:hover{{color:{CP['text_primary']};background:{CP['bg3']};}}")
            col.addWidget(b)
        h.addLayout(col)
        return wrap, spin

    def _on_count_changed(self, v: int):
        self.cfg["count"] = int(v)
        cfg_mod.save_config(self.cfg)

    def _on_count_all_changed(self, v: int):
        self.cfg["count_all"] = int(v)
        cfg_mod.save_config(self.cfg)

    def _add_tile(self, on_add, tooltip=""):
        t = QLabel("＋")
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        t.setFixedSize(56, 56)
        t.setStyleSheet(
            f"QLabel{{border: 1px dashed {CP['border_bright']}; border-radius: 8px; "
            f"color: {CP['text_secondary']}; font-size: 24px; background: {CP['bg2']};}}")
        t.setToolTip(tooltip or "Ajouter une image")
        t.setCursor(Qt.CursorShape.PointingHandCursor)
        t.mousePressEvent = lambda e: on_add()
        return t

    def _target_size(self):
        # Largeur/Hauteur sont la source de vérité (toujours visibles ; un template
        # les pré-remplit). La taille de sortie exacte = ces deux champs.
        return (self._cw.value(), self._ch.value())

    # ── Projets ──────────────────────────────────────────────────────────────
    def _refresh_projects(self):
        self._project_combo.blockSignals(True)
        self._project_combo.clear()
        self._project_combo.addItem("(session non sauvegardée)", None)
        for p in projects.list_projects():
            self._project_combo.addItem(p["name"], p["id"])
        # Resélectionne le projet actif
        idx = self._project_combo.findData(self._project_id) if self._project_id else 0
        self._project_combo.setCurrentIndex(max(0, idx))
        self._project_combo.blockSignals(False)

    def _on_project_change(self, _index):
        pid = self._project_combo.currentData()
        if pid is None or pid == self._project_id:
            return
        try:
            self._load_project_into_ui(pid)
        except Exception as e:
            QMessageBox.critical(self, "Projet", f"Impossible d'ouvrir : {e}")
            self._refresh_projects()

    def _new_project(self):
        name, ok = QInputDialog.getText(self, "Nouveau projet", "Nom du projet :")
        if not ok or not name.strip():
            return
        pid = projects.create_project(name.strip(), int(time.time()))
        self._project_id = pid
        self._reset_session()
        self._save_project_data()      # enregistre les réglages courants
        self._refresh_projects()
        self._status.setText(f"Projet « {name.strip()} » créé.")

    def _save_project_clicked(self):
        if not self._project_id:
            # Pas de projet actif → en créer un
            self._new_project()
            return
        self._save_project_data()
        self._status.setText("Projet enregistré ✓")

    def _autosave(self):
        if self._project_id:
            try:
                self._save_project_data()
            except Exception:
                pass
        # Et l'état du Studio dans le projet PANDORA ouvert (s'il y en a un).
        self._autosave_session()

    def _save_project_data(self):
        if not self._project_id:
            return
        try:
            data = projects.load_project(self._project_id)
        except Exception:
            data = {"name": self._project_id, "created": int(time.time())}
        data["updated"] = int(time.time())
        data["settings"] = {
            "image_model": self._model.currentData(),
            "format":      self._format.currentData(),
            "custom_w":    self._cw.value(),
            "custom_h":    self._ch.value(),
            "prompt":      self._prompt.toPlainText(),
        }
        data["history"] = self._history
        data["last_image"] = self._current_path
        data["ref_paths"] = self._ref_paths
        projects.save_project(self._project_id, data)

    def _load_project_into_ui(self, pid):
        data = projects.load_project(pid)
        self._project_id = pid

        s = data.get("settings", {})
        if s.get("image_model"):
            self._select_data(self._model, s["image_model"])
        if s.get("format"):
            self._select_data(self._format, s["format"])   # peut pré-remplir L/H…
        if s.get("custom_w"):
            self._cw.setValue(int(s["custom_w"]))          # …puis on restaure la taille saisie
        if s.get("custom_h"):
            self._ch.setValue(int(s["custom_h"]))
        self._prompt.setPlainText(s.get("prompt", ""))

        # Fil de discussion
        self._history = data.get("history", [])
        self._refs_in_chat = set()
        for m in self._history:
            c = m.get("content")
            if isinstance(c, list):
                for it in c:
                    if it.get("t") == "image":
                        self._refs_in_chat.add(it.get("path"))
        self._rebuild_chat_view()

        # Aperçu
        self._pending_images = []
        self._chat_attachments = []
        self._refresh_attach()
        # Images de référence (génération) — restaurées depuis le projet
        self._ref_paths = [p for p in data.get("ref_paths", []) if p and os.path.isfile(p)]
        self._refresh_refs()
        self._persist_refs()
        last = data.get("last_image", "")
        if last and os.path.isfile(last):
            self._current_path = last
            self._show_preview(last)
            self._discuss_btn.setEnabled(True)
        else:
            self._current_path = ""
            self._clear_preview()
            self._discuss_btn.setEnabled(False)
        self._refresh_projects()
        self._status.setText(f"Projet « {data.get('name', pid)} » ouvert.")

    def _reset_session(self):
        self._history = []
        self._refs_in_chat = set()
        self._pending_images = []
        self._chat_attachments = []
        self._ref_paths = []
        self._current_path = ""
        self._refresh_attach()
        self._refresh_refs()
        self._persist_refs()
        self._rebuild_chat_view()
        self._clear_preview()
        self._discuss_btn.setEnabled(False)
        # vide l'historique de miniatures
        while self._hist_row.count() > 1:
            item = self._hist_row.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _clear_chat(self):
        """Efface la conversation (bouton ✕ de l'en-tête, comme le chat Storyboard)."""
        self._history = []
        self._refs_in_chat = set()
        self._rebuild_chat_view()
        self._autosave_session()

    def _rebuild_chat_view(self):
        # Retire toutes les bulles (garde le stretch final)
        while self._chat_layout.count() > 1:
            item = self._chat_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._add_bubble("assistant", self._greeting)
        for m in self._history:
            c = m["content"]
            imgs = ([it["path"] for it in c if it.get("t") == "image" and it.get("path")]
                    if isinstance(c, list) else [])
            self._add_bubble(m["role"], text_of(c), images=imgs)

    # ── Chat ─────────────────────────────────────────────────────────────────
    def _send_chat(self):
        self._do_send(self._input.toPlainText().strip(), from_input=True)

    def _send_result_to_claude(self):
        """Joint l'image générée et demande à Claude de l'analyser."""
        if not self._current_path or not os.path.isfile(self._current_path):
            return
        if self._current_path not in self._pending_images:
            self._pending_images.append(self._current_path)
        self._do_send(
            "Voici l'image générée. Analyse-la : composition, lisibilité du texte, "
            "safe zone, cohérence avec le branding PANDORA, et dis-moi précisément "
            "quoi ajuster dans le prompt.")

    def _add_chat_attachment(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Joindre à la discussion", "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)")
        self._add_attach_files(files)

    def _add_attach_files(self, files):
        """Joint des fichiers image à la discussion (dialogue OU glisser-déposer)."""
        for f in files:
            if f and f not in self._chat_attachments and len(self._chat_attachments) < 6:
                self._chat_attachments.append(f)
        self._refresh_attach()

    def _remove_chat_attachment(self, path):
        if path in self._chat_attachments:
            self._chat_attachments.remove(path)
            self._refresh_attach()

    def _refresh_attach(self):
        if not hasattr(self, "_attach_row"):
            return
        while self._attach_row.count() > 1:  # garde le stretch final
            item = self._attach_row.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for p in self._chat_attachments:
            tile = self._thumb_tile(p, self._remove_chat_attachment)
            self._attach_row.insertWidget(self._attach_row.count() - 1, tile)
        # Tuile « + » (jusqu'à 6 pièces jointes de discussion)
        if len(self._chat_attachments) < 6:
            add = self._add_tile(self._add_chat_attachment,
                                 "Joindre une image à la discussion")
            self._attach_row.insertWidget(self._attach_row.count() - 1, add)

    def _do_send(self, text, from_input=False):
        # Images à joindre : générées en attente + réfs pas encore envoyées + pièces jointes de discussion
        new_refs = [p for p in self._ref_paths if p not in self._refs_in_chat]
        imgs = list(self._pending_images) + new_refs + list(self._chat_attachments)
        # dédoublonne en conservant l'ordre
        seen = set()
        imgs = [p for p in imgs if not (p in seen or seen.add(p))]
        if not text and not imgs:
            return
        if not text and imgs:
            text = "Analyse cette/ces image(s)."
        if from_input:
            self._input.clear()

        if imgs:
            content = [{"t": "image", "path": p} for p in imgs]
            content.append({"t": "text", "text": text})
            for p in new_refs:
                self._refs_in_chat.add(p)
        else:
            content = text
        self._pending_images = []
        self._chat_attachments = []
        self._refresh_attach()

        self._add_bubble("user", text, images=imgs)
        self._history.append({"role": "user", "content": content})
        self._autosave_session()

        self._set_chat_busy(True, "Claude réfléchit…")
        self._park_worker(self._chat_worker)   # jamais écraser un thread vivant
        self._chat_worker = ChatWorker(self.cfg.get("anthropic_key", ""), list(self._history))
        self._chat_worker.done.connect(self._on_chat_done)
        self._chat_worker.failed.connect(self._on_chat_error)
        self._chat_worker.notice.connect(lambda m: self._set_chat_busy(True, m))
        self._chat_worker.start()

    def _on_chat_done(self, reply):
        self._set_chat_busy(False)
        self._history.append({"role": "assistant", "content": reply})
        self._add_bubble("assistant", reply)
        self._autosave()

    def _on_chat_error(self, msg):
        # Retire le dernier tour utilisateur pour garder l'historique cohérent
        if self._history and self._history[-1]["role"] == "user":
            self._history.pop()
        self._autosave_session()
        self._set_chat_busy(False)
        QMessageBox.critical(self, "Erreur", msg)

    def _synth_prompt(self):
        if not self._history:
            QMessageBox.information(self, "Studio Images",
                                    "Discute d'abord avec Claude pour décrire ton idée.")
            return
        self._set_busy(True, "Synthèse du prompt…")
        fmt_label = self._format.currentText()
        self._park_worker(self._synth_worker)   # jamais écraser un thread vivant
        self._synth_worker = SynthPromptWorker(
            self.cfg.get("anthropic_key", ""), list(self._history), fmt_label)
        self._synth_worker.done.connect(self._on_synth_done)
        self._synth_worker.failed.connect(self._on_worker_error)
        self._synth_worker.start()

    def _on_synth_done(self, prompt):
        self._set_busy(False, "Prompt prêt — vérifie-le puis Génère.")
        self._prompt.setPlainText(prompt)

    # ── Bibliothèque de prompts ──────────────────────────────────────────────
    def _refresh_prompt_lib(self):
        self._prompt_lib.blockSignals(True)
        self._prompt_lib.clear()
        self._prompt_lib.addItem("— Prompts enregistrés —", None)
        for it in prompt_lib.load_prompts():
            self._prompt_lib.addItem(it.get("name", "?"), it.get("prompt", ""))
        self._prompt_lib.setCurrentIndex(0)
        self._prompt_lib.blockSignals(False)

    def _on_prompt_selected(self, index):
        data = self._prompt_lib.itemData(index)
        if data:
            self._prompt.setPlainText(data)
            self._status.setText(f"Prompt « {self._prompt_lib.currentText()} » chargé.")

    def _save_prompt_clicked(self):
        text = self._prompt.toPlainText().strip()
        if not text:
            QMessageBox.information(self, "Studio Images", "Le champ Prompt est vide.")
            return
        name, ok = QInputDialog.getText(self, "Enregistrer le prompt", "Nom du prompt :")
        if not ok or not name.strip():
            return
        prompt_lib.save_prompt(name.strip(), text)
        self._refresh_prompt_lib()
        idx = self._prompt_lib.findText(name.strip())
        if idx >= 0:
            self._prompt_lib.setCurrentIndex(idx)
        self._status.setText(f"Prompt « {name.strip()} » enregistré ✓")

    def _delete_prompt_clicked(self):
        name = self._prompt_lib.currentText()
        if self._prompt_lib.currentData() is None:
            QMessageBox.information(self, "Studio Images",
                                    "Sélectionne d'abord un prompt enregistré à supprimer.")
            return
        if QMessageBox.question(self, "Supprimer", f"Supprimer le prompt « {name} » ?") \
                == QMessageBox.StandardButton.Yes:
            prompt_lib.delete_prompt(name)
            self._refresh_prompt_lib()
            self._status.setText(f"Prompt « {name} » supprimé.")

    # ── Références ───────────────────────────────────────────────────────────
    def _store_ref(self, src):
        """Copie l'image (nom = hash du contenu) et retourne le chemin de la
        copie. Dédoublonne : même image → même copie. Dans PANDORA, la copie va
        DANS le projet (<projet>/data/Image IA/refs/) : elle voyage avec lui
        (disque externe…) ; en Studio autonome, dans studio_images/refs/."""
        import hashlib
        import shutil
        try:
            with open(src, "rb") as f:
                h = hashlib.md5(f.read()).hexdigest()[:16]
            ext = os.path.splitext(src)[1].lower() or ".png"
            if self._session_file:
                d = os.path.join(os.path.dirname(self._session_file), "refs")
                os.makedirs(d, exist_ok=True)
            else:
                d = cfg_mod.refs_dir()
            dest = os.path.join(d, h + ext)
            if not os.path.isfile(dest):
                shutil.copyfile(src, dest)
            return dest
        except Exception:
            return src  # repli : on garde le chemin d'origine

    def _persist_refs(self):
        """Mémorise les références courantes : dans le PROJET PANDORA ouvert
        (plus dans la config globale, sinon elles suivaient l'utilisateur d'un
        projet à l'autre) ; en Studio autonome, dans la config comme avant."""
        if self._session_file:
            self._autosave_session()
            return
        self.cfg["ref_paths"] = self._ref_paths
        cfg_mod.save_config(self.cfg)

    def _add_ref(self):
        cap = engines.ref_support(self._model.currentData()).get("max", 0)
        if cap <= 0 or len(self._ref_paths) >= cap:
            return
        files, _ = QFileDialog.getOpenFileNames(
            self, "Images de référence", "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)")
        self._add_ref_files(files)

    def _add_ref_files(self, files):
        """Ajoute des fichiers image en référence (dialogue OU glisser-déposer)."""
        cap = engines.ref_support(self._model.currentData()).get("max", 0)
        if cap <= 0:
            return
        for f in files:
            if not f or len(self._ref_paths) >= cap:
                continue
            dest = self._store_ref(f)  # copie persistante
            if dest not in self._ref_paths:
                self._ref_paths.append(dest)
        self._refresh_refs()
        self._persist_refs()

    def _refresh_refs(self):
        if not hasattr(self, "_refs_row"):
            return
        while self._refs_row.count() > 1:  # garde le stretch final
            item = self._refs_row.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for path in self._ref_paths:
            tile = self._thumb_tile(path, self._remove_ref)
            self._refs_row.insertWidget(self._refs_row.count() - 1, tile)
        # Tuile « + » si le moteur accepte encore des références
        cap = engines.ref_support(self._model.currentData()).get("max", 0)
        if 0 < cap and len(self._ref_paths) < cap:
            add = self._add_tile(self._add_ref, "Ajouter une image de référence")
            self._refs_row.insertWidget(self._refs_row.count() - 1, add)

    def _remove_ref(self, path):
        if path in self._ref_paths:
            self._ref_paths.remove(path)
            self._refresh_refs()
            self._persist_refs()

    # ── Génération image ─────────────────────────────────────────────────────
    def _prompt_or_warn(self):
        """Retourne le prompt saisi, ou None (avec message) s'il est vide."""
        prompt = self._prompt.toPlainText().strip()
        if not prompt:
            QMessageBox.information(
                self, "Studio Images",
                "Le prompt est vide. Écris-le ou clique « ✨ Générer le prompt ».")
            return None
        return prompt

    def _generate(self):
        prompt = self._prompt_or_warn()
        if prompt:
            sup = engines.ref_support(self._model.currentData())
            if sup.get("style_only") and not any(os.path.isfile(p) for p in self._ref_paths):
                QMessageBox.information(self, "Studio Images", _tr(sup["missing"]))
                return
            self._launch_image_worker(prompt, count=self._count.value(),
                                      busy_msg="Génération…")

    def _generate_all_engines(self):
        """Génère UNE image par moteur SÉLECTIONNÉ (multi-choix).

        Le même prompt est envoyé à chaque moteur coché, à la suite (file d'attente),
        et le nom du moteur termine le nom de chaque fichier produit."""
        prompt = self._prompt_or_warn()
        if not prompt:
            return
        keys = self._choose_engines(self._multi_engine_preselection())
        if not keys:
            return
        # La sélection validée devient celle de la prochaine fois, dans tout
        # projet et après relance (demande Matthieu 26/09/2026).
        cfg_mod.save_multi_engines(keys)
        # ×N images PAR moteur (compteur à côté du bouton, 2026-07-23) : chaque
        # clé est répétée N fois dans la file.
        n = self._count_all.value() if hasattr(self, "_count_all") else 1
        run_keys = [k for k in keys for _ in range(n)]
        self._launch_image_worker(
            prompt, engine_keys=run_keys,
            busy_msg=f"Génération sur {len(keys)} moteur(s)"
                     + (f" × {n}" if n > 1 else "") + "…")

    @staticmethod
    def _multi_engine_preselection() -> list:
        """Moteurs cochés d'office : la DERNIÈRE sélection validée (mémorisée hors
        projet), réduite aux moteurs qui existent encore — un gabarit ComfyUI ou
        un moteur retiré du catalogue disparaît sans bruit. À défaut : un moteur
        par famille, comme avant."""
        saved = [k for k in cfg_mod.load_multi_engines() if k in engines.ENGINES]
        return saved or engines.sweep_engines()

    def _choose_engines(self, preselected):
        """Fenêtre de SÉLECTION MULTIPLE des moteurs de génération. Retourne la liste
        des clés cochées (ordre du catalogue) ou None si annulé. `preselected` = clés
        cochées au départ (la dernière sélection validée, sinon un moteur par famille)."""
        pre = set(preselected or [])
        dlg = QDialog(self)
        dlg.setWindowTitle("Générer avec plusieurs moteurs")
        dlg.setMinimumWidth(470)
        dlg.setStyleSheet(f"QDialog{{background:{CP['bg1']};}}")
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(20, 18, 20, 16)
        lay.setSpacing(10)

        title = QLabel("Choisis les moteurs de génération")
        title.setStyleSheet(
            f"color:{CP['text_primary']};font-size:13px;font-weight:700;background:transparent;")
        lay.addWidget(title)
        help_lbl = QLabel(
            "Une image est générée par moteur coché, à la suite. Le nom du moteur "
            "termine chaque fichier. ⚠ Chaque moteur est facturé séparément. "
            "Ta sélection est gardée pour la prochaine fois, dans tous les projets.")
        help_lbl.setWordWrap(True)
        help_lbl.setStyleSheet(f"color:{CP['text_dim']};font-size:10px;background:transparent;")
        lay.addWidget(help_lbl)

        _mini = (f"QPushButton{{background:transparent;color:{CP['text_secondary']};"
                 f"border:1px solid {CP['border_bright']};border-radius:6px;"
                 f"font-size:10px;padding:3px 10px;}}"
                 f"QPushButton:hover{{color:{CP['text_primary']};border-color:{CP['accent']};}}")
        quick = QHBoxLayout()
        b_all  = QPushButton("Tout");  b_none = QPushButton("Aucun")
        b_fam  = QPushButton("Un par famille")
        for _b in (b_all, b_none, b_fam):
            _b.setStyleSheet(_mini)
            _b.setCursor(Qt.CursorShape.PointingHandCursor)
        quick.addWidget(b_all); quick.addWidget(b_none); quick.addWidget(b_fam)
        quick.addStretch(1)
        lay.addLayout(quick)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFixedHeight(300)
        scroll.setStyleSheet(f"QScrollArea{{background:{CP['bg2']};border:1px solid {CP['border']};"
                             f"border-radius:8px;}}")
        inner = QWidget()
        inner.setStyleSheet("background:transparent;")
        il = QVBoxLayout(inner)
        il.setContentsMargins(10, 8, 10, 8)
        il.setSpacing(5)
        _cb_ss = (f"QCheckBox{{color:{CP['text_primary']};font-size:11px;background:transparent;spacing:8px;}}"
                  f"QCheckBox::indicator{{width:15px;height:15px;border:1px solid {CP['border_bright']};"
                  f"border-radius:4px;background:{CP['bg0']};}}"
                  f"QCheckBox::indicator:checked{{background:{CP['accent']};border-color:{CP['accent']};}}")
        boxes = {}
        # Dans PANDORA, les gabarits ComfyUI tiennent sur UNE ligne : une case
        # « ComfyUI » et son menu « Gabarit » (ui/comfy_choice) — il y avait une
        # case par gabarit, 101. Le Studio autonome garde une case par moteur.
        try:
            from ui.comfy_choice import template_combo as _tpl_combo
        except ImportError:
            _tpl_combo = None
        comfy_keys = ([k for k in engines.ENGINES if str(k).startswith("comfy:")]
                      if _tpl_combo is not None else [])
        comfy_cb = comfy_tpl = None
        for k in engines.ENGINES:
            if k in comfy_keys:
                if comfy_cb is None:
                    _crow = QWidget()
                    _crow.setStyleSheet("background:transparent;")
                    _crl = QHBoxLayout(_crow)
                    _crl.setContentsMargins(0, 0, 0, 0)
                    _crl.setSpacing(8)
                    _pre_c = next((c for c in comfy_keys if c in pre), "")
                    comfy_cb = QCheckBox("ComfyUI · gabarit")
                    comfy_cb.setChecked(bool(_pre_c))
                    comfy_cb.setStyleSheet(_cb_ss)
                    comfy_cb.setCursor(Qt.CursorShape.PointingHandCursor)
                    comfy_tpl = _tpl_combo(
                        "image", [(c, engines.label_for(c)) for c in comfy_keys], _pre_c)
                    _crl.addWidget(comfy_cb)
                    _crl.addWidget(comfy_tpl, 1)
                    il.addWidget(_crow)
                continue
            # « & » nu = raccourci clavier Qt : « TEXTE & logos » s'affichait
            # « TEXTE _logos » (vu au rendu du 26/09/2026) → doublé.
            cb = QCheckBox(engines.label_for(k).replace("&", "&&"))
            cb.setChecked(k in pre)
            cb.setStyleSheet(_cb_ss)
            cb.setCursor(Qt.CursorShape.PointingHandCursor)
            il.addWidget(cb)
            boxes[k] = cb
        il.addStretch(1)
        scroll.setWidget(inner)
        lay.addWidget(scroll)

        count_lbl = QLabel("")
        count_lbl.setStyleSheet(f"color:{CP['text_dim']};font-size:10px;background:transparent;")
        lay.addWidget(count_lbl)

        row = QHBoxLayout()
        row.addStretch(1)
        cancel = QPushButton("Annuler")
        cancel.setStyleSheet(_mini)
        cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel.clicked.connect(dlg.reject)
        gen_btn = QPushButton("✦  Générer")
        gen_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        gen_btn.setStyleSheet(
            f"QPushButton{{background:{CP['accent']};color:#07080f;border:none;border-radius:8px;"
            f"font-size:11px;font-weight:700;padding:6px 20px;}}"
            f"QPushButton:hover{{background:#6eded6;}}"
            f"QPushButton:disabled{{background:{CP['bg3']};color:{CP['text_dim']};}}")
        gen_btn.clicked.connect(dlg.accept)
        row.addWidget(cancel); row.addWidget(gen_btn)
        lay.addLayout(row)

        def _upd():
            n = sum(1 for cb in boxes.values() if cb.isChecked())
            n += 1 if comfy_cb is not None and comfy_cb.isChecked() else 0
            count_lbl.setText(f"{n} moteur(s) sélectionné(s)")
            gen_btn.setEnabled(n > 0)
        for cb in boxes.values():
            cb.toggled.connect(_upd)

        def _set_all(on: bool):
            for cb in boxes.values():
                cb.setChecked(on)
            if comfy_cb is not None:
                comfy_cb.setChecked(on)

        def _one_per_family():
            sweep = set(engines.sweep_engines())
            for k, cb in boxes.items():
                cb.setChecked(k in sweep)
            if comfy_cb is not None:
                picked = next((c for c in comfy_keys if c in sweep), "")
                comfy_cb.setChecked(bool(picked))
                if picked and comfy_tpl.findData(picked) >= 0:
                    comfy_tpl.setCurrentIndex(comfy_tpl.findData(picked))
        if comfy_cb is not None:
            comfy_cb.toggled.connect(_upd)
        b_all.clicked.connect(lambda: _set_all(True))
        b_none.clicked.connect(lambda: _set_all(False))
        b_fam.clicked.connect(_one_per_family)
        _upd()
        # Dans PANDORA, le dialogue suit la langue de l'interface (le Studio
        # autonome n'a pas core : il reste en français).
        try:
            from core.i18n import retranslate_widget
            retranslate_widget(dlg)
        except Exception:
            pass

        if dlg.exec() != QDialog.DialogCode.Accepted:
            return None
        chosen = []
        for k in engines.ENGINES:
            if k in comfy_keys:
                # La case ComfyUI vaut UN moteur : le gabarit choisi, à la place
                # du premier gabarit dans l'ordre du catalogue.
                if k == comfy_keys[0] and comfy_cb is not None and comfy_cb.isChecked():
                    chosen.append(comfy_tpl.currentData() or k)
                continue
            if boxes[k].isChecked():
                chosen.append(k)
        return chosen

    def _launch_image_worker(self, prompt, count=1, engine_keys=None,
                             busy_msg="Génération…"):
        """Lance la file de génération (lot d'un moteur, ou balayage multi-moteurs)."""
        self._persist_cfg()
        target = self._target_size()
        out_dir = projects.project_dir(self._project_id) if self._project_id \
            else self.cfg.get("output_dir", "")

        self._set_busy(True, busy_msg)
        self._park_worker(self._img_worker)   # jamais écraser un thread vivant
        self._img_worker = ImageWorker(
            fal_key=self.cfg.get("fal_key", ""),
            engine_key=self._model.currentData(),
            prompt=prompt,
            resolution=self._res_value(),
            ref_paths=self._ref_paths,
            out_dir=out_dir,
            target_size=target,
            count=count,
            engine_keys=engine_keys,
        )
        self._img_worker.progress.connect(self._on_img_progress)
        self._img_worker.done.connect(self._on_img_done)
        self._img_worker.failed.connect(self._on_img_error)
        self._img_worker.start()

    # ── Outpaint FLUX.2 (2026-07-23) ─────────────────────────────────────────

    _OUTPAINT_RATIOS = [
        ("21:9 (ultra-large)", 21 / 9), ("2.39:1 (Scope)", 2.39),
        ("16:9", 16 / 9), ("4:3", 4 / 3), ("1:1 (carré)", 1.0),
        ("4:5 (portrait)", 4 / 5), ("9:16 (vertical)", 9 / 16),
    ]

    def _on_outpaint(self):
        """Étend l'image AFFICHÉE vers un ratio cible : les marges nécessaires
        (centrées) sont calculées ici, l'IA remplit le nouveau canvas."""
        path = self._current_path
        if not path or not os.path.isfile(path):
            return
        from PyQt6.QtGui import QImageReader
        reader = QImageReader(path)
        size = reader.size()
        if not size.isValid():
            QMessageBox.warning(self, "Outpaint", "Impossible de lire l'image affichée.")
            return
        w, h = size.width(), size.height()

        dlg = QDialog(self)
        dlg.setWindowTitle("Étendre l'image (Outpaint)")
        dlg.setStyleSheet(f"QDialog{{background:{CP['bg1']};}}")
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(20, 18, 20, 16)
        lay.setSpacing(10)
        lbl = QLabel(f"Image actuelle : {w} × {h} px.\nChoisis le format cible — "
                     "l'IA prolonge l'image dans les marges ajoutées (centrées).")
        lbl.setWordWrap(True)
        lay.addWidget(lbl)
        combo = DownComboBox()
        for name, ratio in self._OUTPAINT_RATIOS:
            combo.addItem(name, ratio)
        lay.addWidget(combo)
        row = QHBoxLayout()
        ok = QPushButton("⤢  Étendre")
        cancel = QPushButton("Annuler")
        cancel.setObjectName("secondary")
        ok.clicked.connect(dlg.accept)
        cancel.clicked.connect(dlg.reject)
        row.addWidget(cancel)
        row.addWidget(ok, 1)
        lay.addLayout(row)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return

        target = float(combo.currentData())
        cur = w / h
        expands = {}
        if abs(target - cur) < 0.01:
            QMessageBox.information(self, "Outpaint",
                                    "L'image est déjà à ce format.")
            return
        if target > cur:      # élargir : marges gauche/droite
            delta = int(round(h * target)) - w
            expands = {"expand_left": delta // 2, "expand_right": delta - delta // 2}
        else:                 # rehausser : marges haut/bas
            delta = int(round(w / target)) - h
            expands = {"expand_top": delta // 2, "expand_bottom": delta - delta // 2}

        from imagegen import OutpaintWorker
        out_dir = projects.project_dir(self._project_id) if self._project_id \
            else self.cfg.get("output_dir", "")
        self._set_busy(True, "Outpaint FLUX.2…")
        self._park_worker(self._img_worker)
        self._img_worker = OutpaintWorker(
            fal_key=self.cfg.get("fal_key", ""),
            image_path=path, expands=expands, out_dir=out_dir)
        self._img_worker.progress.connect(self._on_img_progress)
        self._img_worker.done.connect(self._on_img_done)
        self._img_worker.failed.connect(self._on_img_error)
        self._img_worker.start()

    def _on_img_progress(self, pct, msg):
        self._progress.setValue(pct)
        self._status.setText(msg)

    def _on_img_done(self, paths):
        self._gen_btn.setEnabled(True)
        self._progress.setValue(100)
        if not paths:
            self._set_busy(False, "Aucune image générée.")
            return
        n = len(paths)
        msg = ("Image prête — « 💬 Analyser avec Claude » pour en discuter."
               if n == 1 else
               f"{n} images — clique une miniature pour l'agrandir, puis « 💬 Analyser ».")
        self._set_busy(False, msg)
        for p in paths:
            self._add_history(p)
        # Affiche la première ; _show_preview met aussi à jour current + file en attente
        self._show_preview(paths[0])
        self._discuss_btn.setEnabled(True)
        self._autosave()

    def _on_img_error(self, msg):
        self._set_busy(False, "")
        self._gen_btn.setEnabled(True)
        self._progress.setValue(0)
        QMessageBox.critical(self, "Erreur de génération", msg)

    _PREVIEW_PLACEHOLDER = "🖼\n\nEn attente d'aperçu"
    _PREVIEW_EMPTY_SIZE  = (340, 150)   # petit cadre tant qu'aucune image
    _PREVIEW_MAX_W       = 660          # plafond d'affichage de l'image générée
    _PREVIEW_MAX_H       = 600

    def _clear_preview(self):
        """Aucune image → l'aperçu DISPARAÎT (plus de rectangle placeholder,
        demande Matthieu 2026-07-23)."""
        self._preview.setPixmap(QPixmap())
        self._preview.setText("")
        self._preview.setVisible(False)

    def _show_preview(self, path):
        # L'image affichée devient celle jointe au prochain message Claude
        self._current_path = path
        self._pending_images = [path]
        self._discuss_btn.setEnabled(True)
        if hasattr(self, "_outpaint_btn"):
            self._outpaint_btn.setEnabled(not path.lower().endswith(".svg"))
        self._preview.setVisible(True)
        pm = self._load_pixmap(path)
        if pm is None or pm.isNull():
            self._preview.setPixmap(QPixmap())
            self._preview.setText("🅥  Logo vectoriel SVG généré\n\nOuvre-le via 📁 Dossier de destination")
            self._preview.setFixedSize(*self._PREVIEW_EMPTY_SIZE)
            return
        # Affiche à la taille réelle de l'image, plafonnée à la zone max (on ne
        # sur-agrandit jamais une petite image). La zone épouse EXACTEMENT l'image
        # affichée → aucune bande noire autour.
        bound_w = min(pm.width(), self._PREVIEW_MAX_W)
        bound_h = min(pm.height(), self._PREVIEW_MAX_H)
        disp = pm.scaled(bound_w, bound_h,
                         Qt.AspectRatioMode.KeepAspectRatio,
                         Qt.TransformationMode.SmoothTransformation)
        self._preview.setText("")
        self._preview.setPixmap(disp)
        self._preview.setFixedSize(disp.size())

    def _load_pixmap(self, path):
        """Charge un QPixmap (rasterise les SVG via QtSvg si disponible)."""
        if path.lower().endswith(".svg"):
            try:
                from PyQt6.QtSvg import QSvgRenderer
                from PyQt6.QtGui import QImage, QPainter
                renderer = QSvgRenderer(path)
                if not renderer.isValid():
                    return None
                img = QImage(800, 800, QImage.Format.Format_ARGB32)
                img.fill(Qt.GlobalColor.transparent)
                p = QPainter(img)
                renderer.render(p)
                p.end()
                return QPixmap.fromImage(img)
            except Exception:
                return None
        return QPixmap(path)

    def _thumb_pixmap(self, path, px):
        """Charge une VIGNETTE sans décoder l'image en pleine résolution.

        QPixmap(path) décode toute l'image sur le thread principal : une photo de
        téléphone (~12 Mpx) rien que pour afficher 56 px fige l'interface à chaque
        pièce jointe et à chaque bulle du chat. QImageReader.setScaledSize décode
        directement à la taille utile. Repli sur _load_pixmap si la lecture échoue
        (SVG, format exotique) — l'aperçu principal, lui, reste en pleine résolution."""
        if path.lower().endswith(".svg"):
            return self._load_pixmap(path)
        try:
            reader = QImageReader(path)
            reader.setAutoTransform(True)          # respecte l'orientation EXIF
            size = reader.size()
            if size.isValid() and size.width() > 0 and size.height() > 0:
                # « cover » : la plus PETITE dimension atteint px (les appels
                # scaled() en aval utilisent KeepAspectRatioByExpanding)
                scale = max(px / size.width(), px / size.height())
                if scale < 1.0:
                    reader.setScaledSize(QSize(max(1, round(size.width() * scale)),
                                               max(1, round(size.height() * scale))))
            img = reader.read()
            if img.isNull():
                return self._load_pixmap(path)
            return QPixmap.fromImage(img)
        except Exception:
            return self._load_pixmap(path)

    def _add_history(self, path):
        thumb = QLabel()
        pm = self._thumb_pixmap(path, 110)
        if pm is not None and not pm.isNull():
            thumb.setPixmap(pm.scaled(110, 62, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                      Qt.TransformationMode.SmoothTransformation))
        else:
            thumb.setText("SVG")
            thumb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        thumb.setFixedSize(110, 62)
        thumb.setStyleSheet(f"border: 1px solid {CP['border_bright']}; border-radius: 4px;")
        thumb.setCursor(Qt.CursorShape.PointingHandCursor)
        thumb.mousePressEvent = lambda e, p=path: self._show_preview(p)
        self._hist_row.insertWidget(self._hist_row.count() - 1, thumb)

    # ── Accès au fichier ─────────────────────────────────────────────────────
    def _open_dir(self):
        # Ouvre l'explorateur avec l'image générée sélectionnée si possible
        if self._current_path and os.path.isfile(self._current_path):
            try:
                import subprocess
                subprocess.Popen(["explorer", "/select,", os.path.normpath(self._current_path)])
                return
            except Exception:
                pass
        d = projects.project_dir(self._project_id) if self._project_id \
            else self.cfg.get("output_dir", "")
        os.makedirs(d, exist_ok=True)
        try:
            os.startfile(d)  # Windows
        except Exception:
            QMessageBox.information(self, "Dossier", d)

    # ── Divers ───────────────────────────────────────────────────────────────
    def _on_worker_error(self, msg):
        self._set_busy(False, "")
        QMessageBox.critical(self, "Erreur", msg)

    def _set_busy(self, busy, msg):
        # Barre de chargement GAUCHE (fenêtre Image IA) : réservée à la GÉNÉRATION
        # du prompt et de l'image — PAS à la discussion (qui a son propre indicateur
        # dans le chat, voir _set_chat_busy).
        self._status.setText(msg)
        self._progress.setVisible(busy)
        self._cancel_btn.setVisible(busy)
        self._gen_btn.setEnabled(not busy)
        if hasattr(self, "_gen_all_btn"):
            self._gen_all_btn.setEnabled(not busy)
        if busy:
            self._progress.setRange(0, 0)  # indéterminé
        else:
            self._progress.setRange(0, 100)

    def _set_chat_busy(self, busy, msg=""):
        """Indicateur de chargement DANS le chat (« Claude réfléchit »)."""
        self._chat_status.setText(msg)
        self._chat_busy.setVisible(busy)

    # ── Cycle de vie des workers (anti-segfault) ─────────────────────────────
    @staticmethod
    def _is_running(w) -> bool:
        try:
            return w is not None and w.isRunning()
        except Exception:
            return False

    def _park_worker(self, w):
        """Parque un QThread encore actif AVANT de réassigner sa variable.

        Réassigner self._x_worker sans parquer l'ancien lâche sa DERNIÈRE
        référence Python : si le thread tourne encore, le GC détruit un QThread
        vivant → « QThread: Destroyed while thread is still running » → abort au
        niveau C, sans traceback (donc sans pandora_crash.log).
        JAMAIS QThread.terminate() : on coupe les signaux (résultat tardif
        ignoré), on demande l'interruption, et on garde la référence le temps que
        le thread se termine seul. Équivalent local de core.worker.abandon_thread,
        recopié ici car studio_images tourne aussi en autonome (sans core)."""
        if not self._is_running(w):
            return  # None ou déjà terminé : le GC peut le libérer sans risque
        if not hasattr(self, "_abandoned_workers"):
            self._abandoned_workers = []
        for action in (lambda: w.blockSignals(True), w.requestInterruption, w.quit):
            try:
                action()
            except Exception:
                pass
        self._abandoned_workers.append(w)
        # Libère ceux qui se sont réellement terminés depuis
        self._abandoned_workers[:] = [t for t in self._abandoned_workers
                                      if self._is_running(t)]

    def _park_all(self):
        """Parque les trois workers (annulation, fermeture de l'app).

        Branché sur QApplication.aboutToQuit : une exception non gérée dans un
        slot fait ABORT toute l'app — d'où le filet ci-dessous."""
        try:
            for w in (getattr(self, "_img_worker", None),
                      getattr(self, "_chat_worker", None),
                      getattr(self, "_synth_worker", None)):
                self._park_worker(w)
        except Exception:
            pass

    def _cancel_work(self):
        """Annule le travail en cours (génération image / discussion / synthèse)."""
        self._park_all()
        self._img_worker = self._chat_worker = self._synth_worker = None
        self._set_busy(False, "Travail annulé.")
        self._set_chat_busy(False)
        self._gen_btn.setEnabled(True)

    def _res_value(self) -> str:
        """Palier de résolution Nano Banana, dérivé de la taille saisie
        (Largeur × Hauteur). L'image finale est de toute façon redimensionnée à
        la taille exacte par imagegen — ce palier ne pilote que la génération."""
        w, h = self._target_size()
        m = max(int(w), int(h))
        if m <= 512:
            return "512x512"
        if m <= 1024:
            return "1K"
        if m <= 2048:
            return "2K"
        return "4K"

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if self._current_path:
            self._show_preview(self._current_path)


class StudioWindow(QMainWindow):
    """Coquille fenêtre pour l'app autonome — embarque StudioImagesPanel.

    L'implémentation vit dans StudioImagesPanel (partagée avec l'onglet
    « Image IA » de PANDORA). Cette fenêtre ne fait que l'héberger.
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Studio Images — PANDORA")
        self.resize(1320, 860)
        self.panel = StudioImagesPanel()
        self.setCentralWidget(self.panel)

    def closeEvent(self, e):
        # Fermer pendant une génération/discussion détruirait un QThread vivant.
        try:
            self.panel._park_all()
        except Exception:
            pass
        super().closeEvent(e)
