"""Entrée « Exporter les fiches en PDF » du bouton Action des pages éléments
(Castings, Décors, Accessoires, Véhicules, HMC) — demande Matthieu 19/11/2026.

Même parcours que l'export du storyboard : choix du fichier, écriture, puis
proposition d'ouvrir le PDF. Le dessin des pages vit dans core/element_sheets.
"""
from __future__ import annotations

import os

from PyQt6.QtWidgets import QPushButton

from core.i18n import translate

EXPORT_LABEL = "⇩  Exporter les fiches en PDF"


def make_export_button(parent, kind: str) -> QPushButton:
    """Bouton source (caché par make_actions_menu_button) qui lance l'export."""
    btn = QPushButton(EXPORT_LABEL)
    btn.setToolTip(translate("Exporte toutes les fiches de la page dans un PDF pour le dossier de production"))
    btn.clicked.connect(lambda: export_sheets_dialog(parent, kind))
    return btn


def export_sheets_dialog(parent, kind: str) -> str:
    """Demande le fichier, écrit le PDF et propose de l'ouvrir. Retourne le chemin ('' si rien)."""
    from PyQt6.QtWidgets import QFileDialog, QMessageBox
    import core.element_sheets as es

    title = translate("Exporter les fiches")
    try:
        items = es.list_items(kind)
    except Exception as e:
        QMessageBox.critical(parent, translate("Erreur"), translate("Échec de l'export :") + f" {e}")
        return ""
    if not items:
        QMessageBox.information(parent, title, translate("Aucune fiche à exporter."))
        return ""
    try:
        import core.context as _ctx
        proj_name = _ctx.get_project_name() or ""
    except Exception:
        proj_name = ""
    safe = "".join(c for c in (proj_name or "PANDORA") if c.isalnum() or c in " -_").strip() or "PANDORA"
    label = translate(es.KINDS[kind][0]).split(" — ")[0]
    default_path = os.path.join(os.path.expanduser("~"), f"{safe} - {translate('fiches')} {label}.pdf")
    path, _sel = QFileDialog.getSaveFileName(parent, title, default_path, "PDF (*.pdf)")
    if not path:
        return ""
    if not path.lower().endswith(".pdf"):
        path += ".pdf"
    try:
        written = es.export_sheets_pdf(path, kind, items, project_name=proj_name)
    except Exception as e:
        QMessageBox.critical(parent, translate("Erreur"), translate("Échec de l'export :") + f" {e}")
        return ""
    if QMessageBox.question(
            parent, title,
            translate("Fiches exportées ✓") + "\n\n" + translate("L'ouvrir ?"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
    ) == QMessageBox.StandardButton.Yes:
        try:
            from PyQt6.QtGui import QDesktopServices
            from PyQt6.QtCore import QUrl
            QDesktopServices.openUrl(QUrl.fromLocalFile(written))
        except Exception:
            pass
    return written
