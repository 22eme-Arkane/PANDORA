"""Export PDF des FICHES d'éléments : casting, décors, accessoires, véhicules, HMC.

Demande Matthieu (19/11/2026) : alimenter le dossier de production depuis le
bouton « Action » de chaque page, « comme l'export du storyboard ». Même rendu
que le pitch deck (core/pitch_deck) : Qt natif (QPdfWriter + QPainter), repère
logique 16:9 1600×900, aucune dépendance externe.

Structure du PDF : une couverture, une planche contact (8 fiches par page),
puis UNE PAGE PAR FICHE (image en grand + textes de production).
"""
from __future__ import annotations

import os
from datetime import datetime

from core.pitch_deck import (
    _PAGE_W, _PAGE_H, _C_BG, _C_CARD, _C_ACCENT, _C_TEXT, _C_SUB, _C_DIM,
)

# Libellés par sorte d'élément : (titre de couverture, singulier, pluriel).
KINDS = {
    "characters":  ("Casting", "personnage", "personnages"),
    "decors":      ("Décors", "décor", "décors"),
    "accessories": ("Accessoires", "accessoire", "accessoires"),
    "vehicles":    ("Véhicules", "véhicule", "véhicules"),
    "hmc":         ("HMC — Habillage, Maquillage, Coiffure", "élément HMC", "éléments HMC"),
}


def _tr(text: str) -> str:
    try:
        from core.i18n import translate
        return translate(text)
    except Exception:
        return text


def list_items(kind: str) -> list[dict]:
    """Fiches du projet courant pour une sorte d'élément (ordre de la page)."""
    if kind == "characters":
        import core.casting as m
        return m.list_characters()
    if kind == "decors":
        import core.decors as m
        return m.list_decors()
    if kind == "accessories":
        import core.accessories as m
        return m.list_accessories()
    if kind == "vehicles":
        import core.vehicles as m
        return m.list_vehicles()
    if kind == "hmc":
        import core.hmc as m
        return m.list_hmc_items()
    raise ValueError(f"sorte d'élément inconnue : {kind}")


def _image_of(item: dict) -> str:
    for key in ("image_path", "sheet_path", "thumbnail_path"):
        p = item.get(key) or ""
        if p and os.path.isfile(p):
            return p
    for p in item.get("generated_images") or []:
        if isinstance(p, dict):
            p = p.get("sheet") or p.get("portrait") or ""
        if p and os.path.isfile(p):
            return p
    return ""


def _char_names(ids) -> list[str]:
    if not ids:
        return []
    try:
        import core.casting as ca
        by_id = {c.get("id"): c.get("name", "") for c in ca.list_characters()}
    except Exception:
        return []
    return [by_id[i] for i in ids if by_id.get(i)]


def _subtitle(kind: str, item: dict) -> str:
    if kind == "characters":
        return _tr(item.get("role", "") or "")
    if kind == "hmc":
        return _tr(item.get("hmc_type", "") or "")
    return _tr(item.get("category", "") or "")


def _blocks(kind: str, item: dict) -> list[tuple[str, str]]:
    """Paragraphes de la fiche : [(intitulé, texte)], vides retirés."""
    out: list[tuple[str, str]] = []
    if kind == "characters":
        out.append((_tr("Description"), item.get("description", "")))
        out.append((_tr("Personnalité"), item.get("personality", "")))
        out.append((_tr("Description visuelle détaillée"), item.get("prompt", "")))
    else:
        out.append((_tr("Description"), item.get("prompt", "") or item.get("description", "")))
    names = _char_names(item.get("assigned_to"))
    if kind != "characters" and names:
        out.append((_tr("Personnages"), ", ".join(names)))
    return [(t, (v or "").strip()) for t, v in out if (v or "").strip()]


def _font(px: int, bold: bool = False, family: str = "Segoe UI"):
    """Police en PIXELS du repère logique 1600×900 : les tailles en points sont
    converties avec la résolution du QPdfWriter, PAS avec le repère setWindow, et
    les métriques ne correspondaient plus au dessin (textes coupés en bas)."""
    from PyQt6.QtGui import QFont
    f = QFont(family)
    f.setPixelSize(px)
    f.setBold(bold)
    return f


def _text(painter, rect, flags, text, px, color, bold=False, family="Segoe UI", elide=False):
    from PyQt6.QtGui import QColor
    from PyQt6.QtCore import Qt
    painter.setPen(QColor(color))
    painter.setFont(_font(px, bold, family))
    if elide:
        text = painter.fontMetrics().elidedText(text or "", Qt.TextElideMode.ElideRight, rect.width())
    painter.drawText(rect, flags, text or "")


def _draw_image_fit(painter, path: str, x: int, y: int, w: int, h: int, bg: str = _C_CARD):
    """Image ENTIÈRE (contain) centrée dans le rect, sur fond de carte."""
    from PyQt6.QtGui import QColor, QPixmap
    from PyQt6.QtCore import Qt, QRect, QRectF
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(bg))
    painter.drawRoundedRect(QRectF(x, y, w, h), 12, 12)
    pm = QPixmap(path) if path else QPixmap()
    if pm.isNull():
        _text(painter, QRect(x, y, w, h), Qt.AlignmentFlag.AlignCenter, _tr("Aucune image"), 22, _C_DIM)
        return
    pm = pm.scaled(w - 16, h - 16, Qt.AspectRatioMode.KeepAspectRatio,
                   Qt.TransformationMode.SmoothTransformation)
    painter.drawPixmap(int(x + (w - pm.width()) / 2), int(y + (h - pm.height()) / 2), pm)


def _draw_text_blocks(painter, blocks, x: int, y: int, w: int, h: int):
    """Intitulés + paragraphes ; la taille baisse jusqu'à ce que tout tienne."""
    from PyQt6.QtCore import Qt, QRect
    flags = int(Qt.TextFlag.TextWordWrap)
    head_px = 15

    def measure(px):
        painter.setFont(_font(head_px, True))
        hh = painter.fontMetrics().height()
        painter.setFont(_font(px))
        fm = painter.fontMetrics()
        return hh, [fm.boundingRect(QRect(0, 0, w, 100000), flags, t).height() for _l, t in blocks]

    for px in (21, 19, 17, 15, 14, 13, 12):
        hh, hs = measure(px)
        if sum(hh + 6 + bh + 22 for bh in hs) <= h:
            break
    cy = y
    for (label, text), bh in zip(blocks, hs):
        if cy + hh > y + h:
            break
        _text(painter, QRect(x, cy, w, hh), Qt.AlignmentFlag.AlignLeft, label.upper(), head_px, _C_ACCENT, True)
        cy += hh + 6
        avail = max(0, y + h - cy)
        _text(painter, QRect(x, cy, w, min(bh, avail)), flags, text, px, _C_SUB)
        cy += bh + 22


def _footer(painter, kind: str, project_name: str):
    from PyQt6.QtCore import Qt, QRect
    label = _tr(KINDS[kind][0])
    r = QRect(56, _PAGE_H - 44, _PAGE_W - 112, 26)
    _text(painter, r, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
          f"{project_name}  ·  {label}" if project_name else label, 15, _C_DIM)
    _text(painter, r, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, "PANDORA", 15, _C_DIM)


def _page_grid(kind: str, cards: list[dict], count_label: str, project_name: str):
    """Planche contact : 4 × 2 cartes, image ENTIÈRE (les planches de personnage
    ont plusieurs vues : un recadrage « cover » n'en montrait que les jambes)."""
    from PyQt6.QtCore import Qt, QRect

    def draw(painter):
        _text(painter, QRect(56, 30, _PAGE_W - 400, 60), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
              _tr(KINDS[kind][0]), 40, _C_TEXT, True)
        _text(painter, QRect(_PAGE_W - 356, 30, 300, 60), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
              count_label, 20, _C_ACCENT, family="Consolas")
        cols, gap, mx, top = 4, 24, 56, 108
        cw = (_PAGE_W - 2 * mx - (cols - 1) * gap) // cols
        ch = (_PAGE_H - top - 60 - gap) // 2
        img_h = ch - 64
        for i, c in enumerate(cards):
            r, k = divmod(i, cols)
            x, y = mx + k * (cw + gap), top + r * (ch + gap)
            _draw_image_fit(painter, c["img"], x, y, cw, img_h)
            _text(painter, QRect(x + 4, y + img_h + 6, cw - 8, 30),
                  Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, c["title"], 21, _C_TEXT, True, elide=True)
            _text(painter, QRect(x + 4, y + img_h + 36, cw - 8, 24),
                  Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, c["sub"], 16, _C_DIM, elide=True)
        _footer(painter, kind, project_name)
    return draw


def _page_sheet(kind: str, item: dict, index: int, total: int, project_name: str):
    from PyQt6.QtGui import QPixmap
    from PyQt6.QtCore import Qt, QRect

    img = _image_of(item)
    blocks = _blocks(kind, item)
    sub = _subtitle(kind, item)

    def draw(painter):
        mx, top = 56, 28
        _text(painter, QRect(mx, top, _PAGE_W - 2 * mx - 240, 58),
              Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
              item.get("name", "") or "—", 40, _C_TEXT, True, elide=True)
        _text(painter, QRect(_PAGE_W - mx - 240, top, 240, 58),
              Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
              f"{index:02d} / {total:02d}", 20, _C_ACCENT, family="Consolas")
        if sub:
            _text(painter, QRect(mx, top + 60, 900, 26), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                  sub.upper(), 17, _C_DIM)
        body_top = top + 100
        body_h = _PAGE_H - body_top - 60
        # Image paysage (décor, véhicule…) : en haut sur toute la largeur.
        # Image portrait ou carrée (planche de personnage) : à gauche.
        pm = QPixmap(img) if img else QPixmap()
        landscape = (not pm.isNull()) and pm.width() > pm.height() * 1.25
        if landscape:
            img_h = int(body_h * 0.70)
            _draw_image_fit(painter, img, mx, body_top, _PAGE_W - 2 * mx, img_h)
            _draw_text_blocks(painter, blocks, mx, body_top + img_h + 20,
                              _PAGE_W - 2 * mx, body_h - img_h - 20)
        else:
            img_w = 640
            _draw_image_fit(painter, img, mx, body_top, img_w, body_h)
            tx = mx + img_w + 40
            _draw_text_blocks(painter, blocks, tx, body_top, _PAGE_W - tx - mx, body_h)
        _footer(painter, kind, project_name)
    return draw


def _page_cover(kind: str, project_name: str, count: int, date_str: str):
    from PyQt6.QtCore import Qt, QRect

    title, sing, plur = KINDS[kind]
    C = Qt.AlignmentFlag.AlignCenter

    def draw(painter):
        _text(painter, QRect(0, 240, _PAGE_W, 40), C, _tr("FICHES DE PRODUCTION"), 24, _C_ACCENT, family="Consolas")
        _text(painter, QRect(80, 290, _PAGE_W - 160, 110), C, _tr(title), 76, _C_TEXT, True)
        if project_name:
            _text(painter, QRect(80, 410, _PAGE_W - 160, 56), C, project_name, 38, _C_SUB)
        label = f"{count} {_tr(plur if count > 1 else sing)}"
        _text(painter, QRect(0, 490, _PAGE_W, 34), C, f"{label}  ·  {date_str}" if date_str else label, 22, _C_DIM)
        _text(painter, QRect(0, _PAGE_H - 74, _PAGE_W, 34), C, "PANDORA", 22, _C_DIM)
    return draw


def build_pages(kind: str, items: list[dict], project_name: str = "", date_str: str = "") -> list:
    if kind not in KINDS:
        raise ValueError(f"sorte d'élément inconnue : {kind}")
    date_str = date_str or datetime.now().strftime("%d/%m/%Y")
    pages = [_page_cover(kind, project_name, len(items), date_str)]
    cards = [{"img": _image_of(it), "title": it.get("name", ""), "sub": _subtitle(kind, it)}
             for it in items]
    per = 8
    n_pages = (len(cards) + per - 1) // per
    for start in range(0, len(cards), per):
        count = f"{start // per + 1}/{n_pages}" if n_pages > 1 else f"{len(cards)}"
        pages.append(_page_grid(kind, cards[start:start + per], count, project_name))
    for i, it in enumerate(items, 1):
        pages.append(_page_sheet(kind, it, i, len(items), project_name))
    return pages


def export_sheets_pdf(out_path: str, kind: str, items: list[dict] | None = None,
                      project_name: str = "", date_str: str = "") -> str:
    """Écrit le PDF des fiches (16:9). Retourne out_path. Lève si rien à exporter."""
    from PyQt6.QtGui import QPdfWriter, QPainter, QColor, QPageSize, QPageLayout
    from PyQt6.QtCore import QSizeF, QMarginsF, QRect
    items = list_items(kind) if items is None else list(items)
    if not items:
        raise ValueError(_tr("Aucune fiche à exporter."))
    pages = build_pages(kind, items, project_name, date_str)
    writer = QPdfWriter(out_path)
    writer.setResolution(150)
    writer.setPageSize(QPageSize(QSizeF(320, 180), QPageSize.Unit.Millimeter,
                                 "fiches", QPageSize.SizeMatchPolicy.ExactMatch))
    writer.setPageMargins(QMarginsF(0, 0, 0, 0), QPageLayout.Unit.Millimeter)
    writer.setTitle(f"{project_name} — {KINDS[kind][0]}" if project_name else KINDS[kind][0])
    painter = QPainter(writer)
    painter.setWindow(0, 0, _PAGE_W, _PAGE_H)
    painter.setViewport(0, 0, writer.width(), writer.height())
    try:
        for i, draw in enumerate(pages):
            if i:
                writer.newPage()
            painter.fillRect(QRect(0, 0, _PAGE_W, _PAGE_H), QColor(_C_BG))
            draw(painter)
    finally:
        painter.end()
    return out_path
