"""Raccord IA — l'assistant réalisateur des moods (demande Matthieu, 19/11/2026).

Avant de générer le mood d'un plan, on regarde le mood du plan PRÉCÉDENT :
s'il y a continuité (même séquence, pas d'ellipse), une IA de vision relève ce
qui doit rester raccord — lumière, heure, météo, éléments fixes du décor, état
des costumes, côté des personnages, accessoires — et écrit une consigne de
raccord pour le plan suivant, sans toucher au texte du plan.

Trois réglages, tous facultatifs (fenêtre « Générer les Moods » et fenêtre Mood) :
  · appliquer la consigne automatiquement, ou la garder comme PROPOSITION sur le
    plan (la fenêtre Mood l'affiche et l'ajoute d'un clic) ;
  · joindre aussi le mood précédent EN IMAGE au moteur (nature « Raccord » de
    core/mood_refs), ou n'envoyer que le texte ;
  · le modèle de l'analyse : Opus par défaut, Sonnet ou Haiku pour les budgets
    plus serrés, ou le moteur choisi pour la tâche dans les Paramètres.

La référence reste le SCÉNARIO et les fiches : la consigne ne décrit que ce qui
doit être raccord, jamais une composition à recopier — sinon une erreur au plan 3
se propagerait jusqu'au plan 10.
"""
from __future__ import annotations

import base64
import json
import os
import re
from datetime import datetime

TASK = "raccord"
#: Section ajoutée au prompt du mood (et retirée avant toute nouvelle analyse).
SECTION_TITLE = "CONTINUITY WITH THE PREVIOUS SHOT"
#: Choix du modèle proposés dans l'interface : (clé du registre IA, libellé).
MODEL_CHOICES = [
    ("opus",   "Opus 5.5 — le plus fin (recommandé)"),
    ("claude", "Sonnet 5.5 — bon compromis"),
    ("haiku",  "Haiku 4.5 — économique"),
    ("",       "Moteur choisi dans les Paramètres"),
]
DEFAULT_MODEL = "opus"

_SYSTEM = """\
You are the script supervisor (continuity supervisor) of a feature film. You receive the \
PREVIOUS shot's approved mood frame (an image) and the written description of the previous \
shot and of the NEXT shot. Decide whether the next shot must match the previous one \
(same scene, continuous time, same place) or whether there is a break (new sequence, new \
place, time jump such as "later", "the next day", a flashback, a vision, an insert of a \
document or a screen).

If there is continuity, list ONLY what must stay identical in the next shot, as seen in the \
image and consistent with the written scene: light (direction, quality, colour, time of day), \
weather and atmosphere, fixed set elements and their positions, state of the costumes \
(hood up or down, bags, coats), which side of frame each character occupies relative to the \
others (180° rule), props in hand. Never describe the previous framing or poses as something \
to copy: the next shot has its own camera and action, given by its description. Never \
contradict the next shot's description. If the image contradicts the written scene, follow \
the written scene and say so.

Answer with ONE JSON object and nothing else:
{"continuity": true|false,
 "reason_fr": "<one short French sentence: why>",
 "summary_fr": "<2-3 short French sentences for the director: what is kept raccord>",
 "directives_en": "<3-6 concise English sentences for the image model, empty if no continuity>",
 "issues_fr": "<French: inconsistencies noticed in the previous frame versus the script, or empty>"}"""


# ── Plans ────────────────────────────────────────────────────────────────────

def _order_key(s: dict):
    def _i(v):
        try:
            return int(v or 0)
        except (TypeError, ValueError):
            return 0
    return (_i(s.get("seq_num")), _i(s.get("number")))


def previous_shot(shot: dict, shots: list | None = None) -> dict | None:
    """Plan qui précède `shot` dans le storyboard (séquence puis numéro), même version."""
    if shots is None:
        import core.storyboard as sb
        shots = sb.list_shots(shot.get("version_id") or sb.DEFAULT_VERSION_ID)
    ordered = sorted(shots, key=_order_key)
    ids = [s.get("id") for s in ordered]
    try:
        i = ids.index(shot.get("id"))
    except ValueError:
        return None
    return ordered[i - 1] if i > 0 else None


def active_mood(shot: dict) -> str:
    """Mood ACTIF du plan (celui de la galerie), "" s'il n'y en a pas."""
    if not shot:
        return ""
    try:
        import core.storyboard as sb
        d = sb.load_apercus(shot.get("id", ""))
        paths = [p for p in d.get("paths", []) if p and os.path.isfile(p)]
        if not paths:
            return ""
        i = min(max(0, int(d.get("active_idx", 0) or 0)), len(paths) - 1)
        return paths[i]
    except Exception:
        return ""


def same_sequence(a: dict, b: dict) -> bool:
    return str(a.get("seq_num") or "") == str(b.get("seq_num") or "")


def _shot_text(s: dict) -> str:
    """Ce que le scénario dit du plan — l'extrait d'abord, la fiche ensuite."""
    parts = []
    for k, lbl in (("seq_name", "Sequence"), ("scene_title", "Shot"),
                   ("source_excerpt", "Screenplay excerpt"), ("comments", "Notes"),
                   ("decor_name", "Location"), ("shot_time", "Time of day"),
                   ("camera_axis", "Camera axis"), ("shot_size", "Shot size")):
        v = str(s.get(k) or "").strip()
        if v:
            parts.append(f"{lbl}: {v}")
    names = ", ".join(s.get("character_names") or [])
    if names:
        parts.append(f"Characters: {names}")
    p = strip_section(str(s.get("seedance_prompt") or "")).strip()
    if p:
        parts.append("Shot description: " + p[:2200])
    return "\n".join(parts)


# ── Section de raccord dans un prompt ────────────────────────────────────────

def section(directives_en: str) -> str:
    d = " ".join((directives_en or "").split())   # un seul paragraphe
    return f"\n\n[{SECTION_TITLE}]\n{d}" if d else ""


def strip_section(prompt: str) -> str:
    """Retire une section de raccord déjà présente (pour ne jamais l'empiler)."""
    t = prompt or ""
    i = t.find("[" + SECTION_TITLE + "]")
    if i < 0:
        return t.rstrip()
    j = t.find("\n\n", i)
    return (t[:i].rstrip() + (t[j:] if j >= 0 else "")).rstrip()


def apply_to_prompt(prompt: str, directives_en: str) -> str:
    return strip_section(prompt) + section(directives_en)


# ── Analyse ──────────────────────────────────────────────────────────────────

def _image_block(path: str) -> dict:
    """Image envoyée à la vision — réduite à 1568 px de grand côté (le maximum
    utile à Claude) et en JPEG : un mood Seedream de 3416 px en PNG pèse
    plusieurs Mo pour rien."""
    try:
        from PIL import Image
        import io
        im = Image.open(path).convert("RGB")
        im.thumbnail((1568, 1568))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=88)
        data, mt = buf.getvalue(), "image/jpeg"
    except Exception:
        with open(path, "rb") as f:
            data = f.read()
        ext = os.path.splitext(path)[1].lower()
        mt = {".png": "image/png", ".webp": "image/webp"}.get(ext, "image/jpeg")
    return {"type": "image", "source": {"type": "base64", "media_type": mt,
                                        "data": base64.standard_b64encode(data).decode()}}


def _parse(text: str) -> dict:
    t = (text or "").strip()
    m = re.search(r"\{.*\}", t, re.S)
    if not m:
        raise ValueError("réponse sans JSON")
    d = json.loads(m.group(0))
    return {
        "continuity": bool(d.get("continuity")),
        "reason_fr": str(d.get("reason_fr") or "").strip(),
        "summary_fr": str(d.get("summary_fr") or "").strip(),
        "directives_en": str(d.get("directives_en") or "").strip(),
        "issues_fr": str(d.get("issues_fr") or "").strip(),
    }


def analyze(shot: dict, shots: list | None = None, model: str = DEFAULT_MODEL,
            chat_fn=None) -> dict:
    """Analyse de raccord du plan `shot` d'après le mood de son plan précédent.

    Renvoie toujours un dict :
      status    : "raccord" | "rupture" | "sans_precedent" | "erreur"
      prev_id, prev_mood, reason_fr, summary_fr, directives_en, issues_fr, model, at
    Aucun appel IA si le plan précédent manque, n'a pas de mood, ou appartient à
    une autre séquence (rupture évidente — pas la peine de payer pour le savoir).
    `chat_fn` sert aux tests (même signature que core.ai_provider.chat_engine).
    """
    out = {"status": "", "prev_id": "", "prev_mood": "", "reason_fr": "",
           "summary_fr": "", "directives_en": "", "issues_fr": "",
           "model": model or "", "at": datetime.now().isoformat(timespec="seconds")}
    prev = previous_shot(shot, shots)
    if prev is None:
        out.update(status="sans_precedent", reason_fr="Premier plan du storyboard.")
        return out
    out["prev_id"] = prev.get("id", "")
    if not same_sequence(prev, shot):
        out.update(status="rupture", reason_fr="Nouvelle séquence : pas de raccord avec le plan précédent.")
        return out
    img = active_mood(prev)
    if not img:
        out.update(status="sans_precedent",
                   reason_fr="Le plan précédent n'a pas encore de mood : rien à raccorder.")
        return out
    out["prev_mood"] = img
    user = [
        _image_block(img),
        {"type": "text", "text": (
            "PREVIOUS SHOT (the image above is its approved mood frame):\n"
            + _shot_text(prev)
            + "\n\nNEXT SHOT (to be generated):\n" + _shot_text(shot))},
    ]
    if chat_fn is None:
        from core.ai_provider import chat_engine as chat_fn
    try:
        txt = chat_fn(model, _SYSTEM, [{"role": "user", "content": user}],
                      max_tokens=1200, task=TASK)
        d = _parse(txt)
    except Exception as e:
        out.update(status="erreur", reason_fr=f"Analyse impossible : {str(e)[:160]}")
        return out
    out.update(d)
    out.pop("continuity", None)
    out["status"] = "raccord" if d["continuity"] and d["directives_en"] else "rupture"
    if out["status"] == "rupture":
        out["directives_en"] = ""
    return out


def record(shot_id: str, result: dict, applied: bool) -> None:
    """Range le résultat sur le plan (champ `raccord`) — lu par la fenêtre Mood.

    On relit le plan sur disque avant d'écrire : le dict d'un lot peut dater du
    début du lot."""
    try:
        import core.storyboard as sb
        s = sb.get_shot(shot_id)
        if not s:
            return
        r = dict(result or {})
        r["applied"] = bool(applied)
        s["raccord"] = r
        sb.save_shot(s, s.get("version_id") or sb.DEFAULT_VERSION_ID)
    except Exception:
        pass


def status_line(r: dict) -> str:
    """Une ligne lisible pour l'interface (français ; traduite par l'appelant)."""
    st = (r or {}).get("status", "")
    if st == "raccord":
        return "🎬 Raccord : " + (r.get("summary_fr") or r.get("reason_fr") or "")
    if st == "rupture":
        return "🎬 Pas de raccord — " + (r.get("reason_fr") or "")
    if st == "erreur":
        return "⚠ Raccord IA — " + (r.get("reason_fr") or "")
    return "🎬 " + (r.get("reason_fr") or "")
