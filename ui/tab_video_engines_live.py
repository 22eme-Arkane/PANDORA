"""
ui/tab_video_engines.py — Onglet Génération Directe (sans storyboard).

Moteurs disponibles (endpoints et tarifs relus fiche par fiche sur fal.ai le
2026-09-24 — voir api/video_engines) :
  · Seedance 2.0 / Fast   — bytedance/seedance-2.0[/fast]/text-to-video       (~$0.30 / ~$0.24 /s)
  · Seedance 1.5 Pro, 2.0 Mini, LTX-2, LTX-2.3, Wan 2.7, Wan 3.0, Hailuo 2.3,
    MiniMax H3 (fal, local, ComfyUI), Gemini Omni Flash 1.0 / 1.1, Grok 1.0 / 1.5
  · Happy Horse 1.1 T2V/I2V — alibaba/happy-horse/v1.1/…                      ($0.14-0.18/s)
  · Kling O3 4K / Pro / Standard T2V+I2V — fal-ai/kling-video/o3/{4k,pro,standard}/…
  · Kling v3 Pro I2V/T2V  — fal-ai/kling-video/v3/pro/…                       ($0.112-0.168/s)
  · Kling v3 4K T2V       — fal-ai/kling-video/v3/4k/text-to-video            ($0.28-0.39/s)
  · PixVerse v6 T2V/I2V   — fal-ai/pixverse/v6/{text,image}-to-video          ($0.025-0.115/s)
  · Veo 3.1 Pro/Fast/Lite T2V+I2V — fal-ai/veo3.1[/fast|/lite][/image-to-video] ($0.03-0.60/s)
  · Sora 2 / Sora 2 Pro T2V+I2V — fal-ai/sora-2/{text,image}-to-video[/pro]   ($0.10 / $0.30-0.70 /s)

⚠ Liste _ENGINES et liste _forms alignées PAR INDEX : tout ajout se fait aux
DEUX endroits, dans le même ordre.
"""

import os
from PyQt6.QtWidgets import (
    QScrollArea, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTextEdit, QComboBox, QSlider, QCheckBox,
    QProgressBar, QFileDialog, QFrame, QStackedWidget,
)
from PyQt6.QtCore import Qt, pyqtSignal
from core.i18n import translate
from PyQt6.QtGui import QPixmap
from ui.styles import C
from ui.widgets import HelpBlock, show_api_error
from ui.icons import claude_icon_pixmap, install_hover_icon
from api.enhance import EnhanceWorker


# ── Helpers ────────────────────────────────────────────────────────────────────

def _section(text: str) -> QLabel:
    lbl = QLabel(text.upper())
    lbl.setStyleSheet(
        f"color:{C['accent']};font-size:9px;font-weight:700;"
        f"letter-spacing:3px;font-family:'Consolas',monospace;background:transparent;"
    )
    return lbl


def _divider() -> QWidget:
    d = QWidget()
    d.setFixedHeight(1)
    d.setStyleSheet(f"background:{C['border']};")
    return d


def _combo_style() -> str:
    return (
        f"QComboBox{{background:{C['bg3']};border:1px solid {C['border']};"
        f"border-radius:6px;color:{C['text_primary']};font-size:12px;padding:5px 10px;}}"
        f"QComboBox:hover{{border-color:{C['accent_dim']};}}"
        f"QComboBox::drop-down{{border:none;width:22px;}}"
        f"QComboBox QAbstractItemView{{background:{C['bg3']};color:{C['text_primary']};"
        f"border:1px solid {C['border']};selection-background-color:{C['accent_dim']};}}"
    )


def _slider_style() -> str:
    return (
        f"QSlider::groove:horizontal{{height:4px;background:{C['bg3']};border-radius:2px;}}"
        f"QSlider::handle:horizontal{{width:14px;height:14px;"
        f"background:{C['accent']};border-radius:7px;margin:-5px 0;}}"
        f"QSlider::sub-page:horizontal{{background:{C['accent_dim']};border-radius:2px;}}"
    )


def _prompt_style() -> str:
    return (
        f"QTextEdit{{background:{C['bg3']};border:1px solid {C['border']};"
        f"border-radius:8px;color:{C['text_primary']};"
        f"font-size:12px;padding:10px 12px;}}"
        f"QTextEdit:focus{{border-color:{C['accent_dim']};}}"
    )


def _btn_accent_style() -> str:
    return (
        f"QPushButton{{background:{C['accent']};color:#07080f;border:none;"
        f"border-radius:8px;font-size:13px;font-weight:700;padding:0 20px;}}"
        f"QPushButton:hover{{background:#6eded6;}}"
        f"QPushButton:pressed{{background:{C['accent_dim']};color:#fff;}}"
        f"QPushButton:disabled{{background:{C['bg3']};color:{C['text_dim']};}}"
    )


def _btn_ghost_style() -> str:
    return (
        f"QPushButton{{background:transparent;color:{C['text_secondary']};"
        f"border:1px solid {C['border']};border-radius:7px;"
        f"font-size:11px;font-weight:700;padding:0 14px;}}"
        f"QPushButton:hover{{background:{C['bg3']};color:{C['text_primary']};"
        f"border-color:{C['border_bright']};}}"
        f"QPushButton:pressed{{background:{C['bg3']};}}"
    )


# ── Image picker mini-widget ───────────────────────────────────────────────────

class _ImagePicker(QWidget):
    """Bouton de sélection d'image + preview 100×60."""
    path_changed = pyqtSignal(str)

    def __init__(self, label: str = "Image de départ"):
        super().__init__()
        self.setStyleSheet("background:transparent;")
        self._path = ""

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        top = QHBoxLayout()
        top.setSpacing(8)
        lbl = QLabel(label)
        lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        top.addWidget(lbl)
        top.addStretch()
        self._path_lbl = QLabel("Aucune")
        self._path_lbl.setStyleSheet(
            f"color:{C['text_dim']};font-size:11px;"
            f"font-family:'Consolas',monospace;background:transparent;"
        )
        top.addWidget(self._path_lbl)
        lay.addLayout(top)

        row = QHBoxLayout()
        row.setSpacing(10)
        self._thumb = QLabel()
        self._thumb.setFixedSize(80, 50)
        self._thumb.setStyleSheet(
            f"background:{C['bg3']};border:1px solid {C['border']};border-radius:6px;"
        )
        self._thumb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._thumb.setText("—")
        row.addWidget(self._thumb)

        btn = QPushButton("Choisir…")
        btn.setFixedHeight(32)
        btn.setStyleSheet(_btn_ghost_style())
        btn.clicked.connect(self._pick)
        row.addWidget(btn)
        row.addStretch()
        lay.addLayout(row)

    def _pick(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choisir une image", "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)"
        )
        if path:
            self._path = path
            self._path_lbl.setText(os.path.basename(path))
            pix = QPixmap(path).scaled(
                80, 50,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            self._thumb.setPixmap(pix)
            self._thumb.setText("")
            self.path_changed.emit(path)

    def path(self) -> str:
        return self._path

    def clear(self):
        self._path = ""
        self._path_lbl.setText("Aucune")
        self._thumb.setText("—")
        self._thumb.setPixmap(QPixmap())


# ── Carré de référence visuelle « + » (style PANDORA, réutilisable) ─────────────

class _RefSquare(QWidget):
    """Carré 60×60 — '+' vide ou miniature de l'image chargée, avec bouton × pour retirer."""
    picked  = pyqtSignal(str)
    cleared = pyqtSignal()

    _SZ = 60

    def __init__(self, tooltip: str = "Ajouter une image de référence", parent=None):
        super().__init__(parent)
        self.setFixedSize(self._SZ, self._SZ)
        self._path = ""

        self._btn_pick = QPushButton("+", self)
        self._btn_pick.setFixedSize(self._SZ, self._SZ)
        self._btn_pick.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_pick.setToolTip(tooltip)
        self._btn_pick.setStyleSheet(
            f"QPushButton{{background:transparent;color:{C['text_dim']};"
            f"border:1px dashed {C['border_bright']};border-radius:8px;"
            f"font-size:24px;font-weight:300;padding:0;}}"
            f"QPushButton:hover{{color:{C['accent']};border-color:{C['accent']};"
            f"background:rgba(124,107,255,0.08);}}"
            f"QPushButton:pressed{{background:rgba(124,107,255,0.16);}}"
        )
        self._btn_pick.clicked.connect(self._on_pick)

        self._thumb = QLabel(self)
        self._thumb.setGeometry(0, 0, self._SZ, self._SZ)
        self._thumb.setScaledContents(True)
        self._thumb.setStyleSheet("border-radius:8px;")
        self._thumb.setVisible(False)

        self._btn_clear = QPushButton("×", self)
        self._btn_clear.setFixedSize(16, 16)
        self._btn_clear.move(self._SZ - 18, 2)
        self._btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_clear.setStyleSheet(
            f"QPushButton{{background:{C['bg2']};color:{C['text_dim']};"
            f"border:1px solid {C['border']};border-radius:3px;font-size:9px;padding:0;}}"
            f"QPushButton:hover{{color:{C['red']};border-color:{C['red']};background:{C['bg3']};}}"
        )
        self._btn_clear.setVisible(False)
        self._btn_clear.clicked.connect(self._on_clear)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self._btn_pick)

    def path(self) -> str:
        return self._path

    def set_path(self, path: str):
        if path and os.path.isfile(path):
            self._path = path
            pix = QPixmap(path).scaled(
                self._SZ, self._SZ,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            self._thumb.setPixmap(pix)
            self._thumb.setVisible(True)
            self._btn_pick.setVisible(False)
            self._btn_clear.setVisible(True)
        else:
            self._clear_state()

    def _clear_state(self):
        self._path = ""
        self._thumb.setVisible(False)
        self._btn_pick.setVisible(True)
        self._btn_clear.setVisible(False)

    def _on_pick(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choisir une image de référence", "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp);;Tous les fichiers (*)",
        )
        if path:
            self.set_path(path)
            self.picked.emit(path)

    def _on_clear(self):
        self._clear_state()
        self.cleared.emit()


# ── Sous-formulaires par moteur ────────────────────────────────────────────────

class _KlingI2VForm(QWidget):
    """Formulaire Kling I2V."""
    def __init__(self):
        super().__init__()
        self.setStyleSheet("background:transparent;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        self._img = _ImagePicker("Image de départ (requis)")
        lay.addWidget(self._img)

        self._img_end = _ImagePicker("Image de fin (optionnel)")
        lay.addWidget(self._img_end)

        self._prompt = QTextEdit()
        self._prompt.setPlaceholderText(
            "Décrivez le mouvement et l'action de la scène… (FR accepté, traduit auto)"
        )
        self._prompt.setMinimumHeight(80)
        self._prompt.setMaximumHeight(120)
        self._prompt.setStyleSheet(_prompt_style())
        lay.addWidget(self._prompt)

        neg_lbl = QLabel("Prompt négatif (optionnel) :")
        neg_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        lay.addWidget(neg_lbl)
        self._neg = QTextEdit()
        self._neg.setMaximumHeight(60)
        self._neg.setStyleSheet(_prompt_style())
        lay.addWidget(self._neg)

        # Durée + audio
        params_row = QHBoxLayout()
        params_row.setSpacing(16)

        dur_col = QVBoxLayout()
        dur_col.setSpacing(6)
        self._dur_lbl = QLabel("Durée : 5 s  (~$0.56)")
        self._dur_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        dur_col.addWidget(self._dur_lbl)
        self._dur_slider = QSlider(Qt.Orientation.Horizontal)
        self._dur_slider.setMinimum(3)
        self._dur_slider.setMaximum(15)
        self._dur_slider.setValue(5)
        self._dur_slider.setStyleSheet(_slider_style())
        self._dur_slider.valueChanged.connect(self._update_dur_label)
        dur_col.addWidget(self._dur_slider)
        dur_hints = QLabel("3 s                    8 s                   15 s")
        dur_hints.setStyleSheet(
            f"color:{C['text_dim']};font-size:9px;font-family:'Consolas',monospace;background:transparent;"
        )
        dur_col.addWidget(dur_hints)
        params_row.addLayout(dur_col, 2)

        audio_col = QVBoxLayout()
        audio_col.setSpacing(6)
        audio_lbl = QLabel("Audio :")
        audio_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        audio_col.addWidget(audio_lbl)
        self._audio_chk = QCheckBox("Générer l'audio (recommandé)")
        self._audio_chk.setChecked(True)
        self._audio_chk.setStyleSheet(f"color:{C['text_primary']};font-size:12px;background:transparent;")
        audio_col.addWidget(self._audio_chk)
        audio_col.addStretch()
        params_row.addLayout(audio_col, 1)

        lay.addLayout(params_row)

    def _update_dur_label(self, val: int):
        price = val * (0.168 if self._audio_chk.isChecked() else 0.112)
        self._dur_lbl.setText(f"Durée : {val} s  (~${price:.2f})")

    def get_params(self) -> dict | None:
        img = self._img.path()
        if not img:
            return None
        return {
            "mode":             "i2v",
            "image_url":        img,
            "end_image_url":    self._img_end.path(),
            "prompt":           self._prompt.toPlainText().strip(),
            "negative_prompt":  self._neg.toPlainText().strip(),
            "duration":         self._dur_slider.value(),
            "generate_audio":   self._audio_chk.isChecked(),
            "shot_type":        "customize",
        }

    def error(self) -> str:
        if not self._img.path():
            return "Image de départ requise pour Kling I2V."
        return ""


class _KlingT2VForm(QWidget):
    """Formulaire Kling T2V."""
    def __init__(self):
        super().__init__()
        self.setStyleSheet("background:transparent;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        self._prompt = QTextEdit()
        self._prompt.setPlaceholderText(
            "Décrivez la scène complète… (FR accepté, traduit automatiquement en anglais)"
        )
        self._prompt.setMinimumHeight(100)
        self._prompt.setMaximumHeight(160)
        self._prompt.setStyleSheet(_prompt_style())
        lay.addWidget(self._prompt)

        neg_lbl = QLabel("Prompt négatif (optionnel) :")
        neg_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        lay.addWidget(neg_lbl)
        self._neg = QTextEdit()
        self._neg.setMaximumHeight(60)
        self._neg.setStyleSheet(_prompt_style())
        lay.addWidget(self._neg)

        params_row = QHBoxLayout()
        params_row.setSpacing(16)

        dur_col = QVBoxLayout()
        dur_col.setSpacing(6)
        self._dur_lbl = QLabel("Durée : 5 s  (~$0.84)")
        self._dur_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        dur_col.addWidget(self._dur_lbl)
        self._dur_slider = QSlider(Qt.Orientation.Horizontal)
        self._dur_slider.setMinimum(3)
        self._dur_slider.setMaximum(15)
        self._dur_slider.setValue(5)
        self._dur_slider.setStyleSheet(_slider_style())
        self._dur_slider.valueChanged.connect(self._update_dur_label)
        dur_col.addWidget(self._dur_slider)
        params_row.addLayout(dur_col, 2)

        audio_col = QVBoxLayout()
        audio_col.setSpacing(6)
        audio_lbl = QLabel("Audio :")
        audio_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        audio_col.addWidget(audio_lbl)
        self._audio_chk = QCheckBox("Générer l'audio")
        self._audio_chk.setChecked(True)
        self._audio_chk.setStyleSheet(f"color:{C['text_primary']};font-size:12px;background:transparent;")
        audio_col.addWidget(self._audio_chk)
        audio_col.addStretch()
        params_row.addLayout(audio_col, 1)

        lay.addLayout(params_row)

    def _update_dur_label(self, val: int):
        price = val * (0.168 if self._audio_chk.isChecked() else 0.112)
        self._dur_lbl.setText(f"Durée : {val} s  (~${price:.2f})")

    def get_params(self) -> dict:
        return {
            "mode":            "t2v",
            "prompt":          self._prompt.toPlainText().strip(),
            "negative_prompt": self._neg.toPlainText().strip(),
            "duration":        self._dur_slider.value(),
            "generate_audio":  self._audio_chk.isChecked(),
            "shot_type":       "customize",
        }

    def error(self) -> str:
        if not self._prompt.toPlainText().strip():
            return "Le prompt est requis pour Kling T2V."
        return ""


class _PixVerseForm(QWidget):
    """Formulaire PixVerse v6 I2V (fiche fal 2026-09-24 — la v4.5 n'existe plus).
    Résolution 360p–1080p, durée 1–15 s, audio optionnel. Le cadre suit l'image."""
    _PRICE = {"360p": (0.025, 0.035), "540p": (0.035, 0.045),
              "720p": (0.045, 0.060), "1080p": (0.090, 0.115)}

    def __init__(self):
        super().__init__()
        self.setStyleSheet("background:transparent;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        self._img = _ImagePicker("Image de départ (requis)")
        lay.addWidget(self._img)

        self._prompt = QTextEdit()
        self._prompt.setPlaceholderText(
            "Décrivez le mouvement… (FR accepté)"
        )
        self._prompt.setMinimumHeight(80)
        self._prompt.setMaximumHeight(120)
        self._prompt.setStyleSheet(_prompt_style())
        lay.addWidget(self._prompt)

        params_row = QHBoxLayout()
        params_row.setSpacing(16)

        res_col = QVBoxLayout()
        res_col.setSpacing(6)
        res_lbl = QLabel("Résolution :")
        res_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        res_col.addWidget(res_lbl)
        self._res_combo = QComboBox()
        self._res_combo.setStyleSheet(_combo_style())
        self._res_combo.addItem("720p   (~$0.045-0.06/s)", "720p")
        self._res_combo.addItem("1080p  (~$0.09-0.115/s)", "1080p")
        self._res_combo.addItem("540p   (~$0.035-0.045/s)", "540p")
        self._res_combo.addItem("360p   (~$0.025-0.035/s)", "360p")
        self._res_combo.currentIndexChanged.connect(self._update_dur_label)
        res_col.addWidget(self._res_combo)
        res_col.addStretch()
        params_row.addLayout(res_col, 1)

        audio_col = QVBoxLayout()
        audio_col.setSpacing(6)
        audio_lbl = QLabel("Audio :")
        audio_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        audio_col.addWidget(audio_lbl)
        self._audio_chk = QCheckBox("Générer l'audio")
        self._audio_chk.setChecked(False)
        self._audio_chk.setStyleSheet(f"color:{C['text_primary']};font-size:12px;background:transparent;")
        self._audio_chk.toggled.connect(self._update_dur_label)
        audio_col.addWidget(self._audio_chk)
        audio_col.addStretch()
        params_row.addLayout(audio_col, 1)

        lay.addLayout(params_row)

        dur_col = QVBoxLayout()
        dur_col.setSpacing(6)
        self._dur_lbl = QLabel("Durée : 5 s  (~$0.23)")
        self._dur_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        dur_col.addWidget(self._dur_lbl)
        self._dur_slider = QSlider(Qt.Orientation.Horizontal)
        self._dur_slider.setMinimum(1)
        self._dur_slider.setMaximum(15)
        self._dur_slider.setValue(5)
        self._dur_slider.setStyleSheet(_slider_style())
        self._dur_slider.valueChanged.connect(self._update_dur_label)
        dur_col.addWidget(self._dur_slider)
        lay.addLayout(dur_col)
        lay.addStretch()

    def _update_dur_label(self, *_):
        val  = self._dur_slider.value()
        rate = self._PRICE.get(self._res_combo.currentData() or "720p", self._PRICE["720p"])
        rate = rate[1 if self._audio_chk.isChecked() else 0]
        self._dur_lbl.setText(f"Durée : {val} s  (~${val * rate:.2f})")

    def get_params(self) -> dict | None:
        img = self._img.path()
        if not img:
            return None
        # Chemin LOCAL → uploadé par le worker (ensure_image_urls), comme les
        # autres formulaires I2V de cet onglet.
        return {
            "mode":           "i2v",
            "image_path":     img,
            "prompt":         self._prompt.toPlainText().strip(),
            "duration":       self._dur_slider.value(),
            "resolution":     self._res_combo.currentData() or "720p",
            "generate_audio": self._audio_chk.isChecked(),
        }

    def error(self) -> str:
        if not self._img.path():
            return "Image requise pour PixVerse I2V."
        return ""


class _SeedanceT2VForm(QWidget):
    """Formulaire Seedance 2.0 / Fast T2V — interface directe sans storyboard."""
    def __init__(self, model_key: str = "seedance-2.0"):
        super().__init__()
        self._model_key = model_key
        self.setStyleSheet("background:transparent;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        self._prompt = QTextEdit()
        self._prompt.setPlaceholderText(
            "Décrivez librement la scène à générer…\n"
            "(FR accepté, traduit automatiquement en anglais)"
        )
        self._prompt.setMinimumHeight(100)
        self._prompt.setMaximumHeight(180)
        self._prompt.setStyleSheet(_prompt_style())
        lay.addWidget(self._prompt)

        params_row = QHBoxLayout()
        params_row.setSpacing(16)

        # Résolution
        res_col = QVBoxLayout()
        res_col.setSpacing(6)
        res_lbl = QLabel("Résolution :")
        res_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        res_col.addWidget(res_lbl)
        self._res_combo = QComboBox()
        self._res_combo.setStyleSheet(_combo_style())
        # ⚠ Ces libellés annonçaient « /5s » alors que la valeur est un prix à la
        # SECONDE (mêmes chiffres que partout ailleurs) : facteur 5 d'erreur à
        # l'affichage. Prix recopiés de core/pricing._PER_SECOND (fal.ai 2026-08-09).
        if "fast" in model_key.lower():
            self._res_combo.addItem("480p  (~$0.11/s)",  "480p")
            self._res_combo.addItem("720p  (~$0.24/s)",  "720p")
        else:
            self._res_combo.addItem("1080p  (~$0.68/s)", "1080p")
            self._res_combo.addItem("720p   (~$0.30/s)", "720p")
            self._res_combo.addItem("480p   (~$0.14/s)", "480p")
        res_col.addWidget(self._res_combo)
        params_row.addLayout(res_col, 1)

        # Ratio
        ratio_col = QVBoxLayout()
        ratio_col.setSpacing(6)
        ratio_lbl = QLabel("Format :")
        ratio_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        ratio_col.addWidget(ratio_lbl)
        self._ratio_combo = QComboBox()
        self._ratio_combo.setStyleSheet(_combo_style())
        for label, val in [("16:9 — Paysage", "16:9"), ("9:16 — Portrait", "9:16"), ("1:1 — Carré", "1:1")]:
            self._ratio_combo.addItem(label, val)
        ratio_col.addWidget(self._ratio_combo)
        params_row.addLayout(ratio_col, 1)

        lay.addLayout(params_row)

        # Durée
        dur_col = QVBoxLayout()
        dur_col.setSpacing(6)
        self._dur_lbl = QLabel("Durée : 5 s")
        self._dur_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        dur_col.addWidget(self._dur_lbl)
        self._dur_slider = QSlider(Qt.Orientation.Horizontal)
        self._dur_slider.setMinimum(4)
        self._dur_slider.setMaximum(15)
        self._dur_slider.setValue(5)
        self._dur_slider.setStyleSheet(_slider_style())
        self._dur_slider.valueChanged.connect(lambda v: self._dur_lbl.setText(f"Durée : {v} s"))
        dur_col.addWidget(self._dur_slider)
        lay.addLayout(dur_col)

    def get_params(self) -> dict:
        return {
            "mode":             "t2v",
            "model":            self._model_key,
            "prompt":           self._prompt.toPlainText().strip(),
            "duration":         str(self._dur_slider.value()),
            "resolution":       self._res_combo.currentData() or "720p",
            "aspect_ratio":     self._ratio_combo.currentData() or "16:9",
        }

    def error(self) -> str:
        if not self._prompt.toPlainText().strip():
            return "Le prompt est requis."
        return ""


class _Kling4KForm(QWidget):
    """Formulaire Kling v3 4K T2V."""
    def __init__(self):
        super().__init__()
        self.setStyleSheet("background:transparent;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        self._prompt = QTextEdit()
        self._prompt.setPlaceholderText(
            "Décrivez la scène complète… (FR accepté, traduit automatiquement en anglais)"
        )
        self._prompt.setMinimumHeight(100)
        self._prompt.setMaximumHeight(160)
        self._prompt.setStyleSheet(_prompt_style())
        lay.addWidget(self._prompt)

        neg_lbl = QLabel("Prompt négatif (optionnel) :")
        neg_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        lay.addWidget(neg_lbl)
        self._neg = QTextEdit()
        self._neg.setMaximumHeight(60)
        self._neg.setStyleSheet(_prompt_style())
        lay.addWidget(self._neg)

        params_row = QHBoxLayout()
        params_row.setSpacing(16)

        dur_col = QVBoxLayout()
        dur_col.setSpacing(6)
        self._dur_lbl = QLabel("Durée : 5 s  (~$1.40)")
        self._dur_lbl.setStyleSheet(
            f"color:{C['text_secondary']};font-size:12px;background:transparent;"
        )
        dur_col.addWidget(self._dur_lbl)
        self._dur_slider = QSlider(Qt.Orientation.Horizontal)
        self._dur_slider.setMinimum(3)
        self._dur_slider.setMaximum(15)
        self._dur_slider.setValue(5)
        self._dur_slider.setStyleSheet(_slider_style())
        self._dur_slider.valueChanged.connect(self._update_dur_label)
        dur_col.addWidget(self._dur_slider)
        params_row.addLayout(dur_col, 2)

        note_col = QVBoxLayout()
        note_col.setSpacing(4)
        note = QLabel("4K · Audio natif inclus")
        note.setStyleSheet(
            f"color:{C['accent']};font-size:11px;font-weight:700;background:transparent;"
        )
        note_col.addWidget(note)
        note2 = QLabel("$0.28–$0.39 / seconde")
        note2.setStyleSheet(
            f"color:{C['text_dim']};font-size:10px;"
            f"font-family:'Consolas',monospace;background:transparent;"
        )
        note_col.addWidget(note2)
        note_col.addStretch()
        params_row.addLayout(note_col, 1)

        lay.addLayout(params_row)

    def _update_dur_label(self, val: int):
        self._dur_lbl.setText(f"Durée : {val} s  (~${val * 0.28:.2f})")

    def get_params(self) -> dict:
        return {
            "mode":            "t2v",
            "variant":         "4k",
            "prompt":          self._prompt.toPlainText().strip(),
            "negative_prompt": self._neg.toPlainText().strip(),
            "duration":        self._dur_slider.value(),
            "generate_audio":  True,
            "shot_type":       "customize",
        }

    def error(self) -> str:
        if not self._prompt.toPlainText().strip():
            return "Le prompt est requis pour Kling v3 4K."
        return ""


# Veo 3.1 et Sora 2 : les formulaires figés (« 8 s · 1080p · ~1 $ la vidéo »,
# « 4 s · ~0,40 $ ») ont été REMPLACÉS le 24/09/2026 par _NewEngineForm — fal
# facture à la seconde selon résolution et audio, et accepte 4/6/8 s (Veo) ou
# 4 à 20 s (Sora). Voir _forms plus bas.


class _HappyHorseForm(QWidget):
    """Formulaire Happy Horse 1.0 — T2V ou I2V."""
    def __init__(self, mode: str = "t2v"):
        super().__init__()
        self._mode = mode
        self.setStyleSheet("background:transparent;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        if mode == "i2v":
            self._img = _ImagePicker("Image de départ (requis)")
            lay.addWidget(self._img)

        self._prompt = QTextEdit()
        self._prompt.setPlaceholderText(
            "Décrivez la scène… (FR accepté, traduit automatiquement en anglais)"
        )
        self._prompt.setMinimumHeight(90)
        self._prompt.setMaximumHeight(150)
        self._prompt.setStyleSheet(_prompt_style())
        lay.addWidget(self._prompt)

        params_row = QHBoxLayout()
        params_row.setSpacing(16)

        res_col = QVBoxLayout()
        res_col.setSpacing(6)
        res_lbl = QLabel("Résolution :")
        res_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        res_col.addWidget(res_lbl)
        self._res_combo = QComboBox()
        self._res_combo.setStyleSheet(_combo_style())
        self._res_combo.addItem("1080p  (~$0.28/s)", "1080p")
        self._res_combo.addItem("720p  (~$0.14/s)", "720p")
        self._res_combo.currentIndexChanged.connect(self._update_dur_label)
        res_col.addWidget(self._res_combo)
        params_row.addLayout(res_col, 1)

        ratio_col = QVBoxLayout()
        ratio_col.setSpacing(6)
        ratio_lbl = QLabel("Format :")
        ratio_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        ratio_col.addWidget(ratio_lbl)
        self._ratio_combo = QComboBox()
        self._ratio_combo.setStyleSheet(_combo_style())
        for lbl2, val in [("16:9 — Paysage", "16:9"), ("9:16 — Portrait", "9:16"), ("1:1 — Carré", "1:1")]:
            self._ratio_combo.addItem(lbl2, val)
        ratio_col.addWidget(self._ratio_combo)
        params_row.addLayout(ratio_col, 1)

        lay.addLayout(params_row)

        dur_col = QVBoxLayout()
        dur_col.setSpacing(6)
        self._dur_lbl = QLabel("Durée : 5 s  (~$0.70)")
        self._dur_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        dur_col.addWidget(self._dur_lbl)
        self._dur_slider = QSlider(Qt.Orientation.Horizontal)
        self._dur_slider.setMinimum(3)
        self._dur_slider.setMaximum(15)
        self._dur_slider.setValue(5)
        self._dur_slider.setStyleSheet(_slider_style())
        self._dur_slider.valueChanged.connect(self._update_dur_label)
        dur_col.addWidget(self._dur_slider)
        dur_hints = QLabel("3 s                    8 s                   15 s")
        dur_hints.setStyleSheet(
            f"color:{C['text_dim']};font-size:9px;font-family:'Consolas',monospace;background:transparent;"
        )
        dur_col.addWidget(dur_hints)
        lay.addLayout(dur_col)

    def _update_dur_label(self, *_):
        val  = self._dur_slider.value()
        rate = 0.28 if self._res_combo.currentData() == "1080p" else 0.14
        self._dur_lbl.setText(f"Durée : {val} s  (~${val * rate:.2f})")

    def get_params(self) -> dict | None:
        if self._mode == "i2v" and not self._img.path():
            return None
        p: dict = {
            "mode":         self._mode,
            "prompt":       self._prompt.toPlainText().strip(),
            "resolution":   self._res_combo.currentData() or "720p",
            "aspect_ratio": self._ratio_combo.currentData() or "16:9",
            "duration":     self._dur_slider.value(),
        }
        if self._mode == "i2v":
            p["image_url"] = self._img.path()
        return p

    def error(self) -> str:
        if not self._prompt.toPlainText().strip():
            return "Le prompt est requis pour Happy Horse."
        if self._mode == "i2v" and not self._img.path():
            return "Image de départ requise pour Happy Horse I2V."
        return ""


class _KlingO3Form(QWidget):
    """Formulaire Kling O3 4K — T2V ou I2V."""
    def __init__(self, mode: str = "t2v"):
        super().__init__()
        self._mode = mode
        self.setStyleSheet("background:transparent;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        # Badge 4K
        badge = QLabel("4K · ~$0.42/s · Audio optionnel")
        badge.setStyleSheet(
            f"color:{C['accent']};font-size:11px;font-weight:700;background:transparent;"
        )
        lay.addWidget(badge)

        if mode == "i2v":
            self._img = _ImagePicker("Image de départ (requis)")
            lay.addWidget(self._img)

        self._prompt = QTextEdit()
        self._prompt.setPlaceholderText(
            "Décrivez la scène… (FR accepté, traduit automatiquement en anglais)"
        )
        self._prompt.setMinimumHeight(90)
        self._prompt.setMaximumHeight(150)
        self._prompt.setStyleSheet(_prompt_style())
        lay.addWidget(self._prompt)

        params_row = QHBoxLayout()
        params_row.setSpacing(16)

        dur_col = QVBoxLayout()
        dur_col.setSpacing(6)
        self._dur_lbl = QLabel("Durée : 5 s  (~$2.10)")
        self._dur_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        dur_col.addWidget(self._dur_lbl)
        self._dur_slider = QSlider(Qt.Orientation.Horizontal)
        self._dur_slider.setMinimum(3)
        self._dur_slider.setMaximum(15)
        self._dur_slider.setValue(5)
        self._dur_slider.setStyleSheet(_slider_style())
        self._dur_slider.valueChanged.connect(self._update_dur_label)
        dur_col.addWidget(self._dur_slider)
        params_row.addLayout(dur_col, 2)

        audio_col = QVBoxLayout()
        audio_col.setSpacing(6)
        audio_lbl = QLabel("Audio :")
        audio_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        audio_col.addWidget(audio_lbl)
        self._audio_chk = QCheckBox("Générer l'audio")
        self._audio_chk.setChecked(False)
        self._audio_chk.setStyleSheet(f"color:{C['text_primary']};font-size:12px;background:transparent;")
        audio_col.addWidget(self._audio_chk)
        audio_col.addStretch()
        params_row.addLayout(audio_col, 1)

        lay.addLayout(params_row)

    def _update_dur_label(self, val: int):
        self._dur_lbl.setText(f"Durée : {val} s  (~${val * 0.42:.2f})")

    def get_params(self) -> dict | None:
        if self._mode == "i2v" and not self._img.path():
            return None
        p: dict = {
            "mode":           self._mode,
            "prompt":         self._prompt.toPlainText().strip(),
            "duration":       self._dur_slider.value(),
            "generate_audio": self._audio_chk.isChecked(),
        }
        if self._mode == "i2v":
            p["image_url"] = self._img.path()
        return p

    def error(self) -> str:
        if not self._prompt.toPlainText().strip():
            return "Le prompt est requis pour Kling O3 4K."
        if self._mode == "i2v" and not self._img.path():
            return "Image de départ requise pour Kling O3 I2V."
        return ""


class _PixVerseV6Form(QWidget):
    """Formulaire PixVerse v6 T2V."""
    _PRICE = {"360p": 0.025, "540p": 0.05, "720p": 0.075, "1080p": 0.115}

    def __init__(self):
        super().__init__()
        self.setStyleSheet("background:transparent;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        self._prompt = QTextEdit()
        self._prompt.setPlaceholderText(
            "Décrivez la scène… (FR accepté, traduit automatiquement en anglais)"
        )
        self._prompt.setMinimumHeight(90)
        self._prompt.setMaximumHeight(150)
        self._prompt.setStyleSheet(_prompt_style())
        lay.addWidget(self._prompt)

        params_row = QHBoxLayout()
        params_row.setSpacing(16)

        res_col = QVBoxLayout()
        res_col.setSpacing(6)
        res_lbl = QLabel("Résolution :")
        res_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        res_col.addWidget(res_lbl)
        self._res_combo = QComboBox()
        self._res_combo.setStyleSheet(_combo_style())
        self._res_combo.addItem("1080p  (~$0.115/s)", "1080p")
        self._res_combo.addItem("720p   (~$0.075/s)", "720p")
        self._res_combo.addItem("540p   (~$0.050/s)", "540p")
        self._res_combo.addItem("360p   (~$0.025/s)", "360p")
        self._res_combo.currentIndexChanged.connect(self._update_dur_label)
        res_col.addWidget(self._res_combo)
        params_row.addLayout(res_col, 1)

        ratio_col = QVBoxLayout()
        ratio_col.setSpacing(6)
        ratio_lbl = QLabel("Format :")
        ratio_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        ratio_col.addWidget(ratio_lbl)
        self._ratio_combo = QComboBox()
        self._ratio_combo.setStyleSheet(_combo_style())
        for lbl2, val in [("16:9 — Paysage", "16:9"), ("9:16 — Portrait", "9:16"), ("1:1 — Carré", "1:1")]:
            self._ratio_combo.addItem(lbl2, val)
        ratio_col.addWidget(self._ratio_combo)
        params_row.addLayout(ratio_col, 1)

        lay.addLayout(params_row)

        dur_row = QHBoxLayout()
        dur_row.setSpacing(16)

        dur_col = QVBoxLayout()
        dur_col.setSpacing(6)
        self._dur_lbl = QLabel("Durée : 5 s  (~$0.58)")
        self._dur_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        dur_col.addWidget(self._dur_lbl)
        self._dur_slider = QSlider(Qt.Orientation.Horizontal)
        self._dur_slider.setMinimum(3)
        self._dur_slider.setMaximum(8)
        self._dur_slider.setValue(5)
        self._dur_slider.setStyleSheet(_slider_style())
        self._dur_slider.valueChanged.connect(self._update_dur_label)
        dur_col.addWidget(self._dur_slider)
        dur_hints = QLabel("3 s              5 s              8 s")
        dur_hints.setStyleSheet(
            f"color:{C['text_dim']};font-size:9px;font-family:'Consolas',monospace;background:transparent;"
        )
        dur_col.addWidget(dur_hints)
        dur_row.addLayout(dur_col, 2)

        audio_col = QVBoxLayout()
        audio_col.setSpacing(6)
        audio_lbl = QLabel("Audio :")
        audio_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        audio_col.addWidget(audio_lbl)
        self._audio_chk = QCheckBox("Générer l'audio")
        self._audio_chk.setChecked(False)
        self._audio_chk.setStyleSheet(f"color:{C['text_primary']};font-size:12px;background:transparent;")
        audio_col.addWidget(self._audio_chk)
        audio_col.addStretch()
        dur_row.addLayout(audio_col, 1)

        lay.addLayout(dur_row)

    def _update_dur_label(self, *_):
        val  = self._dur_slider.value()
        rate = self._PRICE.get(self._res_combo.currentData() or "720p", 0.075)
        self._dur_lbl.setText(f"Durée : {val} s  (~${val * rate:.2f})")

    def get_params(self) -> dict:
        return {
            "prompt":         self._prompt.toPlainText().strip(),
            "resolution":     self._res_combo.currentData() or "720p",
            "aspect_ratio":   self._ratio_combo.currentData() or "16:9",
            "duration":       self._dur_slider.value(),
            "generate_audio": self._audio_chk.isChecked(),
        }

    def error(self) -> str:
        if not self._prompt.toPlainText().strip():
            return "Le prompt est requis pour PixVerse v6."
        return ""


# ── Tab principal ──────────────────────────────────────────────────────────────

# Consigne injectée quand une « Mapping source » est fournie (image verrouillée).
_MAPPING_LOCK = (
    "The first frame must exactly match the reference image: identical "
    "subject, identical perspective, identical window/element positions, "
    "identical proportions and architecture. Do not redraw, reframe, or "
    "alter the geometry of the structure. Static locked-off camera, fixed "
    "frame, no camera movement (no pan, no tilt, no zoom in or out, no "
    "dolly, no rotation, no perspective change). The facade/object stays "
    "geometrically identical to the reference for the whole clip; only "
    "lighting, time of day, atmosphere, colors and background may change "
    "as described next."
)


class _NewEngineForm(QWidget):
    """Formulaire générique des moteurs récents (Seedance 1.5 Pro, LTX-2, Wan 2.7,
    Hailuo 2.3 Pro). Configuré par flags ; expose get_params()/error() comme les
    autres formulaires. I2V (with_image) fournit image_path/end_image_path locaux —
    uploadés par le worker via ensure_image_urls."""

    def __init__(self, mode="t2v", *, with_image=False, with_end=False,
                 with_audio=False, with_res=False, res_opts=None,
                 dur=(4, 12, 5), note="", audio_default=True):
        super().__init__()
        self._mode       = mode
        self._with_image = with_image
        self._with_end   = with_end
        self._with_audio = with_audio
        self._with_res   = with_res
        self.setStyleSheet("background:transparent;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        if note:
            nlbl = QLabel(note)
            nlbl.setStyleSheet(
                f"color:{C['accent']};font-size:11px;font-weight:700;background:transparent;")
            lay.addWidget(nlbl)

        if with_image:
            self._img = _ImagePicker("Image de départ (requis)")
            lay.addWidget(self._img)
            if with_end:
                self._img_end = _ImagePicker("Image de fin (optionnel — raccord)")
                lay.addWidget(self._img_end)

        self._prompt = QTextEdit()
        self._prompt.setPlaceholderText(
            "Décrivez la scène… (FR accepté, traduit automatiquement en anglais)")
        self._prompt.setMinimumHeight(90)
        self._prompt.setMaximumHeight(150)
        self._prompt.setStyleSheet(_prompt_style())
        lay.addWidget(self._prompt)

        params_row = QHBoxLayout()
        params_row.setSpacing(16)
        if with_res:
            res_col = QVBoxLayout()
            res_col.setSpacing(6)
            rl = QLabel("Résolution :")
            rl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
            res_col.addWidget(rl)
            self._res_combo = QComboBox()
            self._res_combo.setStyleSheet(_combo_style())
            for label, val in (res_opts or [("720p", "720p"), ("480p", "480p")]):
                self._res_combo.addItem(label, val)
            res_col.addWidget(self._res_combo)
            params_row.addLayout(res_col, 1)

        ratio_col = QVBoxLayout()
        ratio_col.setSpacing(6)
        rl2 = QLabel("Format :")
        rl2.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        ratio_col.addWidget(rl2)
        self._ratio_combo = QComboBox()
        self._ratio_combo.setStyleSheet(_combo_style())
        for lbl2, val in [("16:9 — Paysage", "16:9"), ("9:16 — Portrait", "9:16"), ("1:1 — Carré", "1:1")]:
            self._ratio_combo.addItem(lbl2, val)
        ratio_col.addWidget(self._ratio_combo)
        params_row.addLayout(ratio_col, 1)
        lay.addLayout(params_row)

        dmin, dmax, ddef = dur
        dur_col = QVBoxLayout()
        dur_col.setSpacing(6)
        self._dur_lbl = QLabel(f"Durée : {ddef} s")
        self._dur_lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
        dur_col.addWidget(self._dur_lbl)
        self._dur_slider = QSlider(Qt.Orientation.Horizontal)
        self._dur_slider.setMinimum(dmin)
        self._dur_slider.setMaximum(dmax)
        self._dur_slider.setValue(ddef)
        self._dur_slider.setStyleSheet(_slider_style())
        self._dur_slider.valueChanged.connect(lambda v: self._dur_lbl.setText(f"Durée : {v} s"))
        dur_col.addWidget(self._dur_slider)
        lay.addLayout(dur_col)

        if with_audio:
            self._audio_chk = QCheckBox("Générer l'audio (recommandé)" if audio_default
                                        else "Générer l'audio (facturé en plus)")
            self._audio_chk.setChecked(bool(audio_default))
            self._audio_chk.setStyleSheet(f"color:{C['text_primary']};font-size:12px;background:transparent;")
            lay.addWidget(self._audio_chk)
        # La pile de formulaires prend la hauteur du plus grand : sans ce ressort,
        # l'espace restant s'étalait ENTRE les rangées (libellé loin de son menu).
        lay.addStretch()

    def get_params(self) -> dict | None:
        if self._with_image and not self._img.path():
            return None
        p: dict = {
            "mode":         self._mode,
            "prompt":       self._prompt.toPlainText().strip(),
            "aspect_ratio": self._ratio_combo.currentData() or "16:9",
            "duration":     self._dur_slider.value(),
        }
        if self._with_res:
            p["resolution"] = self._res_combo.currentData() or "720p"
        if self._with_audio:
            p["generate_audio"] = self._audio_chk.isChecked()
        if self._with_image:
            p["image_path"] = self._img.path()
            if self._with_end:
                p["end_image_path"] = self._img_end.path()
        return p

    def error(self) -> str:
        if not self._prompt.toPlainText().strip():
            return "Le prompt est requis."
        if self._with_image and not self._img.path():
            return "Image de départ requise pour ce mode I2V."
        return ""


# ── Options de résolution des moteurs relus le 24/09/2026 (fiches fal) ──────
# Prix AVEC audio quand le moteur en a un (pire cas) ; « 4k » minuscule = la
# valeur fal (« 4K » majuscule n'existe que chez Kling O3 4K).
_VEO_RES      = [("720p  (~$0.20-0.40/s)", "720p"), ("1080p  (~$0.20-0.40/s)", "1080p"), ("4K  (~$0.40-0.60/s)", "4k")]
_VEO_FAST_RES = [("720p  (~$0.10-0.15/s)", "720p"), ("1080p  (~$0.10-0.15/s)", "1080p"), ("4K  (~$0.30-0.35/s)", "4k")]
_VEO_LITE_RES = [("720p  (~$0.03-0.05/s)", "720p"), ("1080p  (~$0.05-0.08/s)", "1080p")]
_SORA_PRO_RES = [("720p  (~$0.30/s)", "720p"), ("1080p  (~$0.50/s · 1792×1024)", "1080p"),
                 ("1080p natif  (~$0.70/s · 1920×1080)", "true_1080p")]
_WAN27_RES    = [("720p  (~$0.10/s)", "720p"), ("1080p  (~$0.15/s)", "1080p")]
_WAN30_RES    = [("720p  (~$0.10/s)", "720p"), ("480p  (~$0.05/s)", "480p"), ("1080p  (~$0.20/s)", "1080p")]
_LTX2_RES     = [("1080p  (~$0.06/s)", "1080p"), ("1440p  (~$0.12/s)", "1440p"), ("2160p  (~$0.24/s)", "2160p")]
_LTX23_RES    = [("1080p  (~$0.08/s)", "1080p"), ("1440p  (~$0.16/s)", "1440p"), ("2160p  (~$0.32/s)", "2160p")]
_GEMINI11_RES = [("720p  (~$0.10/s)", "720p"), ("360p  (~$0.03/s)", "360p"), ("1080p  (~$0.15/s)", "1080p"), ("4K  (~$0.30/s)", "4k")]
_GROK15_RES   = [("720p  (~$0.14/s)", "720p"), ("480p  (~$0.08/s)", "480p"), ("1080p  (~$0.25/s)", "1080p")]


class TabVideoEngines(QWidget):
    """Onglet génération directe multi-moteurs."""
    generation_done = pyqtSignal(dict)

    _ENGINES = [
        ("Seedance 2.0 — T2V  (~$0.30/s)",            "seedance_t2v",      True),
        ("Seedance Fast — T2V  (~$0.24/s)",             "seedance_fast_t2v", True),
        ("Seedance 1.5 Pro — T2V  (audio natif · ~$0.05/s) ★", "seedance15_t2v", True),
        ("Seedance 1.5 Pro — I2V  (start/end frame · audio)",  "seedance15_i2v", True),
        ("LTX-2 — T2V  (1080p-2160p + audio · $0.06-0.24/s)", "ltx2_t2v",    True),
        ("LTX-2 — I2V  (1080p-2160p + audio · $0.06-0.24/s)", "ltx2_i2v",    True),
        ("Wan 2.7 — T2V  (Alibaba · 720p/1080p · $0.10-0.15/s)", "wan27_t2v", True),
        ("Hailuo 2.3 Pro — T2V  (MiniMax · ~$0.49/vidéo)", "hailuo23_t2v",   True),
        ("MiniMax H3 — T2V  (768p ~$0.06/s · 2K/4K upscale · audio)",  "h3_t2v",       True),
        ("MiniMax H3 — I2V  (first/last frame · audio)",              "h3_i2v",       True),
        ("MiniMax H3 Max — T2V  (1080p ~$0.16/s · audio)",           "h3max_t2v",    True),
        ("MiniMax H3 Max — I2V  (first/last frame · audio)",          "h3max_i2v",    True),
        ("MiniMax H3 Max Turbo — T2V  (1080p ~$0.08/s)",              "h3turbo_t2v",  True),
        ("MiniMax H3 Max Turbo — I2V  (first/last frame)",            "h3turbo_i2v",  True),
        ("MiniMax H3 LOCAL — T2V  (votre GPU · 0 $ · serveur sd.cpp)", "h3local_t2v", True),
        ("MiniMax H3 LOCAL — I2V  (votre GPU · 0 $)",                 "h3local_i2v",  True),
        ("ComfyUI · MiniMax H3 — T2V  (local par défaut · nodal · 0 $)", "comfy_h3_t2v", True),
        ("ComfyUI · MiniMax H3 — I2V  (first/last frame · 0 $)",       "comfy_h3_i2v", True),
        ("ComfyUI · Workflow personnalisé  (votre graphe · 0 $)",       "comfy_custom", True),
        ("Seedance 2.0 Mini — T2V  (éco · audio · ~$0.155/s)", "seedance20mini_t2v", True),
        ("Seedance 2.0 Mini — I2V  (start/end frame · audio)", "seedance20mini_i2v", True),
        ("Gemini Omni Flash — T2V  (Google · audio natif · ~$0.125/s)", "gemini_omni_t2v", True),
        ("Gemini Omni Flash — I2V  (Google · audio natif)", "gemini_omni_i2v", True),
        ("Grok Video — T2V  (xAI · audio · ~$0.07/s)", "grok_t2v",          True),
        ("Grok Video — I2V  (xAI · audio)",            "grok_i2v",          True),
        ("Happy Horse 1.0 — T2V  ($0.14-0.28/s) ★",   "happy_horse_t2v",   True),
        ("Happy Horse 1.0 — I2V  ($0.14-0.28/s)",      "happy_horse_i2v",   True),
        ("Kling O3 4K — T2V  (~$0.42/s)",              "kling_o3_t2v",      True),
        ("Kling O3 4K — I2V  (~$0.42/s)",              "kling_o3_i2v",      True),
        ("Kling v3 Pro — I2V  ($0.112-0.168/s)",       "kling_i2v",         True),
        ("Kling v3 Pro — T2V  ($0.112-0.168/s)",       "kling_t2v",         True),
        ("Kling v3 4K — T2V  ($0.28-0.39/s)",          "kling_4k_t2v",      True),
        ("PixVerse v6 — T2V  ($0.025-0.115/s)",        "pixverse_v6_t2v",   True),
        ("PixVerse v6 — I2V  ($0.025-0.115/s · 1-15 s)", "pixverse_i2v",    True),
        ("Veo 3.1 — T2V  (Google · audio · $0.20-0.60/s)", "veo31_t2v",      True),
        ("Sora 2 — T2V  (OpenAI · $0.10/s · 4-20 s)",   "sora2_t2v",         True),
        # ── Ajoutés le 24/09/2026 (fiches fal) — formulaires alignés par INDEX ──
        ("Veo 3.1 — I2V  (Google · audio · $0.20-0.60/s)",        "veo31_i2v",      True),
        ("Veo 3.1 Fast — T2V  (Google · audio · $0.10-0.35/s)",   "veo31_fast_t2v", True),
        ("Veo 3.1 Fast — I2V  (Google · audio · $0.10-0.35/s)",   "veo31_fast_i2v", True),
        ("Veo 3.1 Lite — T2V  (Google · éco · $0.03-0.08/s)",     "veo31_lite_t2v", True),
        ("Veo 3.1 Lite — I2V  (Google · éco · $0.03-0.08/s)",     "veo31_lite_i2v", True),
        ("Sora 2 — I2V  (OpenAI · $0.10/s · 4-20 s)",             "sora2_i2v",      True),
        ("Sora 2 Pro — T2V  (OpenAI · $0.30-0.70/s · 4-20 s)",    "sora2_pro_t2v",  True),
        ("Sora 2 Pro — I2V  (OpenAI · $0.30-0.70/s · 4-20 s)",    "sora2_pro_i2v",  True),
        ("Kling O3 Pro — T2V  ($0.112-0.14/s)",                   "kling_o3pro_t2v", True),
        ("Kling O3 Pro — I2V  (first/last frame · $0.112-0.14/s)", "kling_o3pro_i2v", True),
        ("Kling O3 Standard — T2V  ($0.084-0.112/s)",             "kling_o3std_t2v", True),
        ("Kling O3 Standard — I2V  (first/last frame · $0.084-0.112/s)", "kling_o3std_i2v", True),
        ("Wan 3.0 — T2V  (Alibaba · audio · 2-30 s · $0.05-0.20/s)", "wan30_t2v",   True),
        ("Wan 3.0 — I2V  (first/last frame · audio · 2-30 s)",    "wan30_i2v",      True),
        ("MAGI-2 — T2V  (Sand AI · audio · 4-30 s · $0.10/s)",   "magi2_t2v",      True),
        ("MAGI-2 — I2V  (first/last frame · audio · 4-30 s)",     "magi2_i2v",      True),
        ("LTX-2.3 Pro — T2V  (1080p-2160p + audio · $0.08-0.32/s)", "ltx23_t2v",    True),
        ("LTX-2.3 Pro — I2V  (first/last frame · $0.08-0.32/s)",  "ltx23_i2v",      True),
        ("Gemini Omni Flash 1.1 — T2V  (Google · 3-10 s · $0.03-0.30/s)", "gemini11_t2v", True),
        ("Gemini Omni Flash 1.1 — I2V  (first/last frame · $0.03-0.30/s)", "gemini11_i2v", True),
        ("Grok Imagine 1.5 — T2V  (xAI · 1-15 s · $0.08-0.25/s)", "grok15_t2v",     True),
        ("Grok Imagine 1.5 — I2V  (xAI · 1-15 s · $0.08-0.25/s)", "grok15_i2v",     True),
    ]

    def __init__(self):
        super().__init__()
        self.setStyleSheet(f"background:{C['bg0']};")

        self._worker = None
        self._enhance_worker = None
        self._last_folder: str = ""

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(f"QScrollArea{{background:{C['bg0']};border:none;}}")

        container = QWidget()
        container.setStyleSheet(f"background:{C['bg0']};")
        scroll.setWidget(container)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(scroll)

        lay = QVBoxLayout(container)
        lay.setContentsMargins(24, 20, 24, 24)
        lay.setSpacing(16)
        # Réfs pour l'insertion optionnelle du sélecteur de styles VJ (PANDORA | Live).
        # Inertes pour Cinéma : enable_vj_style_selector() n'est jamais appelé là.
        self._main_lay = lay
        self._vj_style_combo = None
        self._ref_squares = None
        self._mapping_squares = None
        self._live_extra = 0   # nb de widgets Live insérés avant le prompt
        self._inj_preview_body = None
        self._inj_preview_open = False

        # ── En-tête ────────────────────────────────────────────────────────────
        lay.addWidget(HelpBlock("Génération Directe — Multi-moteurs IA", [
            "▸ Génération vidéo sans storyboard — idéal pour expérimenter rapidement avec différents modèles.",
            "▸ Seedance 2.0 : moteur principal (~$0.30/s) · Seedance Fast : version rapide (~$0.24/s).",
            "▸ Happy Horse 1.0 ★ : modèle Alibaba #1 Video Arena, 720p ou 1080p, T2V + I2V ($0.14–0.28/s).",
            "▸ Kling O3 : Pro ($0.112–0.14/s), Standard ($0.084–0.112/s) et 4K (~$0.42/s), T2V + I2V avec image de fin.",
            "▸ Kling v3 Pro : I2V + T2V ($0.112–0.168/s) · Kling v3 4K : T2V ultra-def ($0.28–0.39/s).",
            "▸ PixVerse v6 : T2V + I2V 360p–1080p, 1 à 15 s, audio optionnel ($0.025–0.115/s).",
            "▸ Veo 3.1 : Google, audio natif, 4/6/8 s, 720p → 4K — Pro $0.20–0.60/s · Fast $0.10–0.35/s · Lite $0.03–0.08/s.",
            "▸ Sora 2 : OpenAI, 4 à 20 s, $0.10/s · Sora 2 Pro : 720p → 1080p natif, $0.30–0.70/s.",
            "▸ Nouveaux (09/2026) : Wan 3.0 (2-30 s, audio), LTX-2.3 Pro, Gemini Omni Flash 1.1, Grok Imagine 1.5 — T2V + I2V.",
            "▸ Les prompts en français sont traduits automatiquement en anglais avant envoi.",
        ], C))

        # ── Sélecteur moteur ───────────────────────────────────────────────────
        lay.addWidget(_section("Moteur de génération"))

        self._engine_combo = QComboBox()
        self._engine_combo.setMinimumHeight(36)
        self._engine_combo.setStyleSheet(_combo_style())
        from PyQt6.QtGui import QColor as _QColor, QBrush as _QBrush
        for label, key, enabled in self._ENGINES:
            self._engine_combo.addItem(label, key)
            if not enabled:
                idx = self._engine_combo.count() - 1
                mdl = self._engine_combo.model()
                item = mdl.item(idx)
                if item:
                    item.setEnabled(False)
                    item.setForeground(_QBrush(_QColor(C['text_dim'])))
        self._engine_combo.currentIndexChanged.connect(self._on_engine_changed)
        lay.addWidget(self._engine_combo)
        # Module externe du moteur (ComfyUI, H3 local) : bandeau non bloquant
        # dès la sélection — « pas installé — PANDORA peut l'installer ».
        from ui.external_banner import ExternalBanner
        self._external_banner = ExternalBanner()
        lay.addWidget(self._external_banner)

        # Point d'insertion du sélecteur de styles VJ (Live) — juste avant le prompt
        self._vj_insert_index = lay.count()

        # ── Prompt header : label + bouton améliorer à droite ─────────────────
        _prompt_hdr = QHBoxLayout()
        _prompt_hdr.setContentsMargins(0, 0, 0, 0)
        _prompt_hdr.setSpacing(6)
        _prompt_hdr.addWidget(_section("Prompt"))
        _prompt_hdr.addStretch()
        self._btn_enhance = QPushButton()
        self._btn_enhance.setFixedSize(28, 28)
        self._btn_enhance.setToolTip("Améliorer le prompt avec Claude")
        self._btn_enhance.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_enhance.setStyleSheet(
            "QPushButton{background:transparent;border:none;border-radius:5px;padding:0;}"
            "QPushButton:hover{background:rgba(124,107,255,0.12);}"
            "QPushButton:pressed{background:rgba(124,107,255,0.20);}"
            "QPushButton:disabled{opacity:0.3;}"
        )
        _pn = claude_icon_pixmap(16, C["text_dim"])
        _ph = claude_icon_pixmap(16, C["accent"])
        if not _pn.isNull():
            install_hover_icon(self._btn_enhance, _pn, _ph, icon_size=16)
        else:
            self._btn_enhance.setText("☁")
        self._btn_enhance.clicked.connect(self._on_enhance)
        # « Améliorer le prompt » (☁) RETIRÉ — fonction jugée inutile/instable.
        self._btn_enhance.setVisible(False)
        lay.addLayout(_prompt_hdr)

        # ── Formulaires empilés ────────────────────────────────────────────────
        self._stack = QStackedWidget()
        self._forms = [
            _SeedanceT2VForm("seedance-2.0"),
            _SeedanceT2VForm("seedance-2.0-fast"),
            _NewEngineForm("t2v", with_audio=True, with_res=True,
                           res_opts=[("720p  (~$0.26 / 5 s)", "720p"), ("480p", "480p")],
                           dur=(4, 12, 5), note="Seedance 1.5 Pro · audio natif"),
            _NewEngineForm("i2v", with_image=True, with_end=True, with_audio=True, with_res=True,
                           res_opts=[("720p", "720p"), ("480p", "480p")],
                           dur=(4, 12, 5), note="Seedance 1.5 Pro · raccord start / end frame"),
            _NewEngineForm("t2v", with_audio=True, with_res=True, res_opts=_LTX2_RES, dur=(6, 10, 6),
                           note="LTX-2 · 6 / 8 / 10 s · audio natif"),
            _NewEngineForm("i2v", with_image=True, with_audio=True, with_res=True, res_opts=_LTX2_RES,
                           dur=(6, 10, 6), note="LTX-2 · image-to-video · 6 / 8 / 10 s"),
            _NewEngineForm("t2v", with_res=True, res_opts=_WAN27_RES, dur=(2, 15, 5),
                           note="Wan 2.7 · 720p / 1080p · 2-15 s"),
            _NewEngineForm("t2v", dur=(6, 10, 6), note="Hailuo 2.3 Pro · prix fixe ~$0.49 / vidéo"),
            # ── MiniMax H3 (fal, relevé 2026-09-13) — 5 à 15 s, audio natif ──
            # Formulaires alignés par INDEX sur _ENGINES : un décalage ici et
            # c'est le mauvais formulaire qui s'affiche pour tous les suivants.
            _NewEngineForm("t2v", with_res=True,
                           res_opts=[("768p  (~$0.06/s · natif)", "768p"), ("480p  (~$0.05/s)", "480p"),
                                     ("2K  (~$0.13/s · upscale du 768p)", "2k"),
                                     ("4K  (~$0.16/s · upscale du 768p)", "4k")],
                           dur=(5, 15, 5), note="MiniMax H3 · 9 réfs « Image 1, Image 2 » · 21:9 possible"),
            _NewEngineForm("i2v", with_image=True, with_end=True, with_res=True,
                           res_opts=[("768p  (~$0.06/s · natif)", "768p"), ("480p  (~$0.05/s)", "480p"),
                                     ("2K  (~$0.13/s · upscale)", "2k"), ("4K  (~$0.16/s · upscale)", "4k")],
                           dur=(5, 15, 5), note="MiniMax H3 · première / dernière image"),
            _NewEngineForm("t2v", with_res=True,
                           res_opts=[("768p  (~$0.08/s · natif)", "768p"), ("1080p  (~$0.16/s · raffiné)", "1080p"),
                                     ("480p  (~$0.05/s)", "480p")],
                           dur=(5, 15, 5), note="MiniMax H3 Max · réécriture du prompt côté fal"),
            _NewEngineForm("i2v", with_image=True, with_end=True, with_res=True,
                           res_opts=[("768p  (~$0.08/s · natif)", "768p"), ("1080p  (~$0.16/s · raffiné)", "1080p"),
                                     ("480p  (~$0.05/s)", "480p")],
                           dur=(5, 15, 5), note="MiniMax H3 Max · première / dernière image"),
            _NewEngineForm("t2v", with_res=True,
                           res_opts=[("768p  (~$0.04/s)", "768p"), ("1080p  (~$0.08/s)", "1080p"),
                                     ("480p  (~$0.025/s)", "480p")],
                           dur=(5, 15, 5), note="MiniMax H3 Max Turbo · moitié prix du Max"),
            _NewEngineForm("i2v", with_image=True, with_end=True, with_res=True,
                           res_opts=[("768p  (~$0.04/s)", "768p"), ("1080p  (~$0.08/s)", "1080p"),
                                     ("480p  (~$0.025/s)", "480p")],
                           dur=(5, 15, 5), note="MiniMax H3 Max Turbo · première / dernière image"),
            # ── MiniMax H3 LOCAL (serveur stable-diffusion.cpp sur la machine) ──
            # Les « résolutions » sont des PRÉRÉGLAGES mesurés sur 8 Go de VRAM
            # (core/h3_local.PRESETS) ; la durée y est bornée par la carte.
            _NewEngineForm("t2v", with_res=True,
                           res_opts=[("Rapide — 384×672 · ~1,5 min pour 2,3 s", "rapide"),
                                     ("Qualité — 768×1344 · ~28 min pour 2,3 s", "qualite")],
                           dur=(2, 10, 2), note="H3 local · 0 $ · le Format oriente le cadre · serveur minimax-h3-local (Paramètres)"),
            _NewEngineForm("i2v", with_image=True, with_end=True, with_res=True,
                           res_opts=[("Rapide — 384×672 · ~1,5 min pour 2,3 s", "rapide"),
                                     ("Qualité — 768×1344 · ~28 min pour 2,3 s", "qualite")],
                           dur=(2, 10, 2), note="H3 local · première / dernière image · 0 $"),
            # ── ComfyUI (13/09/2026) — rendu local par défaut, H3 sur les
            # gabarits officiels ; « personnalisé » = le .json réglé dans les
            # Paramètres. Index alignés sur _ENGINES, comme au-dessus.
            _NewEngineForm("t2v", with_res=True,
                           res_opts=[("480p  (défaut officiel · 8 Go)", "480p"), ("768p  (natif · plus de VRAM)", "768p")],
                           dur=(5, 15, 5), note="ComfyUI · MiniMax H3 · gabarit officiel · le Format oriente le cadre"),
            _NewEngineForm("i2v", with_image=True, with_end=True, with_res=True,
                           res_opts=[("480p  (défaut officiel · 8 Go)", "480p"), ("768p  (natif · plus de VRAM)", "768p")],
                           dur=(5, 15, 5), note="ComfyUI · MiniMax H3 · première / dernière image"),
            _NewEngineForm("t2v", dur=(2, 15, 5),
                           note="ComfyUI · votre workflow (Paramètres › ComfyUI) · le prompt remplace le premier nœud texte"),
            _NewEngineForm("t2v", with_audio=True, with_res=True,
                           res_opts=[("480p  (~$0.072/s)", "480p"), ("720p  (~$0.155/s)", "720p")],
                           dur=(4, 12, 5), note="Seedance 2.0 Mini · éco + audio"),
            _NewEngineForm("i2v", with_image=True, with_end=True, with_audio=True, with_res=True,
                           res_opts=[("480p  (~$0.072/s)", "480p"), ("720p  (~$0.155/s)", "720p")],
                           dur=(4, 12, 5), note="Seedance 2.0 Mini · raccord start / end frame"),
            _NewEngineForm("t2v", with_audio=True, dur=(4, 10, 5),
                           note="Gemini Omni Flash · audio natif"),
            _NewEngineForm("i2v", with_image=True, with_audio=True, dur=(4, 10, 5),
                           note="Gemini Omni Flash · image-to-video + audio"),
            _NewEngineForm("t2v", with_audio=True, with_res=True,
                           res_opts=[("720p  (~$0.07/s)", "720p"), ("480p  (~$0.05/s)", "480p")],
                           dur=(4, 10, 5), note="Grok Video · xAI + audio"),
            _NewEngineForm("i2v", with_image=True, with_audio=True, with_res=True,
                           res_opts=[("720p  (~$0.07/s)", "720p"), ("480p  (~$0.05/s)", "480p")],
                           dur=(4, 10, 5), note="Grok Video · image-to-video + audio"),
            _HappyHorseForm("t2v"),
            _HappyHorseForm("i2v"),
            _KlingO3Form("t2v"),
            _KlingO3Form("i2v"),
            _KlingI2VForm(),
            _KlingT2VForm(),
            _Kling4KForm(),
            _PixVerseV6Form(),
            _PixVerseForm(),
            _NewEngineForm("t2v", with_audio=True, with_res=True, res_opts=_VEO_RES, dur=(4, 8, 8),
                           note="Veo 3.1 · Google · audio natif · 4 / 6 / 8 s · 16:9 ou 9:16"),
            _NewEngineForm("t2v", dur=(4, 20, 4),
                           note="Sora 2 · OpenAI · 720p · 4 / 8 / 12 / 16 / 20 s · 16:9 ou 9:16"),
            # ── Ajoutés le 24/09/2026 — même ordre que _ENGINES ──────────────
            _NewEngineForm("i2v", with_image=True, with_audio=True, with_res=True, res_opts=_VEO_RES,
                           dur=(4, 8, 8), note="Veo 3.1 · image-to-video · 4 / 6 / 8 s"),
            _NewEngineForm("t2v", with_audio=True, with_res=True, res_opts=_VEO_FAST_RES, dur=(4, 8, 8),
                           note="Veo 3.1 Fast · Google · 4 / 6 / 8 s · 16:9 ou 9:16"),
            _NewEngineForm("i2v", with_image=True, with_audio=True, with_res=True, res_opts=_VEO_FAST_RES,
                           dur=(4, 8, 8), note="Veo 3.1 Fast · image-to-video"),
            _NewEngineForm("t2v", with_audio=True, with_res=True, res_opts=_VEO_LITE_RES, dur=(4, 8, 8),
                           note="Veo 3.1 Lite · Google · le moins cher des Veo"),
            _NewEngineForm("i2v", with_image=True, with_audio=True, with_res=True, res_opts=_VEO_LITE_RES,
                           dur=(4, 8, 8), note="Veo 3.1 Lite · image-to-video"),
            _NewEngineForm("i2v", with_image=True, dur=(4, 20, 4),
                           note="Sora 2 · image-to-video · 4 / 8 / 12 / 16 / 20 s"),
            _NewEngineForm("t2v", with_res=True, res_opts=_SORA_PRO_RES, dur=(4, 20, 4),
                           note="Sora 2 Pro · OpenAI · 4 / 8 / 12 / 16 / 20 s · 16:9 ou 9:16"),
            _NewEngineForm("i2v", with_image=True, with_res=True, res_opts=_SORA_PRO_RES, dur=(4, 20, 4),
                           note="Sora 2 Pro · image-to-video"),
            _NewEngineForm("t2v", with_audio=True, audio_default=False, dur=(3, 15, 5),
                           note="Kling O3 Pro · 16:9 · 9:16 · 1:1 · audio en option"),
            _NewEngineForm("i2v", with_image=True, with_end=True, with_audio=True, audio_default=False,
                           dur=(3, 15, 5), note="Kling O3 Pro · première / dernière image"),
            _NewEngineForm("t2v", with_audio=True, audio_default=False, dur=(3, 15, 5),
                           note="Kling O3 Standard · le Kling le moins cher"),
            _NewEngineForm("i2v", with_image=True, with_end=True, with_audio=True, audio_default=False,
                           dur=(3, 15, 5), note="Kling O3 Standard · première / dernière image"),
            _NewEngineForm("t2v", with_audio=True, with_res=True, res_opts=_WAN30_RES, dur=(2, 30, 5),
                           note="Wan 3.0 · audio natif · plan-séquence jusqu'à 30 s"),
            _NewEngineForm("i2v", with_image=True, with_end=True, with_audio=True, with_res=True,
                           res_opts=_WAN30_RES, dur=(2, 30, 5), note="Wan 3.0 · première / dernière image · 2-30 s"),
            _NewEngineForm("t2v", with_audio=True, dur=(4, 30, 5),
                           note="MAGI-2 · Sand AI · audio synchronisé · jusqu'à 30 s d'un bloc"),
            _NewEngineForm("i2v", with_image=True, with_end=True, with_audio=True, dur=(4, 30, 5),
                           note="MAGI-2 · première / dernière image · 4-30 s"),
            _NewEngineForm("t2v", with_audio=True, with_res=True, res_opts=_LTX23_RES, dur=(6, 10, 6),
                           note="LTX-2.3 Pro · 6 / 8 / 10 s · 16:9 ou 9:16"),
            _NewEngineForm("i2v", with_image=True, with_end=True, with_audio=True, with_res=True,
                           res_opts=_LTX23_RES, dur=(6, 10, 6), note="LTX-2.3 Pro · première / dernière image"),
            _NewEngineForm("t2v", with_res=True, res_opts=_GEMINI11_RES, dur=(3, 10, 8),
                           note="Gemini Omni Flash 1.1 · son natif · 16:9 ou 9:16"),
            _NewEngineForm("i2v", with_image=True, with_end=True, with_res=True, res_opts=_GEMINI11_RES,
                           dur=(3, 10, 8), note="Gemini Omni Flash 1.1 · première / dernière image"),
            _NewEngineForm("t2v", with_res=True, res_opts=_GROK15_RES, dur=(1, 15, 6),
                           note="Grok Imagine 1.5 · xAI · son compris"),
            _NewEngineForm("i2v", with_image=True, with_res=True, res_opts=_GROK15_RES, dur=(1, 15, 6),
                           note="Grok Imagine 1.5 · image-to-video (le cadre suit l'image)"),
        ]
        for form in self._forms:
            self._stack.addWidget(form)
        lay.addWidget(self._stack)

        lay.addWidget(_divider())

        # ── Bouton génération ──────────────────────────────────────────────────
        self._btn_generate = QPushButton("▶▶  Lancer la file d'attente")
        self._btn_generate.setMinimumHeight(46)
        self._btn_generate.setStyleSheet(_btn_accent_style())
        self._btn_generate.clicked.connect(self._on_generate)
        lay.addWidget(self._btn_generate)

        self._progress = QProgressBar()
        self._progress.setFixedHeight(6)
        self._progress.setTextVisible(False)
        self._progress.setValue(0)
        self._progress.setStyleSheet(
            f"QProgressBar{{background:{C['bg3']};border-radius:3px;border:none;}}"
            f"QProgressBar::chunk{{background:{C['accent']};border-radius:3px;}}"
        )
        self._progress.hide()
        lay.addWidget(self._progress)

        self._status_lbl = QLabel("")
        self._status_lbl.setStyleSheet(
            f"color:{C['text_secondary']};font-size:11px;"
            f"font-family:'Consolas',monospace;background:transparent;"
        )
        self._status_lbl.hide()
        lay.addWidget(self._status_lbl)

        # ── Résultat ───────────────────────────────────────────────────────────
        self._result_card = QWidget()
        self._result_card.setObjectName("resultCard")
        self._result_card.setStyleSheet(
            f"QWidget#resultCard{{background:{C['bg2']};border:1px solid {C['border']};"
            f"border-radius:10px;}}"
        )
        result_lay = QVBoxLayout(self._result_card)
        result_lay.setContentsMargins(16, 14, 16, 14)
        result_lay.setSpacing(8)
        self._result_lbl = QLabel("Aucune vidéo générée.")
        self._result_lbl.setStyleSheet(
            f"color:{C['text_dim']};font-size:12px;background:transparent;"
        )
        self._result_lbl.setWordWrap(True)
        result_lay.addWidget(self._result_lbl)
        self._btn_open = QPushButton(translate("Ouvrir le dossier"))
        self._btn_open.setFixedHeight(30)
        # Toujours actif : ouvre le dossier de DESTINATION même avant de générer
        self._btn_open.setToolTip(translate("Ouvre le dossier de destination des clips."))
        self._btn_open.setStyleSheet(_btn_ghost_style())
        self._btn_open.clicked.connect(self._on_open_folder)
        result_lay.addWidget(self._btn_open)
        lay.addWidget(self._result_card)
        lay.addStretch()

        # PANDORA | Live : active les outils VJ / Mapping (génération de loops)
        try:
            self.enable_vj_style_selector()
            self.enable_reference_images()
            self.enable_mapping_source()
            self.enable_injection_preview()
        except Exception:
            pass

    # ── Changement moteur ──────────────────────────────────────────────────────

    def _on_engine_changed(self, idx: int):
        _banner = getattr(self, "_external_banner", None)
        if _banner is not None:
            _banner.set_engine(self._engine_combo.currentData() or "")
        # Chaque moteur a son propre formulaire (donc son propre champ prompt).
        # On reporte le prompt du moteur précédent vers le nouveau pour ne pas
        # « perdre » ce que l'utilisateur a écrit en changeant de moteur.
        prev_idx = self._stack.currentIndex()
        carried = ""
        if 0 <= prev_idx < len(self._forms):
            prev_prompt = getattr(self._forms[prev_idx], "_prompt", None)
            if prev_prompt is not None:
                carried = prev_prompt.toPlainText()

        self._stack.setCurrentIndex(idx)

        if carried:
            new_prompt = getattr(self._forms[idx], "_prompt", None)
            if new_prompt is not None and not new_prompt.toPlainText().strip():
                new_prompt.setPlainText(carried)

    # ── Sélecteur de styles VJ (PANDORA | Live uniquement) ──────────────────────

    def enable_vj_style_selector(self):
        """Insère un menu déroulant « Template de style » (20 styles VJ) au-dessus du
        prompt. Choisir un style charge son prompt de loop dans le champ prompt du
        moteur courant. Appelé seulement par PANDORA | Live — Cinéma n'est pas touché.
        """
        if self._vj_style_combo is not None:
            return
        import core.vj_styles as vj

        self._vj_section = _section(translate("Template de style"))
        self._vj_style_combo = QComboBox()
        self._vj_style_combo.setMinimumHeight(34)
        self._vj_style_combo.setStyleSheet(_combo_style())
        self._vj_style_combo.addItem(translate("Aucun style"), "")
        for s in vj.get_styles():
            self._vj_style_combo.addItem(vj.localized_name(s), s["key"])
        self._vj_style_combo.currentIndexChanged.connect(self._on_vj_style_changed)

        base = self._vj_insert_index + self._live_extra
        self._main_lay.insertWidget(base, self._vj_section)
        self._main_lay.insertWidget(base + 1, self._vj_style_combo)
        self._live_extra += 2

    def _on_vj_style_changed(self, _idx: int):
        key = self._vj_style_combo.currentData()
        if not key:
            return
        import core.vj_styles as vj
        st = vj.get_style(key)
        if not st:
            return
        # Charge le prompt du style dans le champ prompt du moteur courant.
        form = self._current_form()
        prompt_widget = getattr(form, "_prompt", None)
        if prompt_widget is not None:
            prompt_widget.setPlainText(st["prompt"])

    # ── Images de référence (carrés « + ») — PANDORA | Live uniquement ──────────

    def enable_reference_images(self, n: int = 3):
        """Insère une rangée de carrés « + » pour ajouter jusqu'à n images de référence.
        Les chemins choisis sont injectés dans params['ref_images'] à la génération.
        Appelé seulement par PANDORA | Live — Cinéma n'est pas touché.
        """
        if self._ref_squares is not None:
            return
        cont = QWidget()
        cont.setStyleSheet("background:transparent;")
        cl = QVBoxLayout(cont)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(6)
        cl.addWidget(_section(translate("Images de référence")))
        row = QHBoxLayout()
        row.setSpacing(8)
        self._ref_squares = []
        for _ in range(n):
            sq = _RefSquare(tooltip=translate("Ajouter une image de référence"))
            self._ref_squares.append(sq)
            row.addWidget(sq)
        row.addStretch()
        cl.addLayout(row)

        self._main_lay.insertWidget(self._vj_insert_index + self._live_extra, cont)
        self._live_extra += 1

    def _collect_ref_images(self) -> list:
        if not self._ref_squares:
            return []
        return [s.path() for s in self._ref_squares
                if s.path() and os.path.isfile(s.path())][:3]

    # ── Mapping source (image verrouillée) — PANDORA | Live uniquement ──────────

    def enable_mapping_source(self, n: int = 2):
        """Insère une rangée de carrés « + » pour l'image à mapper (façade, objet…).
        Quand une image est présente, on injecte une consigne forte : Seedance doit
        garder l'image IDENTIQUE (caméra fixe, pas de zoom/pan/rotation) — seuls la
        lumière, l'ambiance et le fond peuvent changer. Live uniquement.
        """
        if self._mapping_squares is not None:
            return
        cont = QWidget()
        cont.setStyleSheet("background:transparent;")
        cl = QVBoxLayout(cont)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(6)
        cl.addWidget(_section(translate("Mapping source")))
        hint = QLabel(translate(
            "Image du lieu/objet à mapper — gardée identique (caméra fixe). "
            "Seuls lumière, ambiance et fond peuvent changer via le prompt."
        ))
        hint.setWordWrap(True)
        hint.setStyleSheet(
            f"color:{C['text_dim']};font-size:10px;background:transparent;border:none;"
        )
        cl.addWidget(hint)
        row = QHBoxLayout()
        row.setSpacing(8)
        self._mapping_squares = []
        for _ in range(n):
            sq = _RefSquare(tooltip=translate("Ajouter l'image à mapper"))
            self._mapping_squares.append(sq)
            row.addWidget(sq)
        row.addStretch()
        cl.addLayout(row)

        self._main_lay.insertWidget(self._vj_insert_index + self._live_extra, cont)
        self._live_extra += 1

    def _collect_mapping_sources(self) -> list:
        if not self._mapping_squares:
            return []
        return [s.path() for s in self._mapping_squares
                if s.path() and os.path.isfile(s.path())][:2]

    # ── Contexte injecté (aperçu en rouge) — PANDORA | Live uniquement ──────────

    def enable_injection_preview(self):
        """Encart repliable « Contexte injecté » : montre le prompt complet envoyé,
        avec le texte utilisateur en clair et tout l'ajout automatique en rouge.
        À appeler après enable_vj_style_selector / reference_images / mapping_source.
        """
        if self._inj_preview_body is not None:
            return

        cont = QWidget()
        cont.setStyleSheet("background:transparent;")
        cl = QVBoxLayout(cont)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(6)

        self._inj_header = QPushButton("▶  ◈ " + translate("Contexte injecté"))
        self._inj_header.setFlat(True)
        self._inj_header.setCursor(Qt.CursorShape.PointingHandCursor)
        self._inj_header.setStyleSheet(
            f"QPushButton{{background:transparent;color:{C['red']};"
            f"font-size:10px;font-weight:700;letter-spacing:1px;"
            f"border:none;text-align:left;padding:0;}}"
            f"QPushButton:hover{{color:#ff7d8a;}}"
        )
        self._inj_header.clicked.connect(self._toggle_injection_preview)
        cl.addWidget(self._inj_header)

        self._inj_preview_body = QLabel("")
        self._inj_preview_body.setWordWrap(True)
        self._inj_preview_body.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self._inj_preview_body.setVisible(False)
        self._inj_preview_body.setStyleSheet(
            f"color:{C['text_secondary']};font-size:10px;"
            f"font-family:'Consolas',monospace;"
            f"background:rgba(255,79,106,0.05);border:1px solid rgba(255,79,106,0.25);"
            f"border-radius:6px;padding:8px 10px;"
        )
        cl.addWidget(self._inj_preview_body)

        idx = self._main_lay.indexOf(self._btn_generate)
        if idx < 0:
            idx = self._main_lay.count()
        self._main_lay.insertWidget(idx, cont)

        # Mises à jour en direct
        for f in self._forms:
            pw = getattr(f, "_prompt", None)
            if pw is not None:
                pw.textChanged.connect(self._refresh_injection_preview)
        if self._vj_style_combo is not None:
            self._vj_style_combo.currentIndexChanged.connect(self._refresh_injection_preview)
        for sq in (self._ref_squares or []) + (self._mapping_squares or []):
            sq.picked.connect(lambda *_: self._refresh_injection_preview())
            sq.cleared.connect(self._refresh_injection_preview)
        self._engine_combo.currentIndexChanged.connect(self._refresh_injection_preview)

        self._refresh_injection_preview()

    def _toggle_injection_preview(self):
        self._inj_preview_open = not self._inj_preview_open
        self._inj_preview_body.setVisible(self._inj_preview_open)
        self._inj_header.setText(
            ("▼" if self._inj_preview_open else "▶") + "  ◈ " + translate("Contexte injecté")
        )

    def _refresh_injection_preview(self):
        if self._inj_preview_body is None:
            return
        import html as _html
        RED  = C["red"]
        SEC  = C["text_secondary"]
        DIM  = C["text_dim"]

        form = self._current_form()
        pw   = getattr(form, "_prompt", None)
        user = pw.toPlainText().strip() if pw is not None else ""
        maps = self._collect_mapping_sources()
        refs = self._collect_ref_images()

        segments = []
        if maps:
            segments.append(
                f"<span style='color:{RED};'>{_html.escape(_MAPPING_LOCK)}</span>"
            )
        if user:
            segments.append(f"<span style='color:{SEC};'>{_html.escape(user)}</span>")
        elif not maps:
            segments.append(f"<span style='color:{DIM};'>({translate('prompt vide')})</span>")

        notes = []
        n_img = len(maps) + len(refs)
        if n_img:
            _t = f"+ {n_img} {translate('image(s) jointe(s) en référence')}"
            if maps:
                _t += f" ({translate('dont mapping verrouillé')})"
            notes.append(_t)
        notes.append("+ " + translate("traduction automatique en anglais avant envoi"))

        notes_html = "<br>".join(
            f"<span style='color:{RED};'>{_html.escape(n)}</span>" for n in notes
        )
        body = " ".join(segments)
        if notes_html:
            body += "<br><br>" + notes_html
        self._inj_preview_body.setText(body)

    # ── Amélioration Claude ────────────────────────────────────────────────────

    def _on_enhance(self):
        form = self._current_form()
        prompt_widget = getattr(form, "_prompt", None)
        if not prompt_widget:
            return
        text = prompt_widget.toPlainText().strip()
        if not text:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "Prompt vide", "Écris un prompt à améliorer !")
            return
        self._btn_enhance.setEnabled(False)
        self._enhance_worker = EnhanceWorker(text)
        self._enhance_worker.finished.connect(self._on_enhance_done)
        self._enhance_worker.failed.connect(self._on_enhance_failed)
        self._enhance_worker.start()

    def _on_enhance_done(self, enhanced: str):
        form = self._current_form()
        prompt_widget = getattr(form, "_prompt", None)
        if prompt_widget:
            prompt_widget.setPlainText(enhanced)
        self._btn_enhance.setEnabled(True)

    def _on_enhance_failed(self, error: str):
        self._btn_enhance.setEnabled(True)
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.warning(self, "Amélioration impossible", error)

    def _current_form(self):
        return self._forms[self._engine_combo.currentIndex()]

    def _current_engine_key(self) -> str:
        return self._engine_combo.currentData() or "seedance_t2v"

    # ── Génération ─────────────────────────────────────────────────────────────

    def _on_generate(self):
        if self._worker and self._worker.isRunning():
            return

        form = self._current_form()
        maps = self._collect_mapping_sources()
        refs = self._collect_ref_images()
        err  = form.error()
        # Une image de référence/mapping conditionne la génération : un prompt texte
        # vide est alors acceptable (on ne bloque pas sur « prompt requis »).
        if err and (maps or refs) and "prompt" in err.lower():
            err = ""
        if err:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "Paramètre manquant", err)
            return

        key    = self._current_engine_key()
        params = form.get_params()
        if params is None:
            return

        # Images de référence + mapping → reference-to-video côté Seedance.
        # L'image de mapping passe en premier (référence dominante @Image1).
        all_refs = (maps + refs)[:4]
        if all_refs:
            params["ref_images"] = all_refs

        # Mapping : verrouille l'image source (caméra fixe, géométrie identique).
        # Seuls lumière / ambiance / fond peuvent changer via le prompt utilisateur.
        if maps:
            user_p = (params.get("prompt") or "").strip()
            params["prompt"] = f"{_MAPPING_LOCK} {user_p}".strip()

        if key in ("seedance_t2v", "seedance_fast_t2v"):
            from core.worker import GenerationWorker
            self._worker = GenerationWorker(params)
        elif key in ("seedance15_t2v", "seedance15_i2v"):
            from api.video_engines import Seedance15Worker
            self._worker = Seedance15Worker(params)
        elif key in ("ltx2_t2v", "ltx2_i2v"):
            from api.video_engines import LTX2Worker
            self._worker = LTX2Worker(params)
        elif key == "wan27_t2v":
            from api.video_engines import Wan27Worker
            self._worker = Wan27Worker(params)
        elif key == "hailuo23_t2v":
            from api.video_engines import Hailuo23Worker
            self._worker = Hailuo23Worker(params)
        elif key in ("h3_t2v", "h3_i2v"):
            from api.video_engines import H3Worker
            self._worker = H3Worker(params)
        elif key in ("h3max_t2v", "h3max_i2v"):
            from api.video_engines import H3MaxWorker
            self._worker = H3MaxWorker(params)
        elif key in ("h3turbo_t2v", "h3turbo_i2v"):
            from api.video_engines import H3MaxTurboWorker
            self._worker = H3MaxTurboWorker(params)
        elif key in ("h3local_t2v", "h3local_i2v"):
            # Serveur arrêté : PANDORA le lance et l'attend (ui/external_autostart).
            from core import h3_local as _h3l
            if not _h3l.ping(_h3l.get_url())[0]:
                from ui.external_autostart import ensure_ready
                if not ensure_ready("h3_local", self):
                    return
            from api.h3_local import H3LocalWorker
            self._worker = H3LocalWorker(params)
        elif key in ("comfy_h3_t2v", "comfy_h3_i2v", "comfy_custom"):
            # Selon « Calcul » (ui/comfy_choice) : ComfyUI de ce PC lancé et attendu
            # (guide seulement s'il est absent), ou AIODOS prêt (mes machines).
            from ui.comfy_choice import ensure_comfy_ready
            if not ensure_comfy_ready(self)[0]:
                return
            from core import comfy_h3 as _h3c
            _h3c.prepare_params(params, key)
            from api.comfy import ComfyWorker
            self._worker = ComfyWorker(params)
        elif key in ("seedance20mini_t2v", "seedance20mini_i2v"):
            from api.video_engines import Seedance20MiniWorker
            self._worker = Seedance20MiniWorker(params)
        elif key in ("gemini_omni_t2v", "gemini_omni_i2v"):
            from api.video_engines import GeminiOmniFlashWorker
            self._worker = GeminiOmniFlashWorker(params)
        elif key in ("grok_t2v", "grok_i2v"):
            from api.video_engines import GrokVideoWorker
            self._worker = GrokVideoWorker(params)
        elif key in ("happy_horse_t2v", "happy_horse_i2v"):
            from api.video_engines import HappyHorseWorker
            self._worker = HappyHorseWorker(params)
        elif key in ("kling_o3_t2v", "kling_o3_i2v"):
            from api.video_engines import KlingO3Worker
            self._worker = KlingO3Worker(params)
        elif key == "veo31_t2v":
            from api.video_engines import Veo3Worker
            self._worker = Veo3Worker(params)
        elif key == "kling_4k_t2v":
            from api.video_engines import KlingWorker
            params["variant"] = "4k"
            self._worker = KlingWorker(params)
        elif key in ("kling_i2v", "kling_t2v"):
            from api.video_engines import KlingWorker
            self._worker = KlingWorker(params)
        elif key == "pixverse_v6_t2v":
            from api.video_engines import PixVerseV6Worker
            self._worker = PixVerseV6Worker(params)
        elif key == "sora2_t2v":
            from api.video_engines import Sora2Worker
            self._worker = Sora2Worker(params)
        # ── Moteurs ajoutés le 24/09/2026 (fiches fal) ─────────────────────
        elif key in ("veo31_i2v", "veo31_fast_t2v", "veo31_fast_i2v",
                     "veo31_lite_t2v", "veo31_lite_i2v"):
            from api.video_engines import Veo3Worker
            params["variant"] = "fast" if "fast" in key else ("lite" if "lite" in key else "pro")
            self._worker = Veo3Worker(params)
        elif key in ("sora2_i2v", "sora2_pro_t2v", "sora2_pro_i2v"):
            from api.video_engines import Sora2Worker
            if "pro" in key:
                params["variant"] = "pro"
            self._worker = Sora2Worker(params)
        elif key in ("kling_o3pro_t2v", "kling_o3pro_i2v"):
            from api.video_engines import KlingO3ProWorker
            self._worker = KlingO3ProWorker(params)
        elif key in ("kling_o3std_t2v", "kling_o3std_i2v"):
            from api.video_engines import KlingO3StandardWorker
            self._worker = KlingO3StandardWorker(params)
        elif key in ("wan30_t2v", "wan30_i2v"):
            from api.video_engines import Wan30Worker
            self._worker = Wan30Worker(params)
        elif key in ("magi2_t2v", "magi2_i2v"):
            from api.video_engines import Magi2Worker
            self._worker = Magi2Worker(params)
        elif key in ("ltx23_t2v", "ltx23_i2v"):
            from api.video_engines import LTX23Worker
            self._worker = LTX23Worker(params)
        elif key in ("gemini11_t2v", "gemini11_i2v"):
            from api.video_engines import GeminiOmniFlash11Worker
            self._worker = GeminiOmniFlash11Worker(params)
        elif key in ("grok15_t2v", "grok15_i2v"):
            from api.video_engines import GrokVideo15Worker
            self._worker = GrokVideo15Worker(params)
        else:
            # pixverse_i2v — PixVerse v6 image-to-video (la v4.5 a quitté fal).
            from api.video_engines import PixVerseWorker
            self._worker = PixVerseWorker(params)

        self._worker.progress.connect(self._on_progress)
        self._worker.finished.connect(self._on_finished)
        self._worker.failed.connect(self._on_failed)
        self._worker.start()

        self._btn_generate.setEnabled(False)
        self._btn_generate.setText("Génération en cours…")
        self._progress.setValue(0)
        self._progress.show()
        self._status_lbl.show()

    def _on_progress(self, pct: int, msg: str):
        self._progress.setValue(pct)
        self._status_lbl.setText(translate(msg))

    def _on_finished(self, result: dict):
        self._btn_generate.setEnabled(True)
        self._btn_generate.setText("▶▶  Lancer la file d'attente")
        self._progress.setValue(100)

        local = result.get("local_path", "")
        model = result.get("model", "")
        dur   = result.get("duration", 0)
        cost  = result.get("credits_used", 0)

        # Seedance (run_real) renvoie video_url sans local_path : on télécharge le clip.
        if not local and result.get("video_url"):
            try:
                from core.download import download_result
                from core.config import get_output_dir
                ir = download_result(result, get_output_dir())
            except Exception as e:
                ir = {"success": False, "mock": False, "local_path": "", "error": str(e)}
            if ir.get("success") and not ir.get("mock"):
                local = ir.get("local_path", "")
                result = {**result, "local_path": local}
            elif not ir.get("mock") and ir.get("error"):
                self._status_lbl.setText(f"✗  {translate('Téléchargement échoué :')} {ir['error'][:100]}")

        if local:
            self._last_folder = os.path.dirname(local)
            self._result_lbl.setText(
                f"✓  {os.path.basename(local)}"
                f"  ·  {dur}s  ·  {model}  ·  ~${cost:.2f}"
            )
            self._result_lbl.setStyleSheet(
                f"color:{C['accent']};font-size:12px;background:transparent;"
            )
            self.generation_done.emit(result)
        else:
            self._status_lbl.setText(translate("✓  Terminé (mode démo — aucune clé fal.ai)"))

    def _on_failed(self, err: str):
        self._btn_generate.setEnabled(True)
        self._btn_generate.setText("▶▶  Lancer la file d'attente")
        self._progress.setValue(0)
        self._status_lbl.setText(f"✗  {err[:120]}")
        show_api_error(self, err)

    def _on_open_folder(self):
        """Dernier dossier de sortie, sinon la DESTINATION par défaut — le
        bouton fonctionne donc même avant toute génération."""
        folder = self._last_folder
        if not folder or not os.path.isdir(folder):
            from core.config import get_output_dir
            folder = get_output_dir()
            os.makedirs(folder, exist_ok=True)
        try:
            os.startfile(folder)
        except AttributeError:
            import subprocess
            subprocess.Popen(["xdg-open", folder])
