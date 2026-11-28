"""ui/style_engine_price.py — Ligne de prix des fiches pour Recraft V4 Styles.

Cette ligne est figée sur Nano Banana (ou sur le moteur par défaut) : elle
annoncerait un prix faux avec un moteur à références de style. Elle suit le moteur
dans ce cas, et retrouve son texte d'origine sinon.
"""


def follow_style_engine_price(label, combo) -> None:
    from core import image_engines as ie
    from core.style_ref_engines import is_style_ref

    original = []

    def update(*_):
        try:
            key = combo.currentData()
            if is_style_ref(key):
                if not original:
                    original.append(label.text())
                # Nom et prix seuls : rien à traduire.
                label.setText(f"💰  {ie.short_label(key)} (fal.ai) : {ie.price_hint(key)} / image")
            elif original:
                label.setText(original.pop())
        except Exception:
            pass    # une exception dans un slot PyQt6 fait tomber toute l'app

    combo.currentIndexChanged.connect(update)
    update()
