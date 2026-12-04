"""ui/external_banner.py — Bandeau sous le choix du moteur.

Dès qu'un moteur qui dépend d'un module externe (core/externals) est
sélectionné, le bandeau sonde le module hors du thread de l'interface et,
s'il manque quelque chose, le dit sans bloquer : « ComfyUI Desktop n'est pas
installé sur cet ordinateur — PANDORA peut l'installer. » avec un bouton qui
ouvre la fenêtre du module (ui/dialog_external). Rien n'apparaît pour les
moteurs fal, ni quand le module est prêt.

Composant NEUTRE : les deux Studios et les deux onglets Moteurs l'insèrent
tel quel et appellent `set_engine(clé)` à chaque changement de moteur.

AIODOS (04/12/2026, constat de Matthieu) : un moteur qui passe par AIODOS (ses
modèles, ou un gabarit ComfyUI quand le Calcul est AIODOS) fait parler le bandeau
d'AIODOS — installer, lancer, demander l'accès, accepter une licence — et jamais
de ComfyUI (core/aiodos_advice). Un gabarit de génération ComfyUI calculé sur ce
PC (« comfy_gen:… ») annonce les fichiers de modèle qui lui manquent.
"""

from __future__ import annotations

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton

from core import externals as _ex
from core.i18n import translate
from ui.styles import CP

_AMBER = "#f0b429"
_AIODOS = "aiodos"


class _AiodosProbe(QThread):
    """L'état d'AIODOS, relu hors du thread de l'interface (le client peut attendre
    une connexion), puis le conseil pour ce moteur."""
    result = pyqtSignal(str, object)

    def __init__(self, engine: str, parent=None):
        super().__init__(parent)
        self._engine = engine

    def run(self):
        try:
            from core import aiodos as _ad
            from core import aiodos_advice as _adv
            st = _ad.status(max_age=0)
            if str(self._engine).startswith("aiodos:") and st.state == "ready":
                from core import aiodos_native as _an
                _an.models("video", refresh=True)
            self.result.emit(self._engine, _adv.advice(self._engine, st))
        except Exception as e:                       # jamais d'exception hors du fil
            self.result.emit(self._engine, ("AIODOS : " + str(e), "open:applications"))


class _AiodosAction(QThread):
    """Lancer AIODOS, ou le ramener sur une page — bloquant, donc hors interface."""
    done = pyqtSignal()

    def __init__(self, action: str, parent=None):
        super().__init__(parent)
        self._action = action

    def run(self):
        try:
            from core import aiodos as _ad
            if self._action == "launch":
                _ad.launch()
            else:
                parts = self._action.split(":")
                _ad.client().open_in_aiodos(parts[1] if len(parts) > 1 else "applications",
                                            parts[2] if len(parts) > 2 else None)
        except Exception:
            pass
        finally:
            self.done.emit()


class ExternalBanner(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._key = ""
        self._engine = ""
        self._action = ""
        self._status: _ex.Status | None = None
        self._worker = None
        self.setStyleSheet(
            f"QFrame{{background:rgba(240,180,41,0.08);border:1px solid rgba(240,180,41,0.55);"
            f"border-radius:6px;}}")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 8, 12, 8)
        lay.setSpacing(10)
        self._lbl = QLabel("")
        self._lbl.setWordWrap(True)
        self._lbl.setStyleSheet(f"color:{_AMBER};font-size:11px;font-weight:600;background:transparent;border:none;")
        lay.addWidget(self._lbl, 1)
        self._btn = QPushButton(translate("Installer / Guide…"))
        self._btn.setFixedHeight(30)
        self._btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn.setStyleSheet(
            f"QPushButton{{background:{_AMBER};border:none;border-radius:6px;color:#0c0e1a;"
            f"font-size:11px;font-weight:700;padding:0 14px;}}"
            f"QPushButton:hover{{background:rgba(240,180,41,0.85);}}")
        self._btn.clicked.connect(self._open)
        lay.addWidget(self._btn)
        self.setVisible(False)

    # ── API ──────────────────────────────────────────────────────────────────

    def set_engine(self, engine_key: str):
        """Le moteur sélectionné (ou son chemin de calcul) vient de changer."""
        from core import aiodos_advice as _adv
        self._engine = str(engine_key or "")
        if _adv.uses_aiodos(self._engine):
            self._key, self._status = _AIODOS, None
            self.refresh()
            return
        if self._engine.startswith("comfy_gen:"):
            engine_key = "comfy"                     # même module : ComfyUI de ce PC
        ext = _ex.for_engine(engine_key or "")
        if ext is None:
            self._key, self._status = "", None
            self.setVisible(False)
            return
        if ext.key != self._key:
            self._status = None
        self._key = ext.key
        self.refresh()

    def refresh(self):
        if not self._key:
            return
        if self._key == _AIODOS:
            self._worker = _AiodosProbe(self._engine, self)
            self._worker.result.connect(self._on_aiodos)
            self._worker.start()
            return
        from api.external_install import ExternalStatusWorker
        self._worker = ExternalStatusWorker([self._key], self)
        self._worker.result.connect(self._on_status)
        self._worker.start()

    # ── Slots ────────────────────────────────────────────────────────────────

    def _on_aiodos(self, engine: str, found):
        if self._key != _AIODOS or engine != self._engine or self.sender() is not self._worker:
            return
        if not found:
            self.setVisible(False)
            return
        from core import aiodos_advice as _adv
        text, self._action = found
        self._mode = "aiodos"
        self._lbl.setText("⚠  " + text)
        self._btn.setText(_adv.button_text(self._action))
        self._btn.setEnabled(True)
        self.setVisible(True)

    def _template_missing(self) -> list:
        """Les fichiers de modèle qui manquent au gabarit de génération choisi."""
        if not self._engine.startswith("comfy_gen:"):
            return []
        try:
            from core import comfy_gen as _g
            return _g.missing_here(_g.template_name(self._engine))
        except Exception:
            return []

    def _on_status(self, key: str, st):
        if key != self._key or self.sender() is not self._worker:
            return                                  # résultat d'un moteur précédent
        self._status = st
        missing_tpl = self._template_missing() if st.installed else []
        if st.ready and not missing_tpl:
            self.setVisible(False)
            return
        name = _ex.EXTERNALS[key].name
        self._mode = "dialog"
        if not st.installed:
            text = f"{name} " + translate("n'est pas installé sur cet ordinateur") + " — " + translate("PANDORA peut l'installer.")
            self._btn.setText(translate("Installer / Guide…"))
        elif not st.running:
            # Installé mais arrêté : UN clic le lance (plus de fenêtre à traverser) ;
            # la génération le lancera d'ailleurs toute seule (ui/external_autostart).
            text = f"{name} " + translate("est installé mais ne tourne pas") + " — " + translate("PANDORA le lancera au moment de générer.")
            self._btn.setText("▶  " + translate("Lancer maintenant"))
            self._mode = "launch"
        elif missing_tpl:
            from core import comfy_gen as _g
            title = (_g.describe(self._engine) or {}).get("title") or _g.template_name(self._engine)
            text = (translate("{name} n'est pas encore installé sur ce PC : {n} fichier(s) de "
                              "modèle à télécharger.").format(name=title, n=len(missing_tpl)))
            self._btn.setText("⬇  " + translate("Télécharger les modèles…"))
        else:
            text = f"{name} " + translate("tourne — il manque des fichiers de modèle") + f" ({len(st.missing)})."
            self._btn.setText(translate("Télécharger / Guide…"))
        self._lbl.setText("⚠  " + text)
        self.setVisible(True)

    def _open(self):
        if not self._key:
            return
        if getattr(self, "_mode", "") == "aiodos":
            self._aiodos_action()
            return
        if getattr(self, "_mode", "dialog") == "launch":
            from ui.external_autostart import ensure_ready
            if ensure_ready(self._key, self):
                self.setVisible(False)
                return
            self.refresh()
            return
        from ui.dialog_external import ExternalDialog
        tpl = ""
        if self._engine.startswith("comfy_gen:"):
            from core import comfy_gen as _g
            tpl = _g.template_name(self._engine)
        dlg = ExternalDialog(self._key, self, status=self._status, template=tpl)
        dlg.exec()
        self.refresh()

    def _aiodos_action(self):
        act = self._action
        if act in ("download", "update"):
            from PyQt6.QtCore import QUrl
            from PyQt6.QtGui import QDesktopServices
            from core import aiodos as _ad
            QDesktopServices.openUrl(QUrl(_ad.DOWNLOAD_URL))
            return
        if act in ("connect", "upgrade"):
            from core import aiodos as _ad
            from ui.aiodos_panel import AiodosConnectDialog
            AiodosConnectDialog(self, upgrade=(act == "upgrade")).exec()
            _ad.forget_status()
            self.refresh()
            return
        # « launch » ou « open:… » : bloquant, dans un fil ; l'état est relu après.
        self._btn.setEnabled(False)
        if act == "launch":
            self._lbl.setText("⏳  " + translate("Lancement d'AIODOS…"))
        self._act_worker = _AiodosAction(act, self)
        self._act_worker.done.connect(self._after_action)
        self._act_worker.start()

    def _after_action(self):
        self._btn.setEnabled(True)
        try:
            from core import aiodos as _ad
            _ad.forget_status()
        except Exception:
            pass
        self.refresh()
