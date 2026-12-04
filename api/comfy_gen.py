"""api/comfy_gen.py — Générer un plan avec un gabarit vidéo officiel de ComfyUI
(Wan 2.2, LTX-2, Hunyuan Video 1.5, Kandinsky 5…) : clés « comfy_gen:<gabarit> ».

Même déroulé que le worker MiniMax H3 (api/comfy.ComfyWorker : serveur de ce PC
ou calcul par AIODOS, pré-vol des modèles, rapatriement, WebM → MP4) ; seul le
remplissage change — core/comfy_gen.prepare, générique (prompt, négatif, graine,
image de départ, taille, durée). 0 $.
"""
from __future__ import annotations

from api.comfy import ComfyWorker


class ComfyGenWorker(ComfyWorker):
    """params : ceux de ComfyWorker + `comfy_template` (nom du gabarit)."""

    def __init__(self, params: dict):
        from core import comfy_gen as _g
        params = dict(params)
        name = params.get("comfy_template") or _g.template_name(params.get("model_key", ""))
        params["comfy_template"] = name
        entry = next((e for e in _g.catalog() if e["name"] == name), None) or {}
        params.setdefault("engine_label", entry.get("title") or name or "ComfyUI")
        # Un gabarit « texte → vidéo » n'a pas d'entrée d'image : ne rien déposer.
        # Aucun gabarit de génération ne prend d'image de fin.
        if not int(entry.get("loads") or 0):
            params.pop("image_path", None)
        params.pop("end_image_path", None)
        super().__init__(params)

    def _load_and_fill(self, base: str | None) -> dict:
        from core import comfy as _cf
        from core import comfy_gen as _g
        from core import comfy_image as _ci
        from core import comfy_workflow as _wf
        from api.video_engines import engine_prompt
        name = self.params.get("comfy_template") or ""
        if not name:
            raise ValueError("Aucun gabarit ComfyUI choisi.")
        wf = _ci.load_template(base, name)
        if base:
            info = _cf.fetch_object_info(base)
            _ci.remember_object_info(info)
        else:
            info = _ci.saved_object_info()
        self._object_info = info
        api = _wf.to_api(wf, info)
        start = self.params.get("_comfy_image") or None
        res = _g.prepare(
            name, api, info, engine_prompt(self.params),
            negative=str(self.params.get("negative_prompt") or ""),
            seed=self.params.get("seed"), start_image=start,
            resolution=str(self.params.get("resolution") or "480p"),
            ratio=str(self.params.get("aspect_ratio") or "16:9"),
            seconds=float(self.params.get("duration") or 5))
        self.params["duration"] = res["seconds"]
        self.params["resolution"] = f"{min(res['width'], res['height'])}p"
        return _wf.prune_unreachable(api, info)
