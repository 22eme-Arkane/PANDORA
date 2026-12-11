"""ui/paste_clean.py — Coller du texte sans son fond blanc.

Constat Matthieu (27/10/2026) : « quand je copie un texte depuis un navigateur ou
un éditeur de texte dans PANDORA, un fond blanc apparaît ». Le HTML copié porte
ses couleurs (fond blanc, texte noir) et un QTextEdit les garde telles quelles,
illisibles sur le fond sombre.

- `install()` (main.py, avant le premier widget) : tout collage dans un QTextEdit
  passe par `clean_html` — fonds et couleurs de texte retirés, le reste gardé
  (gras, italique, souligné, police, titres, listes).
- Texte PRÉFORMATÉ (bloc de code d'un chat, <pre>, white-space: pre / nowrap) :
  il interdisait le retour à la ligne, chaque ligne partait à l'infini vers la
  droite et la vue se décalait (constat Matthieu 11/12/2026, conducteur Live).
  `clean_html` le rend sécable en gardant ses retours à la ligne ; « Retirer le
  fond » rend aussi sécable un texte déjà collé.
- `strip_colors(edit)` : le bouton « Retirer le fond » des outils de texte, si un
  texte déjà collé garde ses couleurs (sélection, sinon tout le document).
"""
from __future__ import annotations

import re

from PyQt6.QtCore import QMimeData
from PyQt6.QtGui import QTextCursor
from PyQt6.QtWidgets import QTextEdit

#: background / background-color / color dans un attribut style="…".
_STYLE_COLORS = re.compile(r"(?i)(?<![-\w])(?:background(?:-color)?|color)\s*:\s*[^;\"']*;?")
#: Anciens attributs HTML : bgcolor="…", color="…" (balise <font>).
_ATTR_COLORS = re.compile(r"(?i)\s(?:bgcolor|color)\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s>]+)")


#: white-space: pre / nowrap (pas pre-wrap ni pre-line, qui se coupent déjà).
_NO_WRAP = re.compile(r"(?i)(?<![-\w])white-space\s*:\s*(?:pre|nowrap)(?![-\w])\s*;?")
#: Un bloc <pre>…</pre> entier.
_PRE = re.compile(r"(?is)<pre\b([^>]*)>(.*?)</pre\s*>")


def _unpre(m: re.Match) -> str:
    inner = m.group(2).replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br>")
    return f"<div{m.group(1)}>{inner.replace('  ', ' &nbsp;')}</div>"


def clean_html(html: str) -> str:
    """Le HTML collé sans aucun fond ni couleur de texte, et sécable : un texte
    préformaté garde ses retours à la ligne mais revient à la ligne au bord."""
    out = _ATTR_COLORS.sub("", _STYLE_COLORS.sub("", html or ""))
    out = _NO_WRAP.sub("white-space:pre-wrap;", out)
    return _PRE.sub(_unpre, out)


_orig_insert = None


def _clean_insert(self, source):
    try:
        if source is not None and source.hasHtml():
            clean = QMimeData()
            clean.setHtml(clean_html(source.html()))
            if source.hasText():
                clean.setText(source.text())
            return _orig_insert(self, clean)
    except Exception:
        pass
    return _orig_insert(self, source)


def install() -> bool:
    """Branche le nettoyage sur le collage de tous les QTextEdit (une fois)."""
    global _orig_insert
    if _orig_insert is not None:
        return True
    _orig_insert = QTextEdit.insertFromMimeData
    QTextEdit.insertFromMimeData = _clean_insert
    return True


def strip_colors(edit: QTextEdit) -> None:
    """Retire fonds et couleurs de texte de la sélection (ou de tout le texte),
    en une seule étape annulable."""
    doc = edit.document()
    sel = edit.textCursor()
    start, end = (sel.selectionStart(), sel.selectionEnd()) if sel.hasSelection() \
        else (0, doc.characterCount() - 1)
    cur = QTextCursor(doc)
    cur.beginEditBlock()
    try:
        block = doc.findBlock(start)
        while block.isValid() and block.position() <= end:
            bfmt = block.blockFormat()
            if bfmt.background().style().value or bfmt.nonBreakableLines():
                bfmt.clearBackground()
                bfmt.setNonBreakableLines(False)     # texte préformaté → sécable
                c = QTextCursor(block)
                c.setBlockFormat(bfmt)
            it = block.begin()
            while not it.atEnd():
                frag = it.fragment()
                if frag.isValid():
                    a = max(start, frag.position())
                    b = min(end, frag.position() + frag.length())
                    if a < b:
                        fmt = frag.charFormat()
                        fmt.clearBackground()
                        fmt.clearForeground()
                        c = QTextCursor(doc)
                        c.setPosition(a)
                        c.setPosition(b, QTextCursor.MoveMode.KeepAnchor)
                        c.setCharFormat(fmt)
                it += 1
            block = block.next()
    finally:
        cur.endEditBlock()
