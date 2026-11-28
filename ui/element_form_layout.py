"""Mise en page COMMUNE des fenêtres « Éditer » des éléments (demande Matthieu, 19/11/2026).

Constat : les fenêtres Personnage, Accessoire, HMC et Véhicule empilaient une douzaine de
contrôles à plat, avec le MODÈLE tout en bas (il fallait défiler pour savoir avec quel
moteur on générait) ; la fenêtre Décor rangeait tout dans des sections repliées, modèle
compris. Deux familles, aucune cohérence.

Structure validée par Matthieu, la même partout (avec les différences de chaque élément) :
  1. Identité (nom, rôle/type, catégorie…) ;
  2. Génération, TOUJOURS visible en haut : Modèle (+ ligne ComfyUI), Style d'image,
     réglages propres à l'élément (style de génération, moteur des vues…), Format/Définition ;
  3. Prompt (libellé « Prompt » — plus « Prompt pour Nano Banana », faux quand on choisit
     un autre moteur) ;
  4. Sections repliables, dans le même ordre : Références visuelles (avec leur usage),
     Suffixe de style (modifiable) ; puis le panneau Liberté créative (déjà repliable).

On ne reconstruit RIEN : chaque fenêtre bâtit ses contrôles comme avant (leurs signaux et
leur logique ne bougent pas), puis `harmonize_form` les RANGE. Les contrôles sont trouvés
par les attributs que les fenêtres exposent déjà (`_model_combo`, `_style_combo`…).
"""
from __future__ import annotations

from PyQt6.QtWidgets import (QBoxLayout, QFrame, QLabel, QLayout, QTextEdit, QVBoxLayout,
                             QWidget)

PROMPT_LABEL = "Prompt"
REFS_TITLE = "🖼  Références visuelles"
SUFFIX_TITLE = "✎  Suffixe de style (modifiable)"
GEN_TITLE = "GÉNÉRATION"
LABEL_WIDTH = 130


# ── Outils sur les éléments de layout ────────────────────────────────────────

def _take_all(layout: QLayout) -> list:
    items = []
    while layout.count():
        items.append(layout.takeAt(0))
    return items


def _widgets_of(item) -> list:
    """Widgets portés par un élément de layout (récursif)."""
    w = item.widget()
    if w is not None:
        return [w]
    lay = item.layout()
    out = []
    if lay is not None:
        for i in range(lay.count()):
            out += _widgets_of(lay.itemAt(i))
    return out


def _contains(item, target) -> bool:
    if target is None:
        return False
    for w in _widgets_of(item):
        if w is target or w.isAncestorOf(target):
            return True
    return False


def _labels_of(item) -> list:
    out = []
    for w in _widgets_of(item):
        if isinstance(w, QLabel):
            out.append(w)
        out += w.findChildren(QLabel)
    return out


def _add(layout: QVBoxLayout, item) -> None:
    """Remet un élément pris ailleurs dans `layout` (widget, sous-layout ou espace)."""
    w, lay = item.widget(), item.layout()
    if w is not None:
        layout.addWidget(w)
    elif lay is not None:
        layout.addLayout(lay)
    else:
        layout.addItem(item)


# ── Rangement ────────────────────────────────────────────────────────────────

def harmonize_form(dlg, lay: QVBoxLayout, extra_sources: tuple = (),
                   gen_extras: tuple = (), drop_widgets: tuple = ()) -> None:
    """Range le formulaire `lay` de la fenêtre `dlg` selon la structure commune.

    `extra_sources` : corps de sections déjà existantes à vider aussi (Décor) ;
    `gen_extras`    : contrôles propres à l'élément à mettre dans le bloc Génération ;
    `drop_widgets`  : anciens conteneurs vidés, à retirer (sections du Décor).
    """
    from ui.collapsible import CollapsibleSection
    from core.i18n import translate

    items = _take_all(lay)
    for src in extra_sources:
        items += _take_all(src)
    # Les anciens conteneurs (sections du Décor) sont encore les PARENTS des
    # contrôles qu'on vient de sortir : les laisser dans la recherche ferait
    # trouver la section entière à la place du menu cherché.
    _drop = [w for w in drop_widgets if w is not None]
    items = [it for it in items if not any(it.widget() is w for w in _drop)]

    model = getattr(dlg, "_model_combo", None)
    comfy = getattr(getattr(model, "_comfy_choice", None), "row", None)
    style = getattr(dlg, "_style_combo", None) or getattr(dlg, "_portrait_style_combo", None)
    ratio = getattr(dlg, "_ratio_combo", None)
    prompt = getattr(dlg, "_prompt", None)
    suffix = getattr(dlg, "_suffix_edit", None)
    creative = getattr(dlg, "_creative", None)
    refs = [getattr(dlg, n, None) for n in ("_refs_hint_lbl", "_refs_scroll", "_ref_usage_combo")]

    def find(target):
        for it in items:
            if _contains(it, target):
                return it
        return None

    used = set()

    def pick(target):
        it = find(target)
        if it is not None and id(it) not in used:
            used.add(id(it))
            return it
        return None

    def prev_of(it):
        i = next((k for k, x in enumerate(items) if x is it), -1)
        return items[i - 1] if i > 0 else None

    # Bloc Génération, dans l'ordre affiché.
    gen = [pick(model), pick(comfy), pick(style)]
    gen += [pick(w) for w in gen_extras]
    gen.append(pick(ratio))
    gen = [g for g in gen if g is not None]

    # Prompt : son en-tête (le libellé « Prompt pour Nano Banana ») le précède.
    p_item = find(prompt)
    p_head = prev_of(p_item) if p_item is not None else None
    if p_head is not None and any("Prompt" in (l.text() or "") for l in _labels_of(p_head)):
        for l in _labels_of(p_head):
            if (l.text() or "").startswith("Prompt pour"):
                l.setText(translate(PROMPT_LABEL))
        used.add(id(p_head))
    else:
        p_head = None
    if p_item is not None:
        used.add(id(p_item))
    # L'avertissement « filtres de contenu » reste juste au-dessus du prompt.
    warn = next((it for it in items if id(it) not in used and any(
        "filtres de contenu" in (l.text() or "") for l in _labels_of(it))), None)
    if warn is not None:
        used.add(id(warn))

    # Références visuelles (en-tête, vignettes, usage).
    ref_items = [pick(w) for w in refs]
    ref_items = [r for r in ref_items if r is not None]

    # Suffixe : le libellé « ↓ Suffix… » le précède.
    sfx = []
    s_item = find(suffix)
    if s_item is not None:
        s_lbl = prev_of(s_item)
        if s_lbl is not None and id(s_lbl) not in used and isinstance(s_lbl.widget(), QLabel) \
                and (s_lbl.widget().text() or "").lstrip().startswith("↓"):
            sfx.append(s_lbl); used.add(id(s_lbl))
        sfx.append(s_item); used.add(id(s_item))

    # Liberté créative (et le trait de 1 px qui la précédait).
    c_item = pick(creative)
    if c_item is not None:
        c_prev = prev_of(c_item)
        if c_prev is not None and id(c_prev) not in used and isinstance(c_prev.widget(), QFrame) \
                and c_prev.widget().maximumHeight() <= 1:
            used.add(id(c_prev))
            c_prev.widget().hide()

    # Ce qui reste : avant le prompt = identité ; après = queue (espaces, extras).
    p_pos = next((k for k, x in enumerate(items) if x is (p_head or p_item)), len(items))
    head = [it for k, it in enumerate(items) if k < p_pos and id(it) not in used]
    tail = [it for k, it in enumerate(items) if k >= p_pos and id(it) not in used]
    tail = [it for it in tail if not (it.widget() in drop_widgets)]
    head = [it for it in head if not (it.widget() in drop_widgets)]
    for w in drop_widgets:
        if w is not None:
            w.hide()
            w.deleteLater()

    # ── Alignement : même largeur de libellé sur chaque rangée « Libellé | menu »
    # (60 px ici, 130 là : les menus ne s'alignaient pas d'une ligne à l'autre).
    for it in gen + ref_items:
        _l = it.layout()
        if _l is None and it.widget() is not None:
            _l = it.widget().layout()
        if isinstance(_l, QBoxLayout) and _l.count():
            _first = _l.itemAt(0).widget()
            if isinstance(_first, QLabel) and _l.count() > 1:
                _first.setFixedWidth(LABEL_WIDTH)
    # Titres en double : la section porte déjà « Références visuelles » et
    # « Suffixe de style » — on masque les libellés internes identiques.
    for it in ref_items:
        for l in _labels_of(it):
            if (l.text() or "").strip() == "Références visuelles" or \
                    translate("Références visuelles") == (l.text() or "").strip():
                l.hide()
    for it in sfx:
        w = it.widget()
        if isinstance(w, QLabel) and (w.text() or "").lstrip().startswith("↓"):
            w.hide()

    # ── Remontage ───────────────────────────────────────────────────────────
    for it in head:
        _add(lay, it)
    if gen:
        g_lbl = QLabel(translate(GEN_TITLE))
        g_lbl.setObjectName("element_form_gen_title")
        try:
            from ui.styles import CP
            g_lbl.setStyleSheet(f"color:{CP['accent']};font-size:10px;font-weight:800;"
                                f"letter-spacing:1px;background:transparent;")
        except Exception:
            pass
        lay.addWidget(g_lbl)
        for it in gen:
            _add(lay, it)
    if warn is not None:
        _add(lay, warn)
    if p_head is not None:
        _add(lay, p_head)
    if p_item is not None:
        # Prompt ÉLASTIQUE (fiche décor, 2026-07-31) : s'il peut s'étirer, c'est lui
        # qui prend la place libre quand les sections sont repliées.
        from PyQt6.QtWidgets import QSizePolicy as _QSP
        if isinstance(prompt, QWidget) and                 prompt.sizePolicy().verticalPolicy() == _QSP.Policy.Expanding:
            lay.addWidget(prompt, 1)
        else:
            _add(lay, p_item)
        if isinstance(prompt, QTextEdit) and prompt.minimumHeight() < 110 and prompt.maximumHeight() > 1000:
            prompt.setMinimumHeight(110)

    if ref_items:
        n_refs = len(getattr(dlg, "_ref_paths", None) or [])
        sec = CollapsibleSection(REFS_TITLE, expanded=n_refs > 0)
        sec.setObjectName("element_form_refs")
        for it in ref_items:
            _add(sec.body_layout(), it)
        lay.addWidget(sec)
        dlg._sec_refs = sec
    if sfx:
        sec = CollapsibleSection(SUFFIX_TITLE, expanded=False)
        sec.setObjectName("element_form_suffix")
        for it in sfx:
            _add(sec.body_layout(), it)
        lay.addWidget(sec)
        dlg._sec_suffix = sec
    if c_item is not None:
        _add(lay, c_item)
    for it in tail:
        _add(lay, it)
