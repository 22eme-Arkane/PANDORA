"""
ui/dialog_room_variations.py — Variations d'une PIÈCE entière (toutes ses vues).

Depuis la page Décors, sur le bandeau d'une pièce (7 vues groupées par room_group),
le bouton « 🎲 Variations » ouvre cette fenêtre : on édite le prompt et on régénère
EN BLOC toutes les vues de la pièce (le groupe entier — pas vue par vue). Chaque
nouvelle image remplace l'aperçu de sa vue ; l'ancienne est conservée dans la
galerie du décor (variante). Le plan d'architecture est régénéré et repartagé.

Réutilise api.nano_banana.GenerateRoomViewsWorker (le même moteur 7 vues).
"""

import os

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, QProgressBar,
    QComboBox,
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread

from ui.styles import CP, PANDORA_STYLESHEET
from core.i18n import translate
import core.decors as decors_api

# Code de vue (worker) → libellé room_view stocké sur le décor.
_CODE_TO_RV = {
    "ensemble": "Ensemble", "avant": "Avant", "arriere": "Arrière",
    "gauche": "Gauche", "droite": "Droite", "sol": "Sol", "plafond": "Plafond",
}


class _PromptTranslateWorker(QThread):
    """Traduit le prompt (anglais → français) pour l'affichage éditable, en tâche de
    fond. Signal « done » (jamais « finished », qui masquerait le signal natif QThread)."""
    done = pyqtSignal(str)

    def __init__(self, text: str):
        super().__init__()
        self._text = text

    def run(self):
        try:
            from core.lang import translate_to_french
            self.done.emit(translate_to_french(self._text) or "")
        except Exception:
            self.done.emit("")


class RoomVariationsDialog(QDialog):
    """Régénère toutes les vues d'une pièce avec un prompt édité (variations)."""
    # NB : surtout PAS « done » — done() est une méthode native de QDialog
    # (appelée par reject()/la croix de fermeture) ; un signal du même nom la
    # masquerait → « native Qt signal is not callable » à la fermeture.
    created = pyqtSignal()   # émis quand des variations ont été créées

    def __init__(self, parent, room_group: str, decors: list):
        super().__init__(parent)
        self._room = room_group or "Décor"
        self._decors = list(decors or [])
        self._worker = None
        self._tr_worker = None      # traduction du prompt (anglais → français)
        self._orig_en = ""
        self._created = False

        self.setWindowTitle(f"{translate('Variations')} — {self._room}")
        self.setStyleSheet(PANDORA_STYLESHEET + f"QDialog{{background:{CP['bg1']};}}")
        self.setMinimumWidth(560)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 18, 20, 18)
        lay.setSpacing(12)

        title = QLabel("🎲  " + translate("Créer des variations de la pièce"))
        title.setStyleSheet(
            f"color:{CP['accent']};font-size:14px;font-weight:800;background:transparent;")
        lay.addWidget(title)

        views = [d.get("room_view", "") for d in self._decors if d.get("room_view")]
        sub = QLabel(
            translate("Régénère EN BLOC toutes les vues de la pièce")
            + f" ({len(self._decors)}) : " + (", ".join(views) if views else "—")
            + ".\n" + translate("L'ancienne image de chaque vue est conservée en variante."))
        sub.setWordWrap(True)
        sub.setStyleSheet(f"color:{CP['text_dim']};font-size:11px;background:transparent;")
        lay.addWidget(sub)

        lbl = QLabel(translate("Prompt (éditable) :"))
        lbl.setStyleSheet(f"color:{CP['text_secondary']};font-size:11px;background:transparent;")
        lay.addWidget(lbl)

        self._prompt = QTextEdit()
        self._prompt.setPlainText(self._base_prompt())
        self._prompt.setFixedHeight(120)
        self._prompt.setStyleSheet(
            f"QTextEdit{{background:{CP['bg3']};border:1px solid {CP['border']};"
            f"border-radius:6px;color:{CP['text_primary']};font-size:12px;padding:8px;}}"
            f"QTextEdit:focus{{border-color:{CP['accent']};}}")
        lay.addWidget(self._prompt)

        combo_ss = (
            f"QComboBox{{background:{CP['bg3']};border:1px solid {CP['border']};"
            f"border-radius:6px;color:{CP['text_primary']};font-size:11px;padding:0 8px;}}"
            f"QComboBox::drop-down{{border:none;width:20px;}}"
            f"QComboBox QAbstractItemView{{background:{CP['bg3']};border:1px solid {CP['border_bright']};"
            f"color:{CP['text_primary']};selection-background-color:{CP['accent_dim']};}}"
        )
        from core.config import load_config
        from core.image_engines import prompt_only_engine_choices, reference_engine_choices
        source = next((d for d in self._decors if d.get("room_view") == "Ensemble"),
                      self._decors[0] if self._decors else {})

        engines_row = QHBoxLayout()
        engines_row.addWidget(QLabel(translate("Image de départ")))
        self._model_combo = QComboBox()
        for key, label in prompt_only_engine_choices():
            self._model_combo.addItem(label, key)
        idx = self._model_combo.findData(
            source.get("image_model_key") or load_config().get("image_model", "nb2"))
        if idx >= 0:
            self._model_combo.setCurrentIndex(idx)
        self._model_combo.setStyleSheet(combo_ss)
        engines_row.addWidget(self._model_combo, 1)
        lay.addLayout(engines_row)
        # UNE entrée « ComfyUI » + la ligne Gabarit / Calcul (ui/comfy_choice).
        from ui.comfy_choice import attach_comfy
        attach_comfy(self._model_combo, "image", layout=lay, after=engines_row)

        refs_row = QHBoxLayout()
        refs_row.addWidget(QLabel(translate("Plan + raccords")))
        self._reference_model_combo = QComboBox()
        for key, label in reference_engine_choices():
            self._reference_model_combo.addItem(label, key)
        idx = self._reference_model_combo.findData(
            source.get("room_reference_model") or "nb2")
        if idx >= 0:
            self._reference_model_combo.setCurrentIndex(idx)
        self._reference_model_combo.setStyleSheet(combo_ss)
        refs_row.addWidget(self._reference_model_combo, 1)
        lay.addLayout(refs_row)

        engine_hint = QLabel(translate(
            "Le second moteur reprend l'image d'ensemble et le plan vu de dessus "
            "afin de préserver la même architecture dans les six vues."
        ))
        engine_hint.setWordWrap(True)
        engine_hint.setStyleSheet(
            f"color:{CP['text_dim']};font-size:9px;background:transparent;")
        lay.addWidget(engine_hint)

        self._progress = QProgressBar()
        self._progress.setRange(0, 100)
        self._progress.setVisible(False)
        self._progress.setFixedHeight(6)
        self._progress.setTextVisible(False)
        self._progress.setStyleSheet(
            f"QProgressBar{{background:{CP['bg3']};border:none;border-radius:3px;}}"
            f"QProgressBar::chunk{{background:{CP['accent']};border-radius:3px;}}")
        lay.addWidget(self._progress)

        self._status = QLabel("")
        self._status.setWordWrap(True)
        self._status.setStyleSheet(f"color:{CP['text_dim']};font-size:10px;background:transparent;")
        lay.addWidget(self._status)

        # Affiche le prompt en français (le prompt stocké est en anglais) — en tâche
        # de fond pour ne pas bloquer l'ouverture.
        self._maybe_translate_prompt()

        row = QHBoxLayout()
        row.addStretch()
        cancel = QPushButton(translate("Fermer"))
        cancel.setFixedHeight(34)
        cancel.setStyleSheet(
            f"QPushButton{{background:transparent;color:{CP['text_dim']};"
            f"border:1px solid {CP['border']};border-radius:8px;font-size:12px;padding:0 18px;}}"
            f"QPushButton:hover{{color:{CP['text_primary']};border-color:{CP['text_primary']};}}")
        cancel.clicked.connect(self.reject)
        self._btn_gen = QPushButton("🎲  " + translate("Générer les variations"))
        self._btn_gen.setFixedHeight(34)
        self._btn_gen.setStyleSheet(
            f"QPushButton{{background:{CP['accent']};color:#07080f;border:none;"
            f"border-radius:8px;font-size:12px;font-weight:700;padding:0 22px;}}"
            f"QPushButton:hover{{background:#6eded6;}}"
            f"QPushButton:disabled{{background:{CP['bg3']};color:{CP['text_dim']};}}")
        self._btn_gen.clicked.connect(self._on_generate)
        row.addWidget(cancel)
        row.addWidget(self._btn_gen)
        lay.addLayout(row)

    def _base_prompt(self) -> str:
        """Prompt de départ = celui de la vue d'ensemble, sinon le 1er décor."""
        ov = next((d for d in self._decors if d.get("room_view") == "Ensemble"), None)
        d = ov or (self._decors[0] if self._decors else {})
        from core.room_views import extract_base_prompt
        source = (d.get("room_base_prompt", "") or d.get("description", "")
                  or d.get("prompt", "") or self._room)
        return extract_base_prompt(source) or self._room

    # ── Affichage français du prompt (anglais stocké → français éditable) ─────────

    def _maybe_translate_prompt(self):
        """En app française, affiche le prompt en français (il est stocké en anglais).
        Traduction en tâche de fond → ouverture instantanée. La génération retraduit
        en anglais (GenerateRoomViewsWorker.translate_to_english)."""
        try:
            from core.i18n import get_lang
            if get_lang() != "fr":
                return
        except Exception:
            return
        base = self._prompt.toPlainText().strip()
        if not base:
            return
        self._orig_en = base
        self._status.setText(translate("Traduction du prompt en français…"))
        self._tr_worker = _PromptTranslateWorker(base)
        self._tr_worker.done.connect(self._on_prompt_translated)
        self.finished.connect(self._abandon_tr_worker)
        self._tr_worker.start()

    def _on_prompt_translated(self, fr: str):
        # Ne remplace QUE si l'utilisateur n'a rien modifié entre-temps (anti-clobber).
        try:
            if fr and self._prompt.toPlainText().strip() == self._orig_en:
                self._prompt.setPlainText(fr)
            self._status.setText("")
        except RuntimeError:
            pass   # dialogue déjà fermé

    def _abandon_tr_worker(self, *_):
        w = self._tr_worker
        # is_running() : appelé en fermeture, où l'objet C++ peut déjà être parti.
        from core.worker import abandon_thread, is_running
        if w and is_running(w):
            abandon_thread(w)

    # ── Génération ──────────────────────────────────────────────────────────────

    def _on_generate(self):
        prompt = self._prompt.toPlainText().strip()
        if not prompt:
            self._status.setText(translate("Écris un prompt."))
            return
        if self._worker is not None and self._worker.isRunning():
            return
        import core.style as style_api
        from api.nano_banana import GenerateRoomViewsWorker
        self._btn_gen.setEnabled(False)
        self._progress.setVisible(True)
        self._progress.setValue(0)
        self._status.setText(translate("Génération des variations…"))
        self._worker = GenerateRoomViewsWorker(
            base_prompt=prompt, decor_name=self._room,
            model_key=self._model_combo.currentData(),
            style_suffix=style_api.get_image_suffix(),
            reference_model_key=self._reference_model_combo.currentData(),
            category=next((d.get("category", "") for d in self._decors
                           if d.get("category")), ""))
        self._worker.progress.connect(lambda pct, msg: (self._progress.setValue(pct),
                                                        self._status.setText(translate(msg))))
        self._worker.views_finished.connect(self._on_done)
        self._worker.failed.connect(self._on_fail)
        self._worker.start()

    def _on_done(self, views: list):
        self._btn_gen.setEnabled(True)
        self._progress.setVisible(False)
        all_views = [v for v in (views or []) if v.get("path") and os.path.isfile(v["path"])]
        fp = next((v.get("path") for v in all_views if v.get("is_floor_plan")), "")
        by_rv = {d.get("room_view", ""): d for d in self._decors}
        n = 0
        for v in all_views:
            if v.get("is_floor_plan"):
                continue
            rv = _CODE_TO_RV.get(v.get("code", ""), v.get("label", ""))
            d = by_rv.get(rv)
            if not d:
                continue
            d = decors_api.get_decor(d.get("id", "")) or d
            gallery = [p for p in (d.get("generated_images") or []) if p and os.path.isfile(p)]
            old = d.get("image_path", "")
            if old and old not in gallery and os.path.isfile(old):
                gallery.append(old)        # ancienne image conservée en variante
            new_path = v["path"]
            if new_path not in gallery:
                gallery.append(new_path)
            d["image_path"] = new_path     # la variation devient l'aperçu courant
            d["generated_images"] = gallery
            d["prompt"] = self._prompt.toPlainText().strip() or d.get("prompt", "")
            d["room_base_prompt"] = self._prompt.toPlainText().strip()
            d["image_model_key"] = self._model_combo.currentData() or "nb2"
            d["room_reference_model"] = (
                self._reference_model_combo.currentData() or "nb2")
            if fp:
                d["floor_plan"] = fp
            decors_api.save_decor(d)
            n += 1
        if n:
            self._created = True
            self.created.emit()
            self._status.setText(translate("{n} vue(s) régénérée(s) en variations.").format(n=n))
        else:
            self._status.setText(
                translate("Aucune vue régénérée (mode mock sans clé fal.ai, ou échec)."))

    def _on_fail(self, err: str):
        self._btn_gen.setEnabled(True)
        self._progress.setVisible(False)
        self._status.setText(translate("Erreur :") + " " + str(err)[:160])
