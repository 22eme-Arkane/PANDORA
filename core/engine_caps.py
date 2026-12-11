"""
core/engine_caps.py — Capacités des moteurs vidéo vis-à-vis du workflow PANDORA.

Source de vérité PARTAGÉE (Cinéma + Live) pour « Générer depuis Séquences » /
« Générer depuis Storyboard ». Le workflow repose sur :
  - i2v        : image de DÉPART (mood keyframe, raccord dernière frame) ;
  - end_frame  : image de FIN (raccords par keyframes : mood N → mood N+1) ;
  - refs       : images de référence (façade, casting, style).

Capacités relevées sur NOS workers intégrés (api/real.py, api/video_engines.py) —
pas sur les specs marketing : un moteur n'est « compatible » que si notre code
sait réellement lui envoyer les images.

  refs : "full"  = multi-images avec rôles (Seedance ref-to-video, Happy Horse 9 imgs)
         "style" = 1 image d'ancrage de style seulement
         "none"  = aucune image de référence
"""

ENGINE_CAPS = {
    #                      i2v    end_frame  refs
    "seedance-2.5":      {"i2v": True,  "end_frame": True,  "refs": "full"},
    # Flux 3 : i2v + first-last-frame + keyframes (jusqu'à 10 images épinglées
    # à un frame_index). Pas de reference-to-video → aucune image de cohérence
    # personnage/décor, d'où refs="none" malgré la richesse des keyframes.
    "flux-3":            {"i2v": True,  "end_frame": True,  "refs": "none"},
    "flux-3-draft":      {"i2v": True,  "end_frame": True,  "refs": "none"},
    "seedance-2.0":      {"i2v": True,  "end_frame": True,  "refs": "full"},
    "seedance-2.0-fast": {"i2v": True,  "end_frame": True,  "refs": "full"},
    "seedance-2.0-mini": {"i2v": True,  "end_frame": True,  "refs": "none"},
    "seedance-1.5-pro":  {"i2v": True,  "end_frame": True,  "refs": "none"},
    "gemini-omni-flash": {"i2v": True,  "end_frame": False, "refs": "none"},
    "grok-video":        {"i2v": True,  "end_frame": False, "refs": "none"},
    "kling-v3-pro":      {"i2v": True,  "end_frame": True,  "refs": "style"},
    # Kling O3 (fiches fal 2026-09-24) : image de départ ET de fin sur les
    # trois paliers (4K, Pro, Standard).
    "kling-o3-4k":       {"i2v": True,  "end_frame": True,  "refs": "none"},
    "kling-o3-pro":      {"i2v": True,  "end_frame": True,  "refs": "none"},
    "kling-o3-standard": {"i2v": True,  "end_frame": True,  "refs": "none"},
    "happy-horse-1.0":   {"i2v": True,  "end_frame": False, "refs": "full"},
    "pixverse-v6":       {"i2v": True,  "end_frame": False, "refs": "style"},
    "ltx-2":             {"i2v": True,  "end_frame": False, "refs": "none"},
    "ltx-2.3":           {"i2v": True,  "end_frame": True,  "refs": "none"},
    # Nouveaux moteurs fal (relevé 2026-09-24) — tous i2v, images de fin
    # documentées sur Wan 3.0 et Gemini Omni Flash 1.1.
    "wan-3.0":               {"i2v": True,  "end_frame": True,  "refs": "none"},
    # MAGI-2 (Sand AI, fal 2026-11-30) : première / dernière image ; ses images de
    # référence (reference-to-video) ne partent pas encore du Studio.
    "magi-2":                {"i2v": True,  "end_frame": True,  "refs": "full"},
    "gemini-omni-flash-1.1": {"i2v": True,  "end_frame": True,  "refs": "none"},
    "grok-video-1.5":        {"i2v": True,  "end_frame": False, "refs": "none"},
    # MiniMax H3 / Hailuo 3.0 sur fal (13/09/2026) : image de départ ET de fin
    # (_H3FalWorker.END_FRAME). La référence-vidéo existe chez fal mais le
    # Studio ne l'envoie pas encore → refs "none" : fiches décrites en texte.
    "minimax-h3":           {"i2v": True,  "end_frame": True,  "refs": "none"},
    "minimax-h3-max":       {"i2v": True,  "end_frame": True,  "refs": "none"},
    "minimax-h3-max-turbo": {"i2v": True,  "end_frame": True,  "refs": "none"},
    # H3 sur la machine de l'utilisateur : ComfyUI (first_frame + LoadImage
    # synthétique pour last_frame) et sd.cpp (init_image / end_image). 0 $.
    # Absents d'ici, ils n'apparaissaient PAS dans « Générer depuis le
    # storyboard » (constat Matthieu, 24/09/2026) : ENGINE_CAPS est le filtre.
    "comfy":                {"i2v": True,  "end_frame": True,  "refs": "none"},
    "minimax-h3-local":     {"i2v": True,  "end_frame": True,  "refs": "none"},
    # Veo 3.1 et Sora 2 : ÉCARTÉS jusqu'au 2026-09-24 (text-to-video pur dans
    # notre intégration). Leurs endpoints image-to-video existent chez fal
    # (`fal-ai/veo3.1[/fast|/lite]/image-to-video`, `fal-ai/sora-2/image-to-
    # video[/pro]`, champ `image_url`) et api/video_engines les envoie depuis :
    # ils entrent dans le workflow (raccord i2v, pas d'image de fin ni de réfs).
    "veo-3.1":           {"i2v": True,  "end_frame": False, "refs": "none"},
    "veo-3.1-fast":      {"i2v": True,  "end_frame": False, "refs": "none"},
    "veo-3.1-lite":      {"i2v": True,  "end_frame": False, "refs": "none"},
    "sora-2":            {"i2v": True,  "end_frame": False, "refs": "none"},
    "sora-2-pro":        {"i2v": True,  "end_frame": False, "refs": "none"},
}


def workflow_compatible(key: str) -> bool:
    """True si le moteur peut suivre le workflow séquences (au minimum l'i2v)."""
    caps = ENGINE_CAPS.get(key)
    return bool(caps and (caps["i2v"] or caps["refs"] != "none"))


def caps_hint(key: str, use_keyframes: bool = True) -> str:
    """Suffixe court de capacités pour le libellé du combo.
    use_keyframes=False (Cinéma) : le workflow n'envoie JAMAIS d'image de fin
    (les keyframes de moods sont un mécanisme Live/Mapping) — on n'affiche
    donc que ce que le workflow utilise réellement : raccord i2v + réfs."""
    caps = ENGINE_CAPS.get(key)
    if not caps:
        return ""
    bits = []
    if caps["end_frame"] and use_keyframes:
        bits.append("keyframes")
    elif caps["i2v"]:
        bits.append("raccord i2v" if not use_keyframes else "i2v début")
    if caps["refs"] == "full":
        bits.append("réfs")
    elif caps["refs"] == "style":
        bits.append("réf style")
    return " · ".join(bits)


def sequence_engines(all_engines: list, use_keyframes: bool = True,
                     recommended: tuple = ()) -> list:
    """Filtre une liste [(label, key)] aux moteurs compatibles workflow, en
    annotant le libellé avec les capacités réelles.
    recommended : clés marquées « recommandé » dans le libellé (ex. Seedance 2.0
    en Cinéma — les autres moteurs ne donnent pas encore d'aussi bons résultats)."""
    out = []
    for label, key in all_engines:
        if not workflow_compatible(key):
            continue   # écarté : t2v pur, incompatible avec moods/raccords/façade
        base = label.split("  (")[0].strip()
        hint = caps_hint(key, use_keyframes=use_keyframes)
        if key in recommended:
            hint = ("recommandé · " + hint) if hint else "recommandé"
        out.append((f"{base}  ({hint})" if hint else base, key))
    return out
