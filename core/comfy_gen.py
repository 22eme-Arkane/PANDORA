"""core/comfy_gen.py — Générer un plan avec un gabarit vidéo officiel de ComfyUI
(Wan 2.2, LTX-2, Hunyuan Video 1.5, Kandinsky 5…), sur ce PC ou par AIODOS.

Demande de Matthieu (04/12/2026) : « quand je sélectionne AIODOS ou ComfyUI, je
n'ai que MiniMax H3 ; on devrait avoir accès aux autres moteurs de génération,
et s'ils ne sont pas installés, un message pour les installer ».

Jusqu'ici le Studio IA ne savait remplir que les gabarits MiniMax H3
(core/comfy_h3, clé « comfy ») ; le catalogue vidéo (core/comfy_catalog) ne
gardait que les gabarits qui PRENNENT un clip (Modifier un clip). Ce module
reconnaît les gabarits de GÉNÉRATION par leur structure — un nœud qui fixe la
durée (`length`) parmi les latents vidéo connus, un prompt, une sortie vidéo,
au plus une image de départ, ni clip ni son en entrée — dans les copies que
PANDORA garde (comfy_templates) et les définitions de nœuds gardées
(comfy_object_info.json) : la liste existe même ComfyUI fermé.

Clés : « comfy_gen:<gabarit> ». Le remplissage (prompt, négatif, graine, image
de départ, taille, nombre d'images) est générique ; le reste garde la valeur du
gabarit. 0 $.
"""
from __future__ import annotations

import json
import os
import re
import threading

PREFIX = "comfy_gen:"
#: Les nœuds qui portent la durée d'un gabarit de génération (relevé 04/12/2026).
LENGTH_NODES = {
    "EmptyHunyuanLatentVideo", "Wan22ImageToVideoLatent", "WanImageToVideo",
    "EmptyLTXVLatentVideo", "EmptyHunyuanVideo15Latent", "HunyuanVideo15ImageToVideo",
    "Kandinsky5ImageToVideo", "EmptyMochiLatentVideo", "EmptyCosmosLatentVideo",
}
VIDEO_OUTPUTS = {"SaveVideo", "SaveWEBM", "SaveAnimatedWEBP", "SaveAnimatedPNG", "VHS_VideoCombine"}
#: Écartés malgré leur forme : MiniMax H3 a déjà son entrée (« comfy », core/comfy_h3) ;
#: les autres demandent ce que le Studio ne donne pas (LoRA, couche alpha…).
_SKIP = ("minimax_h3", "lora", "alpha", "txt_to_image_to_video", "style_transition")
#: Rang d'affichage (les plus puissants d'abord).
_RANK = (("wan2_2_14b", 0), ("ltx2_5", 1), ("hunyuan_video_1.5", 2), ("wan2_2_5b", 3),
         ("ltx2_3", 4), ("kandinsky5", 5), ("ltx2", 6), ("capybara", 7), ("wan", 8),
         ("ltxv", 9), ("hunyuan", 10))
_CACHE_NAME = "comfy_gen_catalog.json"
_lock = threading.Lock()
_memo: dict = {"sig": None, "entries": None}


def is_gen(key: str) -> bool:
    return str(key or "").startswith(PREFIX)


def engine_key(name: str) -> str:
    return PREFIX + name


def template_name(key: str) -> str:
    return str(key or "")[len(PREFIX):] if is_gen(key) else ""


# ── Titres ───────────────────────────────────────────────────────────────────

_FAMILIES = (
    (r"wan2[._]2[._]14b", "Wan 2.2 14B"), (r"wan2[._]2[._]5b", "Wan 2.2 5B"),
    (r"wan2[._]1", "Wan 2.1"), (r"ltx2[._]5", "LTX-2.5"), (r"ltx2[._]3", "LTX-2.3"),
    (r"ltx2", "LTX-2"), (r"ltxv", "LTX-Video"), (r"hunyuan_video_1[._]5", "Hunyuan Video 1.5"),
    (r"hunyuan", "Hunyuan Video"), (r"kandinsky5", "Kandinsky 5"),
    (r"capybara", "Capybara"), (r"wan", "Wan"),
)


def title(name: str) -> str:
    """« video_wan2_2_14B_t2v » → « Wan 2.2 14B · texte → vidéo »."""
    low = name.lower()
    fam = next((label for pat, label in _FAMILIES if re.search(pat, low)), name)
    extra = []
    if "720p" in low:
        extra.append("720p")
    if "distilled" in low:
        extra.append("distillé")
    return " ".join([fam] + extra)


def mode_of(entry: dict) -> str:
    return "i2v" if int(entry.get("loads") or 0) else "t2v"


def rank(name: str) -> int:
    low = name.lower().replace(".", "_") if "hunyuan" not in name.lower() else name.lower()
    return next((r for pat, r in _RANK if pat in low), 99)


# ── Catalogue (hors ligne) ───────────────────────────────────────────────────

def _cache_path() -> str:
    from core.externals import externals_dir
    return os.path.join(externals_dir(), _CACHE_NAME)


def _signature(folder: str) -> list:
    from core import comfy_image as _ci
    try:
        names = sorted(f for f in os.listdir(folder) if f.endswith(".json"))
    except OSError:
        names = []
    oi_path = _ci._object_info_path()
    oi_m = os.path.getmtime(oi_path) if os.path.isfile(oi_path) else 0
    return [len(names), max((os.path.getmtime(os.path.join(folder, n)) for n in names),
                            default=0), oi_m]


def analyze_template(wf: dict, oi: dict) -> dict | None:
    """Ce gabarit est-il un gabarit de GÉNÉRATION vidéo que le Studio sait remplir ?
    → {"loads": 0|1, "negative": bool} ; None sinon."""
    from core import comfy_image as _ci
    from core import comfy_workflow as _wf
    api = _wf.to_api(wf, oi)
    classes = {n["class_type"] for n in api.values()}
    if any((oi.get(c) or {}).get("api_node") for c in classes):
        return None
    if classes & {"LoadAudio", "LoadVideo"} or not classes & LENGTH_NODES:
        return None
    info = _ci.analyze(api, oi)
    outs = {api[o]["class_type"] for o in info["outputs"]}
    if not info["prompt_nodes"] or not outs & VIDEO_OUTPUTS or len(info["load_images"]) > 1:
        return None
    return {"loads": len(info["load_images"]), "negative": bool(info["negative_nodes"])}


def catalog(refresh: bool = False) -> list[dict]:
    """Les gabarits de génération vidéo connus de ce PC : [{name, title, loads,
    negative}], les plus puissants d'abord. Lus dans les copies gardées par PANDORA,
    avec les définitions de nœuds gardées ; mis en cache (fichier + mémoire)."""
    from core import comfy_image as _ci
    from core import comfy_workflow as _wf
    folder = _ci.template_dir()
    sig = _signature(folder)
    with _lock:
        if not refresh and _memo["sig"] == sig and _memo["entries"] is not None:
            return list(_memo["entries"])
    entries = None
    if not refresh:
        try:
            with open(_cache_path(), encoding="utf-8") as f:
                saved = json.load(f)
            if saved.get("sig") == sig:
                entries = list(saved.get("entries") or [])
        except Exception:
            entries = None
    if entries is None:
        oi = _ci.saved_object_info()
        entries = []
        if oi:
            for f in sorted(os.listdir(folder)):
                name = f[:-5]
                if not f.endswith(".json") or any(s in name.lower() for s in _SKIP):
                    continue
                try:
                    found = analyze_template(_wf.load(os.path.join(folder, f)), oi)
                except Exception:
                    found = None
                if found:
                    entries.append({"name": name, "title": title(name), **found})
        entries.sort(key=lambda e: (rank(e["name"]), e["loads"], e["name"]))
        try:
            tmp = _cache_path() + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump({"sig": sig, "entries": entries}, fh, ensure_ascii=False, indent=1)
            os.replace(tmp, _cache_path())
        except OSError:
            pass
    with _lock:
        _memo.update(sig=sig, entries=list(entries))
    return list(entries)


def describe(key: str) -> dict | None:
    name = template_name(key)
    return next((e for e in catalog() if e["name"] == name), None)


def missing_here(name: str) -> list[dict]:
    """Les fichiers de modèles que ce gabarit déclare et qui manquent dans le dossier
    de modèles de ComfyUI de ce PC ([] si inconnu : rien à annoncer)."""
    from core import externals as _ex
    required = _ex.template_models(name)
    if not required:
        return []
    folder = _ex.comfy_models_dir()
    return _ex.models_missing(required, folder) if folder else []


def engine_label(entry: dict, where: str = "local") -> str:
    """« Wan 2.2 14B · texte → vidéo · ComfyUI ce PC  (0 $) », avec ce qui manque."""
    from core.i18n import translate as _t
    mode = _t("image → vidéo") if mode_of(entry) == "i2v" else _t("texte → vidéo")
    place = _t("gabarit ComfyUI sur mes machines") if where == "aiodos" else _t("ComfyUI ce PC")
    label = f"{entry.get('title') or entry['name']} · {mode} · {place}  (0 $)"
    if where != "aiodos" and missing_here(entry["name"]):
        label += "  — " + _t("modèles à télécharger")
    return label


# ── Réglages d'un plan → gabarit ─────────────────────────────────────────────

def _family(name: str) -> str:
    low = name.lower()
    return "ltx" if "ltx" in low else "wan"


def frames_for(name: str, seconds: float, fps: float) -> int:
    """Le nombre d'images le plus proche de la durée : 8k+1 (LTX), 4k+1 (les autres),
    borné à ce que ces modèles tiennent sans se dégrader."""
    step = 8 if _family(name) == "ltx" else 4
    low = name.lower()
    cap = 241 if _family(name) == "ltx" else (81 if "14b" in low or "wan2.1" in low else 121)
    want = max(1, round(float(seconds or 5) * float(fps or 16)))
    k = max(1, round((want - 1) / step))
    return min(cap, 1 + k * step)


def size_for(name: str, resolution: str, ratio: str) -> tuple[int, int]:
    """(largeur, hauteur) : petit côté 480 ou 720 selon la résolution, format du
    ratio, multiples de 64 (LTX, qui calcule à mi-taille) ou 16."""
    short = 720 if "720" in str(resolution or "") else 480
    mult = 64 if _family(name) == "ltx" else 16
    try:
        a, b = (float(x) for x in str(ratio or "16:9").split(":"))
        r = a / b
    except (ValueError, ZeroDivisionError):
        r = 16 / 9
    snap = lambda v: max(mult, int(round(v / mult)) * mult)  # noqa: E731
    if r >= 1:
        return snap(short * r), snap(short)
    return snap(short), snap(short / r)


def _titled(api: dict) -> dict:
    """Les réglages nommés du gabarit (PrimitiveInt / PrimitiveFloat titrés « Width »,
    « Duration », « Frame Rate », « Length »…) : {rôle: [id, …]}."""
    roles: dict = {}
    for nid, n in api.items():
        if n.get("class_type") not in ("PrimitiveInt", "PrimitiveFloat"):
            continue
        t = str((n.get("_meta") or {}).get("title") or "").lower()
        for role, words in (("fps", ("fps", "frame rate")), ("duration", ("duration",)),
                            ("frames", ("length", "frame count")), ("width", ("width",)),
                            ("height", ("height",))):
            if any(w in t for w in words):
                roles.setdefault(role, []).append(nid)
                break
    return roles


def template_fps(api: dict, default: float = 16.0) -> float:
    for nid in _titled(api).get("fps", []):
        v = api[nid]["inputs"].get("value")
        if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0:
            return float(v)
    for n in api.values():
        if n.get("class_type") in ("CreateVideo", "SaveAnimatedWEBP", "VHS_VideoCombine",
                                   "SaveWEBM"):
            for k in ("fps", "frame_rate"):
                v = (n.get("inputs") or {}).get(k)
                if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0:
                    return float(v)
    return default


def prepare(name: str, api: dict, oi: dict, prompt: str, *, negative: str = "",
            seed=None, start_image: str | None = None, resolution: str = "480p",
            ratio: str = "16:9", seconds: float = 5.0) -> dict:
    """Remplit le graphe (format API) d'un gabarit de génération ; rend {"frames",
    "fps", "width", "height", "seconds", "used_image"}. Lève RuntimeError si le
    gabarit part d'une image et qu'il n'y en a pas.

    Durée, taille et nombre d'images s'écrivent là où le gabarit les expose : ses
    réglages nommés d'abord (« Duration », « Width »… — le gabarit calcule le reste),
    sinon les valeurs écrites en dur du nœud qui fixe la durée."""
    from core import comfy_image as _ci
    info = _ci.analyze(api, oi)
    loads = info["load_images"]
    if loads and not start_image:
        raise RuntimeError("Ce moteur part d'une image : il faut une image de départ (le mood "
                           "du plan). Choisissez sa version « texte → vidéo », ou générez "
                           "d'abord le mood.")
    width, height = size_for(name, resolution, ratio)
    _ci.fill(api, oi, info, prompt, negative, width, height, seed,
             [start_image] if loads and start_image else None)
    fps = template_fps(api)
    frames = frames_for(name, seconds, fps)
    roles = _titled(api)
    for nid in roles.get("duration", []):
        cls = api[nid]["class_type"]
        # Le gabarit calcule « durée × cadence + 1 » : (images − 1) / cadence retombe juste.
        sec = (max(1, round((frames - 1) / fps)) if cls == "PrimitiveInt"
               else (frames - 1) / fps)
        api[nid]["inputs"]["value"] = sec
    for role, value in (("frames", frames), ("width", width), ("height", height)):
        for nid in roles.get(role, []):
            api[nid]["inputs"]["value"] = value
    for nid, n in api.items():
        if n["class_type"] not in LENGTH_NODES:
            continue
        ins = n["inputs"]
        for k, v in (("width", width), ("height", height), ("length", frames)):
            if isinstance(ins.get(k), (int, float)) and not isinstance(ins.get(k), bool):
                ins[k] = v
    if roles.get("duration") and not roles.get("frames"):
        frames = int(api[roles["duration"][0]]["inputs"]["value"] * fps) + 1
    return {"frames": frames, "fps": fps, "width": width, "height": height,
            "seconds": round(frames / fps, 2), "used_image": bool(loads and start_image)}
