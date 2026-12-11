"""core/aiodos_native.py — Les vidéos du moteur d'AIODOS lui-même (Wan 2.1, Wan 2.2,
MiniMax H3…), calculées sur ce PC ou mes machines (droit AIODOS « engines:native »).

Demande de Matthieu (30/11/2026) : « sortir une série de plans avec Wan 2.2 en local, en
passant par AIODOS ». AIODOS a ses propres modèles (stable-diffusion.cpp, fichiers GGUF
téléchargés dans AIODOS) ; jusqu'ici une application ne pouvait lui envoyer que des
gabarits ComfyUI (core/comfy_aiodos). Ce module lit la liste de ses modèles et lui confie
une vidéo par plan.

Clés de moteur dans PANDORA : « aiodos:<modèle> » (« aiodos:wan2.2-ti2v-5b »).

Pas de repli silencieux : AIODOS pas prêt, droit manquant, licence non acceptée ou modèle
absent = une erreur qui dit le geste à faire.
"""
from __future__ import annotations

import os
import threading
import time
import uuid

PREFIX = "aiodos:"
SCOPE = "engines:native"
FEATURE = "engines.native"
CANCELLED = "Génération annulée."
_CACHE_S = 60.0
_cache: dict = {"at": 0.0, "models": None}
_lock = threading.Lock()


def is_native(key: str) -> bool:
    return str(key or "").startswith(PREFIX)


def model_id(key: str) -> str:
    return str(key or "")[len(PREFIX):] if is_native(key) else ""


def key_for(model: str) -> str:
    return PREFIX + str(model)


def ready() -> tuple[bool, str]:
    """AIODOS peut-il calculer une vidéo avec ses modèles ? (oui, "") ou (non, le geste)."""
    from core import aiodos as _ad
    from core.i18n import translate as _t
    st = _ad.status()
    if st.state != "ready":
        return False, _t("AIODOS n'est pas prêt : {message} Paramètres → AIODOS.").format(
            message=(st.message or st.state).rstrip(".") + ".")
    feats = set(st.features or ())
    if FEATURE not in feats or "jobs" not in feats:
        return False, _t("Cette version d'AIODOS ne prête pas encore ses modèles aux "
                         "applications : laissez-la se mettre à jour.")
    if SCOPE not in set(st.scopes or ()):
        return False, _t("PANDORA n'a pas le droit d'utiliser les modèles d'AIODOS : "
                         "Paramètres → AIODOS → « Demander l'accès manquant ».")
    return True, ""


def models(kind: str = "video", refresh: bool = False) -> list[dict]:
    """Les modèles d'AIODOS (dicts d'AIODOS : id, label, sizes, fps, frames, license…),
    gardés une minute ; [] si AIODOS n'est pas prêt (jamais d'exception)."""
    with _lock:
        fresh = _cache["models"] is not None and time.time() - _cache["at"] < _CACHE_S
        if fresh and not refresh:
            found = _cache["models"]
            return [m for m in found if kind is None or m.get("kind") == kind]
    ok, _why = ready()
    if not ok:
        return []
    try:
        from core import aiodos as _ad
        found = _ad.client().native.models()
    except Exception:
        return []
    with _lock:
        _cache.update(at=time.time(), models=list(found))
    return [m for m in found if kind is None or m.get("kind") == kind]


#: Les modèles vidéo du catalogue d'AIODOS (relevé du 04/12/2026), montrés quand AIODOS
#: n'est pas joignable (pas installé, fermé, accès à demander, trop ancien) : le menu des
#: moteurs annonce ce qu'AIODOS apporte au lieu de n'offrir que MiniMax H3 (constat de
#: Matthieu, 04/12/2026). Le bandeau du Studio dit quoi faire ; rien ne part tant
#: qu'AIODOS n'est pas prêt (ready()).
KNOWN = (
    {"id": "minimax-h3", "label": "MiniMax H3", "rank": 1, "fps": 24,
     "frames": {"base": 5, "step": 17, "max": 260, "default": 56},
     "sizes": [{"width": 864, "height": 480}], "license": "MiniMax H3 Community License"},
    {"id": "ltx-2.5", "label": "LTX-2.5", "rank": 2, "fps": 24,
     "frames": {"base": 1, "step": 8, "max": 121, "default": 49},
     "sizes": [{"width": 768, "height": 512}], "license": "LTX-2 Community License"},
    {"id": "wan2.2-t2v-a14b", "label": "Wan 2.2 A14B", "rank": 3, "fps": 16,
     "frames": {"base": 1, "step": 4, "max": 81, "default": 33},
     "sizes": [{"width": 832, "height": 480}], "license": "Apache-2.0"},
    {"id": "wan2.2-ti2v-5b", "label": "Wan 2.2 TI2V 5B", "rank": 4, "fps": 24,
     "frames": {"base": 1, "step": 4, "max": 121, "default": 49},
     "sizes": [{"width": 1280, "height": 704}], "license": "Apache-2.0"},
    {"id": "wan2.1-t2v-1.3b", "label": "Wan 2.1", "rank": 5, "fps": 16,
     "frames": {"base": 1, "step": 4, "max": 161, "default": 33},
     "sizes": [{"width": 832, "height": 480}], "license": "Apache-2.0"},
)


def catalog(kind: str = "video") -> list[dict]:
    """Les modèles à montrer : ceux d'AIODOS s'il répond, sinon le catalogue connu (KNOWN),
    marqués `"offline": True`."""
    found = models(kind)
    if found:
        return found
    if kind not in (None, "video"):
        return []
    return [dict(m, kind="video", offline=True) for m in KNOWN]


def forget() -> None:
    with _lock:
        _cache.update(at=0.0, models=None)


def describe(key: str) -> dict | None:
    """Le modèle d'une clé « aiodos:<id> », s'il est connu (cache)."""
    mid = model_id(key)
    return next((m for m in catalog(None) if m.get("id") == mid), None)


def engine_label(m: dict) -> str:
    """Libellé du menu des moteurs : « Wan 2.2 TI2V 5B · AIODOS  (0 $) », avec ce qui
    manque (licence à accepter, modèle à télécharger)."""
    from core.i18n import translate as _t
    label = f"{m.get('label') or m.get('id')} · AIODOS  (0 $)"
    if m.get("offline"):
        label += "  — " + _t("AIODOS pas encore prêt")
    elif not m.get("license_accepted", True):
        label += "  — " + _t("licence à accepter dans AIODOS")
    elif not m.get("ready_here", True):
        label += "  — " + _t("à télécharger dans AIODOS")
    return label


# ── Réglages d'un plan → demande AIODOS ──────────────────────────────────────

def frames_for(m: dict, seconds: float) -> int:
    """Le nombre d'images permis le plus proche de la durée voulue (base + k × pas)."""
    rule = m.get("frames") or {}
    base, step = int(rule.get("base") or 1), max(1, int(rule.get("step") or 1))
    top = int(rule.get("max") or base)
    fps = float(m.get("fps") or 16)
    want = max(base, min(top, round(float(seconds or 0) * fps)))
    k = round((want - base) / step)
    return max(base, min(top, base + k * step))


def size_for(m: dict, ratio: str = "16:9") -> tuple[int, int]:
    """La taille du modèle dont le format est le plus proche du format demandé (à format
    égal, la plus grande)."""
    sizes = [(int(s["width"]), int(s["height"])) for s in m.get("sizes") or ()
             if isinstance(s, dict) and s.get("width") and s.get("height")]
    if not sizes:
        return 832, 480
    try:
        a, b = (float(x) for x in str(ratio or "16:9").split(":"))
        want = a / b
    except (ValueError, ZeroDivisionError):
        want = 16 / 9
    return min(sizes, key=lambda s: (round(abs(s[0] / s[1] - want), 3), -(s[0] * s[1])))


def resolution_option(key: str) -> tuple[str, str]:
    """L'entrée unique du menu Résolution pour un modèle d'AIODOS : sa taille vient du
    modèle (size_for, selon le ratio), pas d'un palier choisi — « 480p — fixée par le
    modèle » (le menu proposait 1080p, constat 03/12/2026)."""
    from core.i18n import translate as _t
    m = describe(key) or {}
    sizes = [(int(s["width"]), int(s["height"])) for s in m.get("sizes") or ()
             if isinstance(s, dict) and s.get("width") and s.get("height")]
    short = max((min(w, h) for w, h in sizes), default=480)
    return (f"{short}p — " + _t("fixée par le modèle"), f"{short}p")


def _elapsed(seconds) -> str:
    """« 12 min » / « 1 h 05 » pour un temps de calcul."""
    minutes = int(seconds or 0) // 60
    return f"{minutes // 60} h {minutes % 60:02d}" if minutes >= 60 else f"{minutes} min"


def run(key: str, prompt: str, *, seconds: float = 5.0, ratio: str = "16:9", seed=None,
        negative: str = "", label: str = "PANDORA", dest_dir: str | None = None,
        progress=None, is_cancelled=None) -> dict:
    """Une vidéo par le moteur d'AIODOS → {"path", "machine", "model", "seconds", "seed",
    "frames", "fps", "width", "height"}. Lève RuntimeError (message pour l'utilisateur)."""
    from aiodos_client import errors as _err
    from core import aiodos as _ad
    from core.i18n import translate as _t

    def say(pct, msg):
        if progress:
            try:
                progress(pct, msg)
            except Exception:
                pass

    ok, why = ready()
    if not ok:
        raise RuntimeError(why)
    m = describe(key)
    if m is None:
        raise RuntimeError(_t("AIODOS ne connaît pas ce modèle ({model}) : mettez AIODOS à "
                              "jour.").format(model=model_id(key)))
    if not m.get("license_accepted", True):
        notice = (m.get("notice") or "").strip()
        raise RuntimeError(_t("La licence de {name} n'est pas encore acceptée dans AIODOS : "
                              "lisez-la et acceptez-la dans AIODOS (Images et vidéos → "
                              "Modèles).").format(name=m.get("label")) + (
                                  f"\n\n{notice}" if notice else ""))
    width, height = size_for(m, ratio)
    frames = frames_for(m, seconds)
    ai = _ad.client()
    where = _ad.job_where(_ad.COMPUTE_AIODOS)
    job = None
    try:
        say(4, _t("AIODOS — envoi du travail…"))
        job = ai.native.submit(m["id"], str(prompt), frames=frames, width=width, height=height,
                               seed=seed, negative=negative or None, label=str(label)[:120],
                               client_ref=f"pandora:native:{uuid.uuid4().hex}", where=where,
                               cancel=is_cancelled)
        for ev in job.watch(cancel=is_cancelled):
            if ev.kind == "job":
                p = ev.job.progress
                msg = f"AIODOS — {p.message}" if p.message else _t("AIODOS — calcul en cours…")
                # Une vidéo longue (Wan 2.2 5B en 1280 × 704 : ~35 min sur une carte de 8 Go)
                # restait muette à 0 % (constat du 04/12/2026) : le temps écoulé, toujours,
                # et les pas quand AIODOS les dit (AIODOS 1.0.2, imaging/steps).
                if ev.job.status == "in_progress" and not p.eta_s and (p.elapsed_s or 0) >= 60:
                    msg = _t("AIODOS — calcul en cours · {time} écoulées").format(
                        time=_elapsed(p.elapsed_s)) + (f" · {p.message}" if p.message else "")
                say(p.percent, msg)
            elif ev.kind == "unreachable":
                say(None, _t("AIODOS ne répond plus — nouvel essai…"))
        if job.status == "cancelled":
            raise RuntimeError(CANCELLED)
        if job.status == "failed":
            unit = next((u for u in job.units if u.status == "failed"
                         and isinstance(u.error, dict) and u.error.get("message")), None)
            reason = (unit.error.get("message") if unit else None) or \
                (job.error or {}).get("message") or _t("aucune unité n'a pu se faire.")
            raise RuntimeError(_t("Échec côté AIODOS : {reason}").format(reason=reason))
        say(96, _t("AIODOS — rapatriement des fichiers…"))
        from core.comfy_aiodos import results_root
        folder = dest_dir or os.path.join(results_root(), f"{job.id}_{uuid.uuid4().hex[:6]}")
        paths = job.download(folder, stem=f"aiodos_{m['id']}", cancel=is_cancelled)
    except _err.Cancelled:
        raise RuntimeError(CANCELLED) from None
    except _err.AiodosError as e:
        raise RuntimeError(_ad.humanize(e)) from None
    if not paths:
        raise RuntimeError(_t("AIODOS n'a rendu aucun fichier."))
    f = paths.files[0]
    say(100, _t("AIODOS ✓ calculé par {machines}").format(machines=f.machine or "AIODOS"))
    return {"path": str(paths[0]), "machine": f.machine or "", "model": m["id"],
            "seconds": round(frames / float(m.get("fps") or 16), 2), "seed": seed,
            "frames": frames, "fps": m.get("fps"), "width": width, "height": height}
