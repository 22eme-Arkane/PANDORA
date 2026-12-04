"""core/studio_distribution.py — Le distributeur choisi dans le Studio IA décide des moteurs
proposés (demande de Matthieu, 30/11/2026).

« Dans Distributeur, mettre AIODOS et ComfyUI, et ensuite dans le choix du moteur, pouvoir
sélectionner Wan, MiniMax… les moteurs disponibles selon AIODOS ou ComfyUI ; et si on
sélectionne PiAPI, n'avoir que les moteurs présents chez ce distributeur, pareil pour les
autres. »

Distributeurs :
  · payants (core/media_provider : fal, BytePlus, Runware, PiAPI) — les moteurs qu'ils
    vendent ; en choisir un le met en tête de l'ordre de priorité, comme avant ;
  · « aiodos » — les modèles d'AIODOS lui-même (core/aiodos_native : Wan, MiniMax H3…),
    plus les gabarits ComfyUI calculés sur mes machines (réglage Calcul = AIODOS) ;
  · « comfyui » — les gabarits ComfyUI de ce PC (Calcul = Ce PC).

Le choix vit dans la config (`studio_distributor`) ; vide = le premier distributeur payant
de l'ordre (le comportement d'avant).
"""
from __future__ import annotations

AIODOS = "aiodos"
COMFYUI = "comfyui"
LOCAL = (AIODOS, COMFYUI)
LABELS = {AIODOS: "AIODOS · mes machines (0 $)", COMFYUI: "ComfyUI · ce PC (0 $)"}
#: Moteurs qui ne passent par aucun distributeur payant.
LOCAL_ENGINES = {"comfy", "minimax-h3-local"}


def is_free_engine(key: str) -> bool:
    """Moteur calculé chez soi (0 $) : gabarit ComfyUI, gabarit de génération, modèle
    d'AIODOS."""
    k = str(key or "")
    return k in LOCAL_ENGINES or k.startswith(("comfy_gen:", "aiodos:"))
CONFIG_KEY = "studio_distributor"
#: Le gabarit ComfyUI MiniMax H3, quand il est calculé sur mes machines par AIODOS.
COMFY_ON_AIODOS = "MiniMax H3 · gabarit ComfyUI sur mes machines  (0 $)"


def current(cfg: dict | None = None) -> str:
    """Le distributeur du Studio : celui choisi, sinon le premier payant de l'ordre."""
    from core import media_provider as mp
    from core.config import load_config
    cfg = load_config() if cfg is None else cfg
    chosen = str(cfg.get(CONFIG_KEY) or "")
    if chosen in LOCAL or chosen in mp.PROVIDERS:
        return chosen
    return mp.get_video_provider()


def is_local(dist: str) -> bool:
    return dist in LOCAL


def choose(dist: str) -> None:
    """Retient le distributeur : un payant passe en tête de l'ordre ; AIODOS ou ComfyUI
    règlent le Calcul des gabarits ComfyUI (mes machines / ce PC)."""
    from core import aiodos as _ad
    from core import media_provider as mp
    from core.config import load_config, save_config
    if dist == AIODOS:
        _ad.set_compute_mode(_ad.COMPUTE_AIODOS)
    elif dist == COMFYUI:
        _ad.set_compute_mode(_ad.COMPUTE_LOCAL)
    cfg = load_config()                      # relu APRÈS set_compute_mode (config entière)
    if dist in mp.PROVIDERS:
        cfg = mp.promote_in_config(cfg, dist)
    if cfg.get(CONFIG_KEY) != dist or dist in mp.PROVIDERS:
        cfg[CONFIG_KEY] = dist
        save_config(cfg)


def engines_for(dist: str, engines: list) -> list:
    """Les moteurs [(libellé, clé)] que ce distributeur propose, dans l'ordre de `engines`
    (les moteurs d'AIODOS en tête de sa liste). Jamais vide pour un distributeur payant
    qui ne vend rien : la liste reste alors celle de fal (repli), pour ne pas laisser le
    Studio sans moteur."""
    from core import media_provider as mp
    if dist == COMFYUI:
        return [e for e in engines if e[1] == "comfy"] + gen_engines("local")
    if dist == AIODOS:
        from core import aiodos_native as an
        found = [(an.engine_label(m), an.key_for(m["id"])) for m in an.catalog("video")]
        # Les gabarits ComfyUI ne partent par AIODOS que si une machine permise a
        # ComfyUI accordé à AIODOS : sinon ils échouaient au lancement (« Aucune
        # machine permise n'a ComfyUI accordé à AIODOS », constat 04/12/2026).
        if aiodos_comfy_ready():
            found += [(COMFY_ON_AIODOS, "comfy")] + gen_engines("aiodos")
        return found
    paid = [e for e in engines if e[1] not in LOCAL_ENGINES]
    if dist in mp.PROVIDERS and dist != "fal":
        sold = [e for e in paid if mp.provider_covers(dist, e[1])]
        return sold or paid
    return paid


_COMFY_AIODOS = {"at": 0.0, "ok": False}
_COMFY_AIODOS_S = 30.0


def aiodos_comfy_ready(refresh: bool = False) -> bool:
    """AIODOS peut-il calculer un gabarit ComfyUI ? Prêt, droit `engines:comfyui`, et un
    ComfyUI accordé à AIODOS (ce PC, ou une de mes machines). Gardé 30 s ; jamais
    d'exception (False au moindre doute)."""
    import time
    now = time.monotonic()
    if not refresh and now - _COMFY_AIODOS["at"] < _COMFY_AIODOS_S:
        return _COMFY_AIODOS["ok"]
    ok = False
    try:
        from core import aiodos as _ad
        if _ad.ready_for_comfy()[0]:
            eng = _ad.client().engines().by_id.get("comfyui")
            if eng is not None:
                counts = [v for v in (eng.machines or {}).values()
                          if isinstance(v, int) and not isinstance(v, bool)]
                ok = bool(eng.enabled or any(c > 0 for c in counts))
    except Exception:
        ok = False
    _COMFY_AIODOS.update(at=now, ok=ok)
    return ok


def gen_engines(where: str) -> list:
    """Les gabarits vidéo de GÉNÉRATION de ComfyUI (Wan 2.2, LTX-2, Hunyuan 1.5…,
    core/comfy_gen) en entrées de menu ; ceux dont les modèles manquent sur ce PC le
    disent (« — modèles à télécharger »). Jamais d'exception : liste vide au pire."""
    try:
        from core import comfy_gen as g
        return [(g.engine_label(e, where), g.engine_key(e["name"])) for e in g.catalog()]
    except Exception:
        return []


def label(dist: str) -> str:
    from core import media_provider as mp
    from core.i18n import translate
    return translate(LABELS[dist]) if dist in LABELS else mp.provider_short(dist)
