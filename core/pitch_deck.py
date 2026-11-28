"""
core/pitch_deck.py — Export d'un DOSSIER DE PRÉSENTATION (pitch deck) depuis le
storyboard PANDORA.

Génère un fichier HTML autonome (images encodées en base64 → aucun fichier
externe, aucune dépendance nouvelle) au thème cinéma PANDORA, structuré comme un
deck de présentation pour commanditaires / investisseurs :

    Couverture · Casting · Décors · Découpage plan par plan

Le fichier s'ouvre dans n'importe quel navigateur et s'imprime proprement en PDF
(Ctrl+P → « Enregistrer au format PDF ») — chaque section démarre sur une page.

Module PUR : ne dépend PAS de PyQt (testable headless). Les images sont
redimensionnées via Pillow (déjà une dépendance) pour garder le fichier léger ;
si Pillow échoue sur une image, celle-ci est simplement omise.
"""

import base64
import html as _html
import io
import os


# ── Encodage / vignettes ──────────────────────────────────────────────────────

def _img_data_uri(path: str, max_px: int = 520, quality: int = 82) -> str:
    """Charge une image locale, la redimensionne (côté max = max_px) et renvoie
    une data-URI JPEG base64. Retourne '' si le fichier est absent/illisible."""
    if not path or not os.path.isfile(path):
        return ""
    try:
        from PIL import Image
        with Image.open(path) as im:
            im = im.convert("RGB")
            w, h = im.size
            scale = min(1.0, float(max_px) / float(max(w, h) or 1))
            if scale < 1.0:
                im = im.resize((max(1, int(w * scale)), max(1, int(h * scale))))
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=quality)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"
    except Exception:
        return ""


def _esc(text) -> str:
    return _html.escape(str(text or "").strip())


def _fmt_duration(total_s: float) -> str:
    total = int(round(total_s))
    m, s = divmod(total, 60)
    return f"{m} min {s:02d} s" if m else f"{s} s"


# ── i18n minimal (le module reste pur — pas d'import UI) ──────────────────────

_L = {
    "fr": {
        "deck":      "Dossier de présentation",
        "casting":   "Casting",
        "decors":    "Décors",
        "breakdown": "Découpage",
        "shots":     "plans",
        "total":     "durée totale",
        "seq":       "Séquence",
        "no_title":  "Sans titre",
        "made":      "Généré avec PANDORA",
        "mood":      "Storyboard — ambiance",
    },
    "en": {
        "deck":      "Pitch deck",
        "casting":   "Cast",
        "decors":    "Locations",
        "breakdown": "Shot breakdown",
        "shots":     "shots",
        "total":     "total runtime",
        "seq":       "Sequence",
        "no_title":  "Untitled",
        "made":      "Made with PANDORA",
        "mood":      "Storyboard — mood",
    },
}


# ── Construction HTML ─────────────────────────────────────────────────────────

_CSS = """
* { box-sizing: border-box; }
body { margin: 0; background: #0c0e1a; color: #e8e9f2;
       font-family: 'Segoe UI', system-ui, -apple-system, Arial, sans-serif; }
.slide { min-height: 100vh; padding: 56px 64px; page-break-after: always;
         border-bottom: 1px solid rgba(124,107,255,0.15); }
.slide:last-child { page-break-after: auto; }
.cover { display: flex; flex-direction: column; justify-content: center; align-items: center;
         text-align: center; background:
         radial-gradient(1200px 600px at 50% 20%, rgba(124,107,255,0.20), transparent 70%), #0c0e1a; }
.brand { letter-spacing: 8px; font-size: 14px; color: #7c6bff; font-weight: 700; margin-bottom: 24px; }
.cover h1 { font-size: 52px; font-weight: 800; margin: 0 0 12px; line-height: 1.1; max-width: 900px; }
.cover .sub { font-size: 17px; color: #a9abc4; margin-bottom: 40px; }
.cover .meta { font-size: 13px; color: #6f7290; font-family: 'Consolas', monospace; }
.sec-title { display: flex; align-items: baseline; gap: 14px; margin: 0 0 28px; }
.sec-title h2 { font-size: 30px; font-weight: 800; margin: 0; }
.sec-title .count { font-size: 13px; color: #7c6bff; font-family: 'Consolas', monospace; }
.grid { display: grid; gap: 20px; }
.grid.people { grid-template-columns: repeat(4, 1fr); }
.grid.locs   { grid-template-columns: repeat(3, 1fr); }
.grid.shots  { grid-template-columns: repeat(2, 1fr); }
.card { background: #14162b; border: 1px solid rgba(124,107,255,0.16);
        border-radius: 12px; overflow: hidden; }
.card img { width: 100%; display: block; object-fit: cover; background: #0a0b16; }
.people .card img { aspect-ratio: 3/4; }
.locs   .card img { aspect-ratio: 16/9; }
.shots  .card img { aspect-ratio: 16/9; }
.card .noimg { width: 100%; aspect-ratio: 16/9; display: flex; align-items: center;
        justify-content: center; color: #444a6b; font-size: 12px; background: #0a0b16; }
.card .body { padding: 12px 14px; }
.card .name { font-size: 14px; font-weight: 700; margin: 0 0 3px; }
.card .role { font-size: 11px; color: #8a8dab; }
.shot-head { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }
.badge { background: #7c6bff; color: #07080f; border-radius: 4px; font-size: 10px;
         font-weight: 800; padding: 2px 8px; font-family: 'Consolas', monospace; }
.shot-title { font-size: 14px; font-weight: 700; }
.shot-meta { font-size: 11px; color: #8a8dab; line-height: 1.6; }
.shot-meta b { color: #a9abc4; font-weight: 600; }
.seq-label { font-size: 12px; letter-spacing: 2px; color: #7c6bff; font-weight: 700;
             margin: 26px 0 12px; text-transform: uppercase; }
.foot { text-align: center; color: #4a4f70; font-size: 11px; margin-top: 40px; }
@media print {
  html, body { background: #0c0e1a !important;
               -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .slide { min-height: auto; }
}
"""


def build_pitch_deck_html(project: dict, shots: list, characters: list,
                          decors: list, lang: str = "fr",
                          date_str: str = "") -> str:
    """Assemble le HTML complet du deck. Fonction PURE (données → chaîne)."""
    t = _L.get(lang, _L["fr"])
    project = project or {}
    shots = shots or []
    characters = characters or []
    decors = decors or []

    title = _esc(project.get("name") or project.get("title") or t["no_title"])
    total_dur = sum(float(s.get("duration", 0) or 0) for s in shots)

    parts: list[str] = []
    parts.append(
        f"<!DOCTYPE html><html lang='{lang}'><head><meta charset='utf-8'>"
        f"<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<title>{title} — {_esc(t['deck'])}</title><style>{_CSS}</style></head><body>"
    )

    # ── Couverture ────────────────────────────────────────────────────────────
    meta_bits = [f"{len(shots)} {t['shots']}", f"{t['total']} {_fmt_duration(total_dur)}"]
    if date_str:
        meta_bits.append(_esc(date_str))
    parts.append(
        "<section class='slide cover'>"
        "<div class='brand'>P A N D O R A</div>"
        f"<h1>{title}</h1>"
        f"<div class='sub'>{_esc(t['deck'])}</div>"
        f"<div class='meta'>{'  ·  '.join(meta_bits)}</div>"
        "</section>"
    )

    # ── Casting ─────────────────────────────────────────────────────────────────
    if characters:
        cards = []
        for c in characters:
            uri = _img_data_uri(c.get("image_path", ""), max_px=440)
            img = (f"<img src='{uri}'>" if uri
                   else "<div class='noimg'>—</div>")
            role = _esc(c.get("role", ""))
            role_html = f"<div class='role'>{role}</div>" if role else ""
            cards.append(
                f"<div class='card'>{img}<div class='body'>"
                f"<div class='name'>{_esc(c.get('name', ''))}</div>{role_html}</div></div>"
            )
        parts.append(
            "<section class='slide'>"
            f"<div class='sec-title'><h2>{_esc(t['casting'])}</h2>"
            f"<span class='count'>{len(characters)}</span></div>"
            f"<div class='grid people'>{''.join(cards)}</div></section>"
        )

    # ── Décors ──────────────────────────────────────────────────────────────────
    if decors:
        cards = []
        for d in decors:
            uri = _img_data_uri(d.get("image_path", ""), max_px=560)
            img = (f"<img src='{uri}'>" if uri
                   else "<div class='noimg'>—</div>")
            cards.append(
                f"<div class='card'>{img}<div class='body'>"
                f"<div class='name'>{_esc(d.get('name', ''))}</div></div></div>"
            )
        parts.append(
            "<section class='slide'>"
            f"<div class='sec-title'><h2>{_esc(t['decors'])}</h2>"
            f"<span class='count'>{len(decors)}</span></div>"
            f"<div class='grid locs'>{''.join(cards)}</div></section>"
        )

    # ── Découpage plan par plan (groupé par séquence) ───────────────────────────
    if shots:
        body: list[str] = [
            "<section class='slide'>"
            f"<div class='sec-title'><h2>{_esc(t['breakdown'])}</h2>"
            f"<span class='count'>{len(shots)} {_esc(t['shots'])}</span></div>"
        ]
        cur_seq = object()   # sentinelle pour détecter le changement de séquence
        open_grid = False
        for s in shots:
            seq = s.get("seq_name", "") or ""
            if seq != cur_seq:
                cur_seq = seq
                if open_grid:
                    body.append("</div>")
                if seq:
                    body.append(f"<div class='seq-label'>{_esc(t['seq'])} — {_esc(seq)}</div>")
                body.append("<div class='grid shots'>")
                open_grid = True
            uri = _img_data_uri(s.get("image_path", ""), max_px=560)
            img = (f"<img src='{uri}'>" if uri
                   else "<div class='noimg'>—</div>")
            chars = ", ".join(s.get("character_names", []) or [])
            decor = _esc(s.get("decor_name", ""))
            dur = float(s.get("duration", 0) or 0)
            meta_lines = []
            if decor:
                meta_lines.append(f"<b>{_esc(t['decors'])[:-1] if lang=='fr' else 'Location'}:</b> {decor}")
            if chars:
                meta_lines.append(f"<b>{_esc(t['casting'])}:</b> {_esc(chars)}")
            meta_lines.append(f"<b>⏱</b> {dur:.0f}s")
            body.append(
                f"<div class='card'>{img}<div class='body'>"
                f"<div class='shot-head'><span class='badge'>P{_esc(s.get('number', '?'))}</span>"
                f"<span class='shot-title'>{_esc(s.get('scene_title', ''))}</span></div>"
                f"<div class='shot-meta'>{'<br>'.join(meta_lines)}</div>"
                f"</div></div>"
            )
        if open_grid:
            body.append("</div>")
        body.append(f"<div class='foot'>{_esc(t['made'])}</div></section>")
        parts.append("".join(body))

    parts.append("</body></html>")
    return "".join(parts)


def _gather_deck_data(project, shots, characters, decors, lang):
    """Complète les données manquantes depuis le projet courant. Retourne
    (project, shots, characters, decors, lang)."""
    if lang is None:
        try:
            from core.i18n import get_lang
            lang = get_lang()
        except Exception:
            lang = "fr"
    if project is None:
        try:
            import core.context as _ctx
            project = {"name": _ctx.get_project_name()} if hasattr(_ctx, "get_project_name") else {}
        except Exception:
            project = {}
    if shots is None:
        try:
            import core.storyboard as _sb
            shots = _sb.list_shots()
        except Exception:
            shots = []
    if characters is None:
        try:
            import core.casting as _ca
            characters = _ca.list_characters()
        except Exception:
            characters = []
    if decors is None:
        try:
            import core.decors as _dc
            decors = _dc.list_decors()
        except Exception:
            decors = []
    return project, shots, characters, decors, (lang or "fr")


def export_pitch_deck(out_path: str, project: dict | None = None,
                      shots: list | None = None, characters: list | None = None,
                      decors: list | None = None, lang: str | None = None,
                      date_str: str = "") -> str:
    """Rassemble les données du projet courant (si non fournies), construit le
    deck et l'écrit dans out_path (.html). Retourne le chemin écrit.

    Les paramètres explicites priment (utile pour les tests headless)."""
    project, shots, characters, decors, lang = _gather_deck_data(
        project, shots, characters, decors, lang)
    html_str = build_pitch_deck_html(project, shots, characters, decors,
                                     lang=lang, date_str=date_str)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_str)
    return out_path


# ── Rendu Qt natif : PDF + images PNG (aucune dépendance externe) ─────────────
# QPainter dessine chaque page dans un repère LOGIQUE 16:9 (1600×900) ; le même
# code de dessin sert au PDF (QPdfWriter, via setWindow/setViewport) et aux PNG
# (QImage). Pas de moteur HTML requis (reportlab/WebEngine absents du build).

_PAGE_W, _PAGE_H = 1600, 900
_C_BG, _C_CARD, _C_ACCENT = "#0c0e1a", "#14162b", "#7c6bff"
_C_TEXT, _C_SUB, _C_DIM    = "#e8e9f2", "#a9abc4", "#8a8dab"


def _scaled_pixmap(path: str, w: int, h: int):
    """QPixmap rognée pour remplir w×h (cover), ou None si illisible."""
    from PyQt6.QtGui import QPixmap
    from PyQt6.QtCore import Qt
    if not path or not os.path.isfile(path):
        return None
    pm = QPixmap(path)
    if pm.isNull():
        return None
    return pm.scaled(w, h, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                     Qt.TransformationMode.SmoothTransformation)


def _qf(family: str, pt: float, bold: bool = False):
    """Police en PIXELS du repère logique 1600×900 (taille visuelle d'avant conservée).

    Les tailles en POINTS étaient converties avec la résolution du QPdfWriter (150 dpi),
    pas avec le repère setWindow, alors que QFontMetrics mesurait à 96 dpi : le texte
    dessiné était plus grand que le texte mesuré, d'où les titres coupés en bas
    (« Casting », « Décors », « Séquence 8 ») et les descriptions arrêtées en plein
    mot (constat Matthieu, 19/11/2026). En pixels, mesure et dessin coïncident."""
    from PyQt6.QtGui import QFont
    f = QFont(family)
    f.setPixelSize(max(6, round(pt * 1.76)))
    f.setBold(bold)
    return f


def _draw_fit_image(painter, path, x, y, w, h, bg="#0a0b16", cover=False):
    """Image ENTIÈRE (contain) centrée dans le cadre — ou couvrante si `cover`."""
    from PyQt6.QtGui import QColor, QPixmap
    from PyQt6.QtCore import Qt, QRectF
    painter.fillRect(QRectF(x, y, w, h), QColor(bg))
    pm = QPixmap(path) if path and os.path.isfile(path) else None
    if pm is None or pm.isNull():
        painter.setPen(QColor(_C_DIM))
        painter.setFont(_qf("Segoe UI", 12))
        painter.drawText(QRectF(x, y, w, h), Qt.AlignmentFlag.AlignCenter, "—")
        return
    mode = (Qt.AspectRatioMode.KeepAspectRatioByExpanding if cover
            else Qt.AspectRatioMode.KeepAspectRatio)
    pm = pm.scaled(int(w), int(h), mode, Qt.TransformationMode.SmoothTransformation)
    painter.save()
    painter.setClipRect(QRectF(x, y, w, h))
    painter.drawPixmap(int(x + (w - pm.width()) / 2), int(y + (h - pm.height()) / 2), pm)
    painter.restore()


def _fit_text(painter, rect, text, pt_max, pt_min=7.0, bold=False, color=None):
    """Texte en retour à la ligne qui TIENT dans `rect` : la taille baisse jusqu'à ce que
    tout entre ; au plancher seulement, on coupe au dernier mot qui tient, avec « … »."""
    from PyQt6.QtGui import QColor
    from PyQt6.QtCore import Qt, QRectF
    flags = int(Qt.TextFlag.TextWordWrap | Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    text = text or ""
    r = QRectF(rect)
    pt = pt_max
    while True:
        painter.setFont(_qf("Segoe UI", pt, bold))
        br = painter.fontMetrics().boundingRect(r.toRect(), flags, text)
        if br.height() <= r.height() or pt <= pt_min:
            break
        pt -= 0.5
    if br.height() > r.height():
        words = text.split()
        while words:
            words.pop()
            t = " ".join(words) + " …"
            if painter.fontMetrics().boundingRect(r.toRect(), flags, t).height() <= r.height():
                text = t
                break
    if color:
        painter.setPen(QColor(color))
    painter.drawText(r, flags, text)


def _draw_card(painter, x, y, w, h, img_path, title, subtitle, img_ratio=0.62):
    """Carte : l'image ENTIÈRE en haut (une planche de personnage a plusieurs vues :
    recadrée, on n'en voyait que les jambes), puis le titre sur deux lignes au besoin
    et le sous-titre."""
    from PyQt6.QtGui import QColor
    from PyQt6.QtCore import Qt, QRectF
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(_C_CARD))
    painter.drawRoundedRect(QRectF(x, y, w, h), 12, 12)
    img_h = int(h * img_ratio)
    _draw_fit_image(painter, img_path, x + 1, y + 1, w - 2, img_h - 2)
    tx, tw = x + 12, w - 24
    ty = y + img_h + 6
    text_h = h - img_h - 10
    # Le sous-titre garde toujours une ligne (~26 px) ; le titre prend le reste (2 lignes max).
    title_h = max(26, min(52, text_h - 28)) if subtitle else text_h
    _fit_text(painter, QRectF(tx, ty, tw, title_h), title or "", 12.5, 8.5, bold=True,
              color=_C_TEXT)
    if subtitle:
        _fit_text(painter, QRectF(tx, ty + title_h + 2, tw, text_h - title_h - 4),
                  subtitle, 10, 7, color=_C_DIM)


def _page_section(title, count_label, items, cols=4, rows=2, img_ratio=0.62):
    """Page grille : `cols` × `rows` cartes, titre de page, compteur à droite."""
    from PyQt6.QtCore import Qt, QRect

    def draw(painter):
        from PyQt6.QtGui import QColor
        painter.setPen(QColor(_C_TEXT))
        painter.setFont(_qf("Segoe UI", 24, True))
        painter.drawText(QRect(56, 26, _PAGE_W - 360, 64),
                         Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, title)
        if count_label:
            painter.setPen(QColor(_C_ACCENT))
            painter.setFont(_qf("Consolas", 12))
            painter.drawText(QRect(_PAGE_W - 300, 26, 244, 64),
                             Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                             count_label)
        gap, mx, top, bottom = 22, 56, 104, 30
        cw = (_PAGE_W - 2 * mx - (cols - 1) * gap) // cols
        ch = (_PAGE_H - top - bottom - (rows - 1) * gap) // rows
        for i, it in enumerate(items):
            r, c = divmod(i, cols)
            _draw_card(painter, mx + c * (cw + gap), top + r * (ch + gap), cw, ch,
                       it.get("img", ""), it.get("title", ""), it.get("sub", ""), img_ratio)
    return draw


def _mood_image(s: dict) -> str:
    """Le mood RETENU du plan : `image_path`, sinon l'aperçu actif de son dossier « apercus »
    (c'est là que la fenêtre Mood range ses images — `image_path` reste souvent vide)."""
    p = str(s.get("image_path") or "")
    if p and os.path.isfile(p):
        return p
    try:
        import core.storyboard as _sb
        ap = _sb.load_apercus(str(s.get("id") or ""))
        paths = [x for x in ap.get("paths") or [] if x]
        if paths:
            i = int(ap.get("active_idx") or 0)
            cand = paths[i] if 0 <= i < len(paths) else paths[0]
            if os.path.isfile(cand):
                return cand
            local = os.path.join(_sb.get_apercu_dir(str(s.get("id") or "")), os.path.basename(cand))
            if os.path.isfile(local):
                return local
    except Exception:
        pass
    return ""


def _shot_text(s: dict, limit: int = 230) -> str:
    """Ce que montre le plan, en mots (version « ambiance ») : le commentaire du plan, sinon
    l'extrait du scénario, sinon l'action du prompt — jamais la fiche technique."""
    txt = str(s.get("comments") or s.get("source_excerpt") or "").strip()
    if not txt:
        try:
            from core.prompt_sections import parse
            txt = parse(s.get("seedance_prompt", "") or "").get("action", "").strip()
        except Exception:
            txt = ""
    txt = " ".join(txt.split())
    return txt if len(txt) <= limit else txt[:limit - 1].rsplit(" ", 1)[0] + "…"


def _page_mood(title, shots, label=""):
    """Page « ambiance » : DEUX plans au plus, en grand (demande Matthieu 19/11/2026 :
    « que les images soient plus grandes, quitte à avoir plus de pages »), la description
    entière dessous — la taille du texte s'adapte au lieu de le couper."""
    from PyQt6.QtGui import QColor
    from PyQt6.QtCore import Qt, QRect, QRectF

    def draw(painter):
        painter.setPen(QColor(_C_TEXT))
        painter.setFont(_qf("Segoe UI", 22, True))
        painter.drawText(QRect(56, 22, _PAGE_W - 360, 60),
                         Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, title)
        if label:
            painter.setPen(QColor(_C_ACCENT))
            painter.setFont(_qf("Consolas", 12))
            painter.drawText(QRect(_PAGE_W - 300, 22, 244, 60),
                             Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, label)
        n = max(1, len(shots))
        gap, mx, top, bottom = 30, 56, 96, 30
        text_h = 190
        if n == 1:
            img_h = _PAGE_H - top - bottom - text_h - 12
            cw = min(_PAGE_W - 2 * mx, img_h * 16 / 9)
        else:
            cw = (_PAGE_W - 2 * mx - gap) / 2
            img_h = cw * 9 / 16
            text_h = _PAGE_H - top - bottom - img_h - 12
        x0 = (_PAGE_W - (n * cw + (n - 1) * gap)) / 2
        for i, s in enumerate(shots):
            x = x0 + i * (cw + gap)
            y = top
            path = _mood_image(s)
            if path:
                _draw_fit_image(painter, path, x, y, cw, img_h, cover=True)
            else:
                painter.fillRect(QRectF(x, y, cw, img_h), QColor("#0a0b16"))
                painter.setPen(QColor(_C_DIM))
                painter.setFont(_qf("Segoe UI", 14))
                painter.drawText(QRectF(x, y, cw, img_h), Qt.AlignmentFlag.AlignCenter,
                                 "mood à générer")
            num = s.get("number", "")
            painter.fillRect(QRectF(x + 10, y + 10, 64, 28), QColor(0, 0, 0, 160))
            painter.setPen(QColor(_C_TEXT))
            painter.setFont(_qf("Consolas", 10))
            painter.drawText(QRectF(x + 10, y + 10, 64, 28), Qt.AlignmentFlag.AlignCenter,
                             f"P{num}" if num not in ("", None) else f"{i + 1}")
            ty = y + img_h + 12
            _fit_text(painter, QRectF(x, ty, cw, 32), s.get("scene_title", "") or "", 12, 9,
                      bold=True, color=_C_TEXT)
            _fit_text(painter, QRectF(x, ty + 36, cw, text_h - 36), _shot_text(s, 1200),
                      11, 7.5, color=_C_SUB)
    return draw


def _sequences(shots):
    """[(titre, [plans])] dans l'ordre du storyboard."""
    out = []
    for s in shots or []:
        key = (s.get("seq_num"), s.get("seq_name") or "")
        if not out or out[-1][0] != key:
            out.append((key, []))
        out[-1][1].append(s)
    return out


def _deck_pages(project, shots, characters, decors, lang, date_str, style="classic"):
    """Liste de callables draw(painter) — une par page (couverture + grilles).
    `style="mood"` : couverture, casting, puis UNE page par séquence (8 plans au plus par page),
    images en grand et quelques mots par plan, sans fiche technique."""
    from PyQt6.QtGui import QColor, QFont
    from PyQt6.QtCore import Qt, QRect
    t = _L.get(lang, _L["fr"])
    title = (project or {}).get("name") or (project or {}).get("title") or t["no_title"]
    total = sum(float(s.get("duration", 0) or 0) for s in (shots or []))
    pages = []

    # Couverture
    def _cover(painter):
        painter.setPen(QColor(_C_ACCENT))
        f = _qf("Segoe UI", 13); f.setBold(True); painter.setFont(f)
        painter.drawText(QRect(0, 210, _PAGE_W, 30),
                         Qt.AlignmentFlag.AlignHCenter, "P A N D O R A")
        painter.setPen(QColor(_C_TEXT))
        f2 = _qf("Segoe UI", 48); f2.setBold(True); painter.setFont(f2)
        painter.drawText(QRect(100, 300, _PAGE_W - 200, 120),
                         Qt.AlignmentFlag.AlignHCenter | Qt.TextFlag.TextWordWrap, title)
        painter.setPen(QColor(_C_SUB))
        painter.setFont(_qf("Segoe UI", 16))
        painter.drawText(QRect(0, 470, _PAGE_W, 34),
                         Qt.AlignmentFlag.AlignHCenter, t["mood"] if style == "mood" else t["deck"])
        painter.setPen(QColor(_C_DIM))
        painter.setFont(_qf("Consolas", 12))
        meta = f"{len(shots or [])} {t['shots']}   ·   {t['total']} {_fmt_duration(total)}"
        if date_str:
            meta += f"   ·   {date_str}"
        painter.drawText(QRect(0, 540, _PAGE_W, 26),
                         Qt.AlignmentFlag.AlignHCenter, meta)
    pages.append(_cover)

    def _chunk(seq, n):
        return [seq[i:i + n] for i in range(0, len(seq), n)]

    if characters:
        items = [{"img": c.get("image_path", ""), "title": c.get("name", ""),
                  "sub": c.get("role", "")} for c in characters]
        # Casting : 5 colonnes, cartes hautes, planche ENTIÈRE (19/11/2026).
        for k, part in enumerate(_chunk(items, 10)):
            lbl = f"{len(characters)}" if k == 0 else ""
            pages.append(_page_section(t["casting"], lbl, part, cols=5, rows=2,
                                       img_ratio=0.78))
    if style == "mood":
        for (num, name), seq in _sequences(shots):
            head = f"{t['seq']} {num}" if num not in (None, "") else t["seq"]
            head += f" — {name}" if name else ""
            parts = _chunk(seq, 2)
            for k, part in enumerate(parts):
                lbl = f"{k + 1} / {len(parts)}" if len(parts) > 1 else f"{len(seq)} {t['shots']}"
                pages.append(_page_mood(head, part, lbl))
        return pages
    if decors:
        items = [{"img": d.get("image_path", ""), "title": d.get("name", ""), "sub": ""}
                 for d in decors]
        for k, part in enumerate(_chunk(items, 8)):
            lbl = f"{len(decors)}" if k == 0 else ""
            pages.append(_page_section(t["decors"], lbl, part))
    if shots:
        items = []
        for s in shots:
            chars = ", ".join(s.get("character_names", []) or [])
            sub = f"P{s.get('number','?')} · {float(s.get('duration',0) or 0):.0f}s"
            if s.get("decor_name"):
                sub += f" · {s.get('decor_name')}"
            items.append({"img": _mood_image(s),
                          "title": s.get("scene_title", "") or f"P{s.get('number','?')}",
                          "sub": (sub + (f"\n{chars}" if chars else ""))})
        for k, part in enumerate(_chunk(items, 8)):
            lbl = f"{len(shots)} {t['shots']}" if k == 0 else ""
            pages.append(_page_section(t["breakdown"], lbl, part))
    return pages


def export_pitch_deck_pdf(out_path: str, project: dict | None = None,
                          shots: list | None = None, characters: list | None = None,
                          decors: list | None = None, lang: str | None = None,
                          date_str: str = "", style: str = "classic") -> str:
    """Exporte le deck en PDF (16:9) via QPdfWriter + QPainter. Retourne out_path."""
    from PyQt6.QtGui import QPdfWriter, QPainter, QColor, QPageSize, QPageLayout
    from PyQt6.QtCore import QSizeF, QMarginsF, QRect
    project, shots, characters, decors, lang = _gather_deck_data(
        project, shots, characters, decors, lang)
    pages = _deck_pages(project, shots, characters, decors, lang, date_str, style)
    writer = QPdfWriter(out_path)
    writer.setResolution(150)
    writer.setPageSize(QPageSize(QSizeF(320, 180), QPageSize.Unit.Millimeter,
                                 "deck", QPageSize.SizeMatchPolicy.ExactMatch))
    writer.setPageMargins(QMarginsF(0, 0, 0, 0), QPageLayout.Unit.Millimeter)
    painter = QPainter(writer)
    # Repère logique 1600×900 mappé sur toute la page.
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


def export_pitch_deck_images(prefix_path: str, project: dict | None = None,
                             shots: list | None = None, characters: list | None = None,
                             decors: list | None = None, lang: str | None = None,
                             date_str: str = "", style: str = "classic") -> list:
    """Exporte le deck en une suite d'images PNG (une par page). prefix_path sans
    extension (ou .png) → <prefix>_1.png, <prefix>_2.png… Retourne la liste écrite."""
    from PyQt6.QtGui import QImage, QPainter, QColor
    from PyQt6.QtCore import QRect
    project, shots, characters, decors, lang = _gather_deck_data(
        project, shots, characters, decors, lang)
    pages = _deck_pages(project, shots, characters, decors, lang, date_str, style)
    base = prefix_path[:-4] if prefix_path.lower().endswith(".png") else prefix_path
    out = []
    for i, draw in enumerate(pages):
        img = QImage(_PAGE_W, _PAGE_H, QImage.Format.Format_RGB32)
        img.fill(QColor(_C_BG))
        painter = QPainter(img)
        try:
            draw(painter)
        finally:
            painter.end()
        path = f"{base}_{i + 1}.png"
        img.save(path)
        out.append(path)
    return out
