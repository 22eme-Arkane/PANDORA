"""ui/dialog_center.py — Les fenêtres de message toujours centrées sur PANDORA.

Constat Matthieu (11/12/2026) : « le message disant que la vidéo a été générée
s'affiche tout en haut à gauche au lieu d'être centré ». Une QMessageBox se place
d'après son parent ; quand celui-ci est un onglet caché (génération terminée
pendant qu'on regarde une autre page) ou absent, Windows la pose dans le coin.

`install()` (main.py, avant le premier widget) : à l'affichage de chaque
QMessageBox, elle est recentrée sur la fenêtre de PANDORA (celle de son parent si
elle est visible, sinon la fenêtre active, sinon l'écran principal).
"""
from __future__ import annotations

from PyQt6.QtCore import QEvent, QObject
from PyQt6.QtWidgets import QApplication, QMessageBox, QWidget


def anchor_for(box: QWidget) -> QWidget | None:
    """La fenêtre sur laquelle centrer `box` : celle du parent si elle est visible,
    sinon la fenêtre active de l'application (jamais la boîte elle-même)."""
    parent = box.parentWidget()
    win = parent.window() if parent is not None else None
    if win is not None and win is not box and win.isVisible() and not win.isMinimized():
        return win
    active = QApplication.activeWindow()
    if active is not None and active is not box and active.isVisible():
        return active
    return None


def center(box: QWidget) -> None:
    """Place le centre de `box` sur celui de sa fenêtre d'ancrage (ou de l'écran)."""
    anchor = anchor_for(box)
    if anchor is not None:
        target = anchor.frameGeometry().center()
    else:
        screen = box.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        target = screen.availableGeometry().center()
    geo = box.frameGeometry()
    geo.moveCenter(target)
    box.move(geo.topLeft())


class _Centerer(QObject):
    def eventFilter(self, obj, event):                    # noqa: N802
        try:
            if event.type() == QEvent.Type.Show and isinstance(obj, QMessageBox):
                center(obj)
        except Exception:
            pass
        return False


_FILTER: _Centerer | None = None


def install() -> bool:
    """Branche le recentrage sur toute l'application (une fois)."""
    global _FILTER
    app = QApplication.instance()
    if app is None:
        return False
    if _FILTER is None:
        _FILTER = _Centerer(app)
        app.installEventFilter(_FILTER)
    return True
