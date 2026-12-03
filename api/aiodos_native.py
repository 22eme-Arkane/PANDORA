"""api/aiodos_native.py — Worker du Studio IA pour les modèles d'AIODOS (« aiodos:<id> » :
Wan 2.1, Wan 2.2, MiniMax H3…), calculés sur ce PC ou mes machines par AIODOS.

Mêmes signaux que les autres moteurs vidéo (api/comfy.ComfyWorker) : progress(int, str),
finished(dict), failed(str). Le calcul et ses erreurs vivent dans core/aiodos_native.
"""
from __future__ import annotations

import os
import shutil
import time

from PyQt6.QtCore import QThread, pyqtSignal


class AiodosNativeWorker(QThread):
    progress = pyqtSignal(int, str)
    finished = pyqtSignal(dict)
    failed = pyqtSignal(str)

    def __init__(self, params: dict):
        super().__init__()
        self.params = dict(params)
        self._cancelled = False
        self._last = 0

    def cancel(self):
        self._cancelled = True
        self.requestInterruption()

    def _stopped(self) -> bool:
        return self._cancelled or self.isInterruptionRequested()

    def run(self):
        from core import aiodos_native as an
        key = str(self.params.get("model") or "")
        label = (an.describe(key) or {}).get("label") or an.model_id(key)

        def prog(pct, msg):
            if pct is not None:
                self._last = max(self._last, min(97, int(pct)))
            self.progress.emit(self._last, msg)

        try:
            if self.params.get("image_path"):
                prog(2, f"{label} — " + "image de départ ignorée : le moteur d'AIODOS part "
                     "de la description seule pour l'instant")
            # Le prompt FINAL du Studio part tel quel ; sinon traduit (comme ComfyUI et sd.cpp)
            from api.video_engines import engine_prompt
            out = an.run(key, engine_prompt(self.params),
                         seconds=float(self.params.get("duration") or 5),
                         ratio=str(self.params.get("aspect_ratio") or "16:9"),
                         seed=self.params.get("seed"),
                         negative=str(self.params.get("negative_prompt") or ""),
                         label=f"PANDORA · {label}", progress=prog,
                         is_cancelled=self._stopped)
        except RuntimeError as e:
            if str(e) == an.CANCELLED and self._stopped():
                return
            self.failed.emit(str(e))
            return
        except Exception as e:                       # jamais de plantage du Studio
            self.failed.emit(f"AIODOS : {e}")
            return
        from api.comfy import _video_output_dir
        from api.h3_local import _to_mp4
        src = out["path"]
        ext = os.path.splitext(src)[1].lower() or ".webm"
        local = os.path.join(_video_output_dir(),
                             f"aiodos_{out['model']}_{int(time.time())}{ext}")
        shutil.move(src, local)
        if ext in (".webm", ".mkv", ".gif", ".webp"):
            local = _to_mp4(local)
        self.progress.emit(100, f"{label} ✓  0 $  ·  {out.get('machine') or 'AIODOS'}")
        if not self._stopped():
            self.finished.emit({
                "url": "",
                "local_path": local,
                "duration": out.get("seconds") or self.params.get("duration") or 0,
                "resolution": f"{out.get('width')}×{out.get('height')}",
                "model": f"aiodos-{out['model']}",
                "credits_used": 0.0,
                "seed": out.get("seed"),
            })
