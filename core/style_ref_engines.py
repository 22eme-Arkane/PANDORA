"""core/style_ref_engines.py — Moteurs qui COPIENT LE STYLE d'images de référence.

Recraft V4 Styles (22/11/2026) : les images jointes ne sont ni des sujets, ni un
canevas, elles fixent le style. D'où trois règles, réunies ici :
  - au moins une image, vérifiée AVANT tout appel payant (Recraft refuse sinon) ;
  - aucun suffixe photoréaliste de PANDORA, qui contredirait le style joint ;
  - sortie recadrée au format demandé (Recraft n'a que 14 tailles par palier).
"""

from __future__ import annotations

import os


def is_style_ref(key: str | None) -> bool:
    from core import image_engines as ie
    return bool(key) and bool(ie.ref_support(key).get("style_only"))


def existing(paths) -> list:
    return [p for p in (paths or []) if p and os.path.isfile(p)]


def missing_message(key: str | None, paths) -> str:
    """Message traduit s'il manque la référence obligatoire, "" sinon."""
    if not is_style_ref(key) or existing(paths):
        return ""
    from core import image_engines as ie
    from core.i18n import translate
    return translate(ie.ref_support(key)["missing"])


def encode(key: str | None, paths) -> list:
    """Data-URL des références, plafonnées ; [] pour tout autre moteur."""
    if not is_style_ref(key):
        return []
    from core import image_engines as ie
    data_url = ie.style_ref_encoder()
    return [data_url(p) for p in existing(paths)[:ie.ref_support(key)["max"]]]


# Consignes de mise en page SANS vocabulaire photographique.
DECOR_LINE = (
    "Wide establishing view showing the full environment, architecture, landscape or set. "
    "No people, no characters, no figures anywhere in the frame. No text."
)
DECOR_SHEET = (
    "Location reference sheet — ONE single image divided into a 2x2 grid showing THE EXACT "
    "SAME LOCATION from four angles: front, back, left side, right side. Identical "
    "architecture, materials, props and lighting in every panel. No text, no labels."
)
ITEM_LINE = (
    "A single isolated item, fully visible. No person, no scene. "
    "A garment, costume or wig keeps its worn shape with no visible person. No text."
)
VEHICLE_LINE = (
    "A single isolated vehicle, 3/4 front angle, fully visible. "
    "No driver, no road, no scene. No text."
)
PORTRAIT_LINES = {
    "sheet_5views": (
        "Character turnaround sheet — ONE single image containing 5 views of THE EXACT SAME "
        "character. Top row: full-body front, back, three-quarter left and three-quarter "
        "right views, framed from the neck down. Bottom center: the only close-up of the "
        "head. No text, no labels."
    ),
    "classic":   "A single character, head-and-shoulders or full-body framing. No text.",
    "editorial": "A single character, tight head-and-shoulders close-up. No text.",
    "action":    "A single character, full-body dynamic action pose. No text.",
    "duo":       "Two characters side by side, full-body front view, equal framing. No text.",
}


def crop_to(path: str, target: tuple) -> str:
    """Recadre au centre puis met à la taille demandée, sans étirer. Ne lève jamais :
    l'image est déjà payée."""
    try:
        from PIL import Image, ImageOps
        with Image.open(path) as im:
            if im.size == tuple(target):
                return path
            out = ImageOps.fit(im.convert("RGB"), tuple(target), Image.LANCZOS)
        out.save(path, "PNG")
    except Exception:
        pass
    return path
