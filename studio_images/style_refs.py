"""Images de référence de STYLE, encodées pour Recraft V4 Styles.

Limites Recraft (doc relue le 2026-11-22) : PNG, JPG ou WEBP, 20 Mo par image,
64 Mo au total ; pour les images d'entrée en général 16 MP, 4096 px de grand côté
et 256 px de petit côté. fal reçoit ces images en data-URL : on vise 2 Mo chacune
pour qu'une requête de dix images reste raisonnable.

Module autonome (ni core, ni Qt) : utilisé par le Studio Images, et par PANDORA
via core/style_ref_engines.
"""

import base64
import io
import os

MAX_BYTES = 2_000_000
MAX_SIDE = 4096
MAX_PIXELS = 16_000_000
MIN_SIDE = 256
RESIZED_SIDE = 2048

_MIME = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp"}


def data_url(path: str) -> str:
    """Data-URL conforme. Un fichier déjà conforme part tel quel ; sinon il est
    converti ou réduit, en gardant sa transparence. Lève si l'image est illisible."""
    from PIL import Image

    with open(path, "rb") as f:
        raw = f.read()
    try:
        img = Image.open(io.BytesIO(raw))
        img.load()
    except Exception as e:
        raise ValueError(f"Image de référence illisible : {os.path.basename(path)}") from e

    w, h = img.size
    # Le format est LU dans le fichier : une image téléchargée en « .png » est
    # souvent du WEBP, et l'extension mentirait sur le type envoyé.
    if (img.format in _MIME and len(raw) <= MAX_BYTES and max(w, h) <= MAX_SIDE
            and w * h <= MAX_PIXELS and min(w, h) >= MIN_SIDE
            and img.mode != "CMYK" and not getattr(img, "is_animated", False)):
        return f"data:{_MIME[img.format]};base64,{base64.b64encode(raw).decode()}"

    alpha = "A" in img.getbands() or "transparency" in img.info
    img = img.convert("RGBA" if alpha else "RGB")
    scale = min(1.0, RESIZED_SIDE / max(w, h))
    if min(w, h) * scale < MIN_SIDE:
        scale = min(MIN_SIDE / min(w, h), MAX_SIDE / max(w, h))
    while True:
        size = (max(1, round(w * scale)), max(1, round(h * scale)))
        buf = io.BytesIO()
        resized = img.resize(size, Image.LANCZOS)
        if alpha:
            resized.save(buf, "PNG")
        else:
            resized.save(buf, "JPEG", quality=92)
        if buf.tell() <= MAX_BYTES or min(size) * 0.8 < MIN_SIDE:
            mime = "image/png" if alpha else "image/jpeg"
            return f"data:{mime};base64,{base64.b64encode(buf.getvalue()).decode()}"
        scale *= 0.8
