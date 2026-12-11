import os
from datetime import datetime
from PyQt6.QtWidgets import (
    QScrollArea, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QMessageBox, QCheckBox, QComboBox, QFrame, QLabel, QDialog, QLineEdit,
    QSlider, QSpinBox, QProgressBar,
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread
from PyQt6.QtGui import QPixmap, QIntValidator
from ui.styles import C
from ui.widgets import section_label, combo, toggle_row, prompt_block, ProgressBlock, HelpBlock, show_api_error
from core.history import save_to_history
from core.config import get_output_dir
from core.worker import GenerationWorker, abandon_thread, is_running
from core.i18n import translate
from api.enhance import EnhanceWorker
from davinci.bridge import resolve
from davinci.importer import import_result
import core.casting as casting_api
import core.accessories as acc_api
import core.vehicles as veh_api
import core.storyboard as sb_api

# ── Catalogue moteurs de génération — classement ELO Avril 2026 ──────────────
# Ordre : du plus performant au moins performant (ELO vidéo April 2026)

_ENGINES = [
    ("Seedance 2.0  (recommandée)", "seedance-2.0"),        # Défaut — optimisé dans Pandora
    # Seedance 2.5 : plan-séquence jusqu'à 30 s et jusqu'à 50 références ; le
    # 1080p est arrivé chez fal (relu le 24/09/2026, 1,164 $/s), toujours pas
    # de 4K, et 56 % plus cher à résolution égale. Elle ne REMPLACE donc pas
    # la 2.0 — le libellé annonce les deux faces.
    ("Seedance 2.5  (30 s · 1080p max)", "seedance-2.5"),
    # Flux 3 (BFL, fal 2026-08-04) : audio natif, 5-20 s, PAS d'images de
    # référence (fiches décrites en texte). Le palier Brouillon sort à $0.06/s
    # pour trier avant d'affiner — l'économie n'existe QUE si on jette des
    # plans (test core/flux3_family : tout garder coûte PLUS cher).
    ("Flux 3  (audio natif · 5-20 s)",  "flux-3"),
    ("Flux 3 Brouillon  (~$0.06/s)",    "flux-3-draft"),
    # MiniMax H3 / Hailuo 3.0 (fal 2026-09-13) : audio natif, 5-15 s, trois
    # paliers. Et H3 SUR VOTRE MACHINE : ComfyUI (rendu local par défaut) ou
    # le serveur sd.cpp pour 8 Go — 0 $. Les fiches sont décrites en texte
    # (pas de référence-vidéo depuis le Studio pour l'instant).
    ("MiniMax H3  (audio · 5-15 s)",            "minimax-h3"),
    ("MiniMax H3 Max  (1080p)",                 "minimax-h3-max"),
    ("MiniMax H3 Max Turbo  (rapide)",          "minimax-h3-max-turbo"),
    ("ComfyUI · MiniMax H3 local  (0 $)",       "comfy"),
    ("MiniMax H3 local · sd.cpp  (0 $ · 8 Go)", "minimax-h3-local"),
    # Moteurs fal relus fiche par fiche le 24/09/2026 (api/video_engines) :
    # tous branchés — les mentions « prochainement » dataient d'avant.
    ("Happy Horse 1.1  (réfs · 720p/1080p)", "happy-horse-1.0"), # n°1 ELO
    ("Kling v3 Pro  (1080p · audio)",        "kling-v3-pro"),    # n°3 ELO
    ("Kling O3 Pro  (audio · 3-15 s)",       "kling-o3-pro"),
    ("Kling O3 Standard  (éco · 3-15 s)",    "kling-o3-standard"),
    ("Kling O3 4K  (4K natif)",              "kling-o3-4k"),
    ("Veo 3.1  (Google · audio · 4-8 s)",    "veo-3.1"),
    ("Veo 3.1 Fast  (Google · audio)",       "veo-3.1-fast"),
    ("Veo 3.1 Lite  (Google · éco)",         "veo-3.1-lite"),
    ("Sora 2  (OpenAI · 720p · 4-20 s)",     "sora-2"),
    ("Sora 2 Pro  (OpenAI · 1080p · 4-20 s)", "sora-2-pro"),
    ("Wan 3.0  (Alibaba · audio · 2-30 s)",  "wan-3.0"),
    ("MAGI-2  (Sand AI · audio · 4-30 s)",   "magi-2"),
    ("PixVerse v6  (éco · 1-15 s)",          "pixverse-v6"),
    ("Gemini Omni Flash 1.1  (Google · 3-10 s)", "gemini-omni-flash-1.1"),
    ("Grok Imagine 1.5  (xAI · 1-15 s)",     "grok-video-1.5"),
    ("LTX-2.3 Pro  (Lightricks · image de fin)", "ltx-2.3"),
    ("Seedance 2.0 Fast",               "seedance-2.0-fast"), # Rapide — qualité réduite
    ("Seedance 2.0 Mini",               "seedance-2.0-mini"), # éco — début+fin + audio
    ("Seedance 1.5 Pro",                "seedance-1.5-pro"),  # début+fin + audio natif
    ("Gemini Omni Flash",               "gemini-omni-flash"), # Google — audio natif
    ("Grok Video",                      "grok-video"),        # xAI — audio
    ("LTX-2  (1080p-2160p · audio)",    "ltx-2"),             # Lightricks
]

_SEEDANCE_ENGINES    = {"seedance-2.0", "seedance-2.0-fast", "seedance-2.5"}
# Autres moteurs qui REÇOIVENT les images de référence du Studio (casting, décor,
# style, inspiration) : MAGI-2 par son endpoint reference-to-video (11/12/2026).
_REF_IMAGE_ENGINES   = {"magi-2"}
# Résolution imposée par l'endpoint (une seule valeur). Veo et Sora en sont
# SORTIS le 24/09/2026 : fal les propose en 720p → 4K, facturés à la seconde.
_FIXED_RES_ENGINES   = {"kling-v3-pro", "kling-o3-4k", "kling-o3-pro", "kling-o3-standard", "sora-2"}
# Ratio imposé (16:9) : Veo n'accepte que 16:9 / 9:16 — le worker ramène tout
# autre choix à 16:9, on ne laisse donc pas croire qu'un 1:1 partira.
_FIXED_RATIO_ENGINES = {"veo-3.1", "veo-3.1-fast", "veo-3.1-lite", "kling-v3-pro", "kling-o3-4k"}
# Moteurs sans support natif d'images de référence (fallback texte uniquement)
_TEXT_FALLBACK_ENGINES = {"kling-v3-pro", "kling-o3-4k", "veo-3.1", "sora-2",
                          "seedance-1.5-pro", "ltx-2",
                          "seedance-2.0-mini", "gemini-omni-flash", "grok-video",
                          # Relevé fal 24/09/2026 : aucun de ceux-ci ne prend
                          # d'images de référence (image de départ/fin seulement).
                          "kling-o3-pro", "kling-o3-standard", "veo-3.1-fast",
                          "veo-3.1-lite", "sora-2-pro", "wan-3.0", "ltx-2.3",
                          "gemini-omni-flash-1.1", "grok-video-1.5",
                          # Flux 3 : aucun mécanisme de références visuelles →
                          # les fiches sont DÉCRITES en texte, jamais perdues.
                          "flux-3", "flux-3-draft",
                          # H3 : la référence-vidéo n'est pas encore envoyée
                          # depuis le Studio ; local et ComfyUI n'en ont pas.
                          "minimax-h3", "minimax-h3-max", "minimax-h3-max-turbo",
                          "minimax-h3-local", "comfy"}
_ENGINE_RES_FORCED   = {
    "kling-v3-pro":      "1080p",
    "kling-o3-4k":       "4K",
    "kling-o3-pro":      "1080p",
    "kling-o3-standard": "1080p",
    "sora-2":            "720p",     # la fiche Sora 2 (non Pro) ne documente que 720p
}
# Résolutions disponibles par moteur — (label affiché, valeur API), premier = défaut
_ENGINE_RESOLUTIONS = {
    # 4K natif Seedance 2.0 VALIDÉ en réel (Matthieu 2026-07-05) → EN TÊTE de liste.
    # Valeur API "4k" (minuscule). Tarif = formule fal.ai (H×W×durée×24/1024 tokens
    # × $0.008/1000) ≈ $1.56/s en 3840×2160. Défaut = 720p (voir _ENGINE_DEFAULT_RES).
    # Prix RECOPIÉS de core/pricing._PER_SECOND (seule source) — relevé fal.ai 2026-08-09.
    "seedance-2.0":      [("4K  (~$1.56/s)", "4k"), ("1080p  (~$0.68/s)", "1080p"), ("720p  (~$0.30/s)", "720p"), ("480p  (~$0.14/s)", "480p")],
    "seedance-2.0-fast": [("480p  (~$0.11/s)", "480p"),  ("720p  (~$0.24/s)", "720p")],
    # 2.5 : pas de 1080p ni de 4K chez fal — la liste ne doit proposer que ce
    # que l'endpoint accepte réellement (sinon l'appel échoue).
    # 2.5 : 720p en tête (défaut) — le 1080p est arrivé chez fal (24/09/2026) à
    # 1,164 $/s, 2,5 × le 720p : proposé, jamais choisi par défaut.
    "seedance-2.5":      [("720p  (~$0.47/s)", "720p"), ("1080p  (~$1.16/s)", "1080p"), ("480p  (~$0.22/s)", "480p")],
    "flux-3":            [("1080p  (~$0.29/s)", "1080p"), ("720p  (~$0.17/s)", "720p")],
    "flux-3-draft":      [("720p  (~$0.06/s)", "720p")],
    # Prix relus fiche par fiche sur fal.ai le 24/09/2026 (core/pricing).
    "kling-v3-pro":      [("1080p  (~$0.168/s · audio)", "1080p")],
    "kling-o3-pro":      [("1080p  (~$0.14/s · audio)", "1080p")],
    "kling-o3-standard": [("1080p  (~$0.112/s · audio)", "1080p")],
    "kling-o3-4k":       [("4K  (~$0.42/s)", "4K")],
    "veo-3.1":           [("720p  (~$0.40/s · audio)", "720p"), ("1080p  (~$0.40/s · audio)", "1080p"), ("4K  (~$0.60/s)", "4k")],
    "veo-3.1-fast":      [("720p  (~$0.15/s · audio)", "720p"), ("1080p  (~$0.15/s · audio)", "1080p"), ("4K  (~$0.35/s)", "4k")],
    "veo-3.1-lite":      [("720p  (~$0.05/s · audio)", "720p"), ("1080p  (~$0.08/s · audio)", "1080p")],
    "sora-2":            [("720p  (~$0.10/s)", "720p")],
    "sora-2-pro":        [("720p  (~$0.30/s)", "720p"), ("1080p  (~$0.50/s · 1792×1024)", "1080p"),
                          ("1080p natif  (~$0.70/s · 1920×1080)", "true_1080p")],
    "wan-3.0":           [("720p  (~$0.10/s)", "720p"), ("480p  (~$0.05/s)", "480p"), ("1080p  (~$0.20/s)", "1080p")],
    "magi-2":            [("1080p  (~$0.10/s · audio)", "1080p")],
    # PixVerse v6 : sans / avec audio.
    "pixverse-v6":       [("720p  (~$0.045-0.06/s)", "720p"), ("1080p  (~$0.09-0.115/s)", "1080p"),
                          ("540p  (~$0.035-0.045/s)", "540p"), ("360p  (~$0.025-0.035/s)", "360p")],
    "gemini-omni-flash-1.1": [("720p  (~$0.10/s)", "720p"), ("360p  (~$0.03/s)", "360p"),
                              ("1080p  (~$0.15/s)", "1080p"), ("4K  (~$0.30/s)", "4k")],
    "grok-video-1.5":    [("720p  (~$0.14/s)", "720p"), ("480p  (~$0.08/s)", "480p"), ("1080p  (~$0.25/s)", "1080p")],
    "ltx-2.3":           [("1080p  (~$0.08/s)", "1080p"), ("1440p  (~$0.16/s)", "1440p"), ("2160p  (~$0.32/s)", "2160p")],
    "happy-horse-1.0":   [("1080p  (~$0.28/s)", "1080p"),  ("720p  (~$0.14/s)", "720p")],
    "seedance-1.5-pro":  [("720p  (~$0.05/s)", "720p"), ("1080p", "1080p")],
    "seedance-2.0-mini": [("480p  (~$0.072/s)", "480p"), ("720p  (~$0.155/s)", "720p")],
    "gemini-omni-flash": [("720p  (~$0.125/s)", "720p"), ("1080p", "1080p")],
    "grok-video":        [("480p  (~$0.05/s)", "480p"), ("720p  (~$0.07/s)", "720p")],
    "ltx-2":             [("1080p  (~$0.06/s)", "1080p"), ("1440p  (~$0.12/s)", "1440p"), ("2160p  (~$0.24/s)", "2160p")],
    # MiniMax H3 (tarif plein de core/h3_family) : 2K/4K = agrandissement.
    "minimax-h3":           [("768p  (~$0.06/s)", "768p"), ("480p  (~$0.05/s)", "480p"),
                             ("2K  (agrandi · ~$0.13/s)", "2k"), ("4K  (agrandi · ~$0.16/s)", "4k")],
    "minimax-h3-max":       [("768p  (~$0.08/s)", "768p"), ("1080p  (~$0.16/s)", "1080p"), ("480p  (~$0.05/s)", "480p")],
    "minimax-h3-max-turbo": [("768p  (~$0.04/s)", "768p"), ("1080p  (~$0.08/s)", "1080p"), ("480p  (~$0.025/s)", "480p")],
    # ComfyUI : 480p = le défaut du gabarit officiel (0,4 MP) ; 768p natif mais 2,5× plus lourd.
    "comfy":                [("480p  (défaut officiel · 8 Go)", "480p"), ("768p  (natif · plus de VRAM)", "768p")],
    # sd.cpp : la « résolution » est un préréglage (petit côté × pas).
    "minimax-h3-local":     [("Rapide — 384×672 · ~1,5 min pour 2,3 s", "rapide"),
                             ("Qualité — 768×1344 · ~28 min pour 2,3 s", "qualite")],
}
# Résolution par défaut par moteur (sinon = 1er item du menu). Seedance : 720p par
# défaut même si le 4K est désormais en tête (Matthieu sort rarement en 1080p/4K).
_ENGINE_DEFAULT_RES = {"seedance-2.0": "720p"}
# Durée maximale acceptée par l'endpoint pour les moteurs HORS famille
# Seedance (relevé fal 24/09/2026) ; les autres gardent le plafond de 15 s.
# Table UNIQUE dans core/target_engine : le storyboard lit la même.
from core.target_engine import ENGINE_MAX_DURATION as _ENGINE_MAX_DURATION  # noqa: E402
# Moteurs disponibles dans le tab DaVinci Edit (workflow testé et validé uniquement)
_DAVINCI_ENGINES = [e for e in _ENGINES if e[1] in _SEEDANCE_ENGINES]


def _make_ext_worker(model: str, params: dict):
    from api.video_engines import (
        Veo3Worker, KlingWorker, KlingO3Worker,
        HappyHorseWorker, PixVerseV6Worker, Sora2Worker,
        Seedance15Worker, LTX2Worker,
        GeminiOmniFlashWorker, Seedance20MiniWorker, GrokVideoWorker,
        Flux3Worker, H3Worker, H3MaxWorker, H3MaxTurboWorker,
        KlingO3ProWorker, KlingO3StandardWorker, Wan30Worker, LTX23Worker,
        GeminiOmniFlash11Worker, GrokVideo15Worker, Magi2Worker,
    )
    p = dict(params)
    p.setdefault("mode", "t2v")
    # Paliers d'un même worker (relevé fal 24/09/2026) : la clé choisit la variante.
    if model in ("veo-3.1-fast", "veo-3.1-lite"):
        p["variant"] = model.rsplit("-", 1)[1]
    if model == "sora-2-pro":
        p["variant"] = "pro"
    # Flux 3 : un seul worker pour les deux paliers — la clé « draft » choisit
    # le brouillon à $0.06/s (720p) ; le jeton d'affinage revient dans le
    # résultat (draft_cache_url).
    if model == "flux-3-draft":
        p["draft"] = True
    # H3 (fal, sd.cpp, ComfyUI) : le mode suit la présence d'une image de
    # départ (raccord i2v) — ces workers lisent params["mode"] pour envoyer ou
    # non l'image, et ComfyUI choisit en plus son gabarit officiel (T2V/I2V).
    if model in ("minimax-h3", "minimax-h3-max", "minimax-h3-max-turbo",
                 "minimax-h3-local", "comfy"):
        p["mode"] = "i2v" if p.get("image_path") else "t2v"
    if str(model).startswith("comfy_gen:"):
        # Gabarits vidéo officiels de ComfyUI (Wan 2.2, LTX-2, Hunyuan 1.5… :
        # core/comfy_gen, 04/12/2026), sur ce PC ou par AIODOS selon « Calcul ».
        from api.comfy_gen import ComfyGenWorker
        p["model_key"] = model
        return ComfyGenWorker(p)
    if str(model).startswith("aiodos:"):
        # Modèles d'AIODOS lui-même (Wan, MiniMax H3… : core/aiodos_native, 30/11/2026)
        from api.aiodos_native import AiodosNativeWorker
        return AiodosNativeWorker(p)
    if model == "comfy":
        from core import comfy_h3 as _h3c
        from api.comfy import ComfyWorker
        _h3c.prepare_params(p, "comfy_h3_i2v" if p["mode"] == "i2v" else "comfy_h3_t2v")
        return ComfyWorker(p)
    if model == "minimax-h3-local":
        from api.h3_local import H3LocalWorker
        return H3LocalWorker(p)
    mapping = {
        "minimax-h3":           H3Worker,
        "minimax-h3-max":       H3MaxWorker,
        "minimax-h3-max-turbo": H3MaxTurboWorker,
        "veo-3.1":           Veo3Worker,
        "veo-3.1-fast":      Veo3Worker,
        "veo-3.1-lite":      Veo3Worker,
        "kling-v3-pro":      KlingWorker,
        "kling-o3-4k":       KlingO3Worker,
        "kling-o3-pro":      KlingO3ProWorker,
        "kling-o3-standard": KlingO3StandardWorker,
        "happy-horse-1.0":   HappyHorseWorker,
        "pixverse-v6":       PixVerseV6Worker,
        "sora-2":            Sora2Worker,
        "sora-2-pro":        Sora2Worker,
        "wan-3.0":           Wan30Worker,
        "magi-2":            Magi2Worker,
        "ltx-2.3":           LTX23Worker,
        "gemini-omni-flash-1.1": GeminiOmniFlash11Worker,
        "grok-video-1.5":    GrokVideo15Worker,
        "seedance-1.5-pro":  Seedance15Worker,
        "ltx-2":             LTX2Worker,
        "gemini-omni-flash": GeminiOmniFlashWorker,
        "seedance-2.0-mini": Seedance20MiniWorker,
        "grok-video":        GrokVideoWorker,
        "flux-3":            Flux3Worker,
        "flux-3-draft":      Flux3Worker,
    }
    cls = mapping.get(model)
    return cls(p) if cls else None


def _norm_ext_result(r: dict, prompt: str = "") -> dict:
    """Normalise le résultat d'un worker externe au format attendu par les onglets."""
    out = dict(r)
    out.setdefault("video_url", out.get("url", ""))
    out.setdefault("prompt", prompt)
    out.setdefault("seed", 0)
    out.setdefault("ref_images_attempted", 0)
    out.setdefault("ref_images_sent", 0)
    out.setdefault("gcs_blocked", False)
    return out
import core.decors as dec_api
import core.camera_prefs as cam_prefs
from core.camera_data import build_camera_prompt_suffix


# ── Thumb card ────────────────────────────────────────────────────────────────

class _ThumbCard(QFrame):
    toggled = pyqtSignal(bool)

    _SZ  = 80
    _IMG = 56

    def __init__(self, item_id: str, name: str, image_path: str = "", badge: str = "?",
                 overlay_text: str = ""):
        super().__init__()
        self._id       = item_id
        self._selected = False
        self.setFixedSize(self._SZ, self._SZ + 22)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(3)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._img = QLabel()
        self._img.setFixedSize(self._IMG, self._IMG)
        self._img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if image_path and os.path.isfile(image_path):
            pix = QPixmap(image_path).scaled(
                self._IMG, self._IMG,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            pix = pix.copy(
                (pix.width()  - self._IMG) // 2,
                (pix.height() - self._IMG) // 2,
                self._IMG, self._IMG,
            )
            self._img.setPixmap(pix)
            self._img.setStyleSheet("border-radius:6px;border:none;background:transparent;")
        else:
            self._img.setText(badge)
            self._img.setStyleSheet(
                f"background:{C['bg3']};border-radius:6px;border:none;"
                f"color:{C['text_dim']};font-size:20px;"
            )

        display = name if len(name) <= 10 else name[:9] + "…"
        self._lbl = QLabel(display)
        self._lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lay.addWidget(self._img, 0, Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(self._lbl, 0, Qt.AlignmentFlag.AlignCenter)

        if overlay_text:
            ov = QLabel(overlay_text, self)
            ov.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ov.setStyleSheet(
                "background:rgba(0,0,0,0.72);color:#fff;"
                "font-size:7px;font-weight:800;font-family:'Consolas',monospace;"
                "border-radius:3px;padding:2px 4px;border:none;"
            )
            ov.adjustSize()
            ov.move(4, 4)
            ov.raise_()

        self._apply_style()

    def _apply_style(self):
        if self._selected:
            self.setStyleSheet(
                f"QFrame{{background:rgba(124,107,255,0.16);"
                f"border:2px solid {C['accent']};border-radius:10px;}}"
            )
            self._lbl.setStyleSheet(
                f"color:{C['accent']};font-size:9px;font-weight:700;background:transparent;"
            )
        else:
            self.setStyleSheet(
                f"QFrame{{background:{C['bg2']};"
                f"border:1px solid rgba(124,107,255,0.22);border-radius:10px;}}"
                f"QFrame:hover{{background:{C['bg3']};"
                f"border:1px solid rgba(124,107,255,0.58);}}"
            )
            self._lbl.setStyleSheet(
                f"color:{C['text_secondary']};font-size:9px;background:transparent;"
            )

    def set_selected(self, v: bool):
        self._selected = v
        self._apply_style()

    def is_selected(self) -> bool:
        return self._selected

    def item_id(self) -> str:
        return self._id

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self._selected = not self._selected
            self._apply_style()
            self.toggled.emit(self._selected)


# ── Casting selector ──────────────────────────────────────────────────────────

class CastingSelector(QWidget):
    context_changed = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._selected_char_ids: set[str]       = set()
        self._char_data_map:     dict[str, dict] = {}
        self._char_cards:        dict[str, _ThumbCard] = {}
        self._item_cards:        dict[str, _ThumbCard] = {}
        self._items_meta:        dict[str, dict]        = {}
        self._selected_items:    set[str]               = set()
        self._vehicle_cards:     dict[str, _ThumbCard] = {}
        self._vehicles_meta:     dict[str, dict]        = {}
        self._selected_vehicles: set[str]               = set()
        self._decor_cards:       dict[str, _ThumbCard] = {}
        self._decors_meta:       dict[str, dict]        = {}
        self._selected_decor_id: str | None             = None

        # Active shot context for auto-select & warnings
        self._active_shot: dict | None = None

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)

        # ── Helper: crée un en-tête collapsible ───────────────────────────────
        def _section_toggle(title: str) -> tuple:
            btn = QPushButton(f"▶  {title}")
            btn.setCheckable(True)
            btn.setChecked(False)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(
                f"QPushButton{{background:transparent;color:{C['text_secondary']};"
                f"font-size:10px;font-weight:700;letter-spacing:0.3px;"
                f"border:none;text-align:left;padding:2px 0;}}"
                f"QPushButton:hover{{color:{C['text_primary']};}}"
            )
            content = QWidget()
            content.setVisible(False)
            content.setStyleSheet("background:transparent;")
            def _toggle(checked, b=btn, c=content, t=title):
                c.setVisible(checked)
                b.setText(f"{'▼' if checked else '▶'}  {t}")
            btn.toggled.connect(_toggle)
            return btn, content

        _cb_ss = (
            f"QCheckBox{{color:{C['text_dim']};font-size:9px;background:transparent;"
            f"spacing:3px;}}"
            f"QCheckBox:hover{{color:{C['text_secondary']};}}"
            f"QCheckBox::indicator{{width:11px;height:11px;border:1px solid {C['border']};"
            f"border-radius:2px;background:{C['bg3']};}}"
            f"QCheckBox::indicator:checked{{background:{C['accent_dim']};"
            f"border-color:{C['accent']};}}"
        )

        # ── Characters section ────────────────────────────────────────────────
        self._char_toggle, char_content = _section_toggle("Casting")
        self._no_char_ref_cb = QCheckBox("⊘ Ne pas envoyer")
        self._no_char_ref_cb.setToolTip("Exclure les images de personnages des références visuelles")
        self._no_char_ref_cb.setStyleSheet(_cb_ss)
        _char_hrow = QHBoxLayout()
        _char_hrow.setContentsMargins(0, 0, 0, 0)
        _char_hrow.setSpacing(6)
        _char_hrow.addWidget(self._char_toggle)
        _char_hrow.addWidget(self._no_char_ref_cb)
        _char_hrow.addStretch()
        lay.addLayout(_char_hrow)

        self._char_inner = QWidget()
        self._char_inner.setStyleSheet("background:transparent;")
        self._char_hbox = QHBoxLayout(self._char_inner)
        self._char_hbox.setContentsMargins(0, 0, 8, 0)
        self._char_hbox.setSpacing(8)
        self._char_hbox.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        char_scroll = QScrollArea()
        char_scroll.setWidget(self._char_inner)
        char_scroll.setWidgetResizable(True)
        char_scroll.setFixedHeight(116)
        char_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        char_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        char_scroll.setStyleSheet("QScrollArea{background:transparent;border:none;}")
        char_content_lay = QVBoxLayout(char_content)
        char_content_lay.setContentsMargins(0, 0, 0, 0)
        char_content_lay.setSpacing(0)
        char_content_lay.addWidget(char_scroll)
        lay.addWidget(char_content)

        # ── Items section (accessories) ───────────────────────────────────────
        self._items_toggle, items_content = _section_toggle("Accessoires")
        self._no_item_ref_cb = QCheckBox("⊘ Ne pas envoyer")
        self._no_item_ref_cb.setToolTip("Exclure les images d'accessoires des références visuelles")
        self._no_item_ref_cb.setStyleSheet(_cb_ss)
        _items_hrow = QHBoxLayout()
        _items_hrow.setContentsMargins(0, 0, 0, 0)
        _items_hrow.setSpacing(6)
        _items_hrow.addWidget(self._items_toggle)
        _items_hrow.addWidget(self._no_item_ref_cb)
        _items_hrow.addStretch()
        lay.addLayout(_items_hrow)

        self._items_inner = QWidget()
        self._items_inner.setStyleSheet("background:transparent;")
        self._items_hbox = QHBoxLayout(self._items_inner)
        self._items_hbox.setContentsMargins(0, 0, 8, 0)
        self._items_hbox.setSpacing(8)
        self._items_hbox.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        items_scroll = QScrollArea()
        items_scroll.setWidget(self._items_inner)
        items_scroll.setWidgetResizable(True)
        items_scroll.setFixedHeight(116)
        items_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        items_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        items_scroll.setStyleSheet("QScrollArea{background:transparent;border:none;}")
        items_content_lay = QVBoxLayout(items_content)
        items_content_lay.setContentsMargins(0, 0, 0, 0)
        items_content_lay.setSpacing(0)
        items_content_lay.addWidget(items_scroll)
        lay.addWidget(items_content)

        # ── Vehicles section ──────────────────────────────────────────────────
        self._veh_toggle, veh_content = _section_toggle("Véhicules")
        self._no_veh_ref_cb = QCheckBox("⊘ Ne pas envoyer")
        self._no_veh_ref_cb.setToolTip("Exclure les images de véhicules des références visuelles")
        self._no_veh_ref_cb.setStyleSheet(_cb_ss)
        _veh_hrow = QHBoxLayout()
        _veh_hrow.setContentsMargins(0, 0, 0, 0)
        _veh_hrow.setSpacing(6)
        _veh_hrow.addWidget(self._veh_toggle)
        _veh_hrow.addWidget(self._no_veh_ref_cb)
        _veh_hrow.addStretch()
        lay.addLayout(_veh_hrow)

        self._veh_inner = QWidget()
        self._veh_inner.setStyleSheet("background:transparent;")
        self._veh_hbox = QHBoxLayout(self._veh_inner)
        self._veh_hbox.setContentsMargins(0, 0, 8, 0)
        self._veh_hbox.setSpacing(8)
        self._veh_hbox.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        veh_scroll = QScrollArea()
        veh_scroll.setWidget(self._veh_inner)
        veh_scroll.setWidgetResizable(True)
        veh_scroll.setFixedHeight(116)
        veh_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        veh_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        veh_scroll.setStyleSheet("QScrollArea{background:transparent;border:none;}")
        veh_content_lay = QVBoxLayout(veh_content)
        veh_content_lay.setContentsMargins(0, 0, 0, 0)
        veh_content_lay.setSpacing(0)
        veh_content_lay.addWidget(veh_scroll)
        lay.addWidget(veh_content)

        # ── Décors section ────────────────────────────────────────────────────
        self._decor_toggle, decor_content = _section_toggle("Décors")
        self._no_decor_ref_cb = QCheckBox("⊘ Ne pas envoyer")
        self._no_decor_ref_cb.setToolTip("Exclure l'image de décor des références visuelles")
        self._no_decor_ref_cb.setStyleSheet(_cb_ss)

        _decor_hrow = QHBoxLayout()
        _decor_hrow.setContentsMargins(0, 0, 0, 0)
        _decor_hrow.setSpacing(6)
        _decor_hrow.addWidget(self._decor_toggle)
        _decor_hrow.addWidget(self._no_decor_ref_cb)
        _decor_hrow.addStretch()
        lay.addLayout(_decor_hrow)

        self._decor_inner = QWidget()
        self._decor_inner.setStyleSheet("background:transparent;")
        self._decor_hbox = QHBoxLayout(self._decor_inner)
        self._decor_hbox.setContentsMargins(0, 0, 8, 0)
        self._decor_hbox.setSpacing(8)
        self._decor_hbox.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        decor_scroll = QScrollArea()
        decor_scroll.setWidget(self._decor_inner)
        decor_scroll.setWidgetResizable(True)
        decor_scroll.setFixedHeight(116)
        decor_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        decor_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        decor_scroll.setStyleSheet("QScrollArea{background:transparent;border:none;}")
        decor_content_lay = QVBoxLayout(decor_content)
        decor_content_lay.setContentsMargins(0, 0, 0, 0)
        decor_content_lay.setSpacing(4)
        decor_content_lay.addWidget(decor_scroll)

        # Checkbox "Mode ancré" — remplace l'ancien bouton isolé
        self._decor_mode_cb = QCheckBox(
            "🏛  Mode ancré — Seedance traite le décor comme un espace 3D réel "
            "(conserve l'architecture et les angles du lieu)"
        )
        self._decor_mode_cb.setChecked(True)  # ancré par défaut
        self._decor_mode_cb.setStyleSheet(_cb_ss)
        self._decor_mode_cb.toggled.connect(self._on_decor_mode_toggled)
        decor_content_lay.addWidget(self._decor_mode_cb)

        lay.addWidget(decor_content)

        # ── Context summary ───────────────────────────────────────────────────
        self._ctx_lbl = QLabel("")
        self._ctx_lbl.setStyleSheet(
            f"color:{C['accent']};font-size:9px;"
            f"font-family:'Consolas',monospace;background:transparent;"
        )
        self._ctx_lbl.setWordWrap(True)
        lay.addWidget(self._ctx_lbl)

        self._load_chars()
        self._load_vehicles()
        self._load_decors()
        self._update_items_placeholder()

    # ── Load ──────────────────────────────────────────────────────────────────

    def _load_chars(self):
        while self._char_hbox.count():
            it = self._char_hbox.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
        self._char_cards.clear()

        chars = casting_api.list_characters()
        if not chars:
            lbl = QLabel("Aucun personnage — crée-en un dans Castings.")
            lbl.setStyleSheet(f"color:{C['text_dim']};font-size:10px;background:transparent;")
            self._char_hbox.addWidget(lbl)
            self._char_hbox.addStretch()
            return

        for char in chars:
            card = _ThumbCard(
                char["id"],
                char.get("name", "?"),
                char.get("image_path", ""),
                "⊕",
            )
            card.toggled.connect(
                lambda sel, cid=char["id"], cname=char.get("name",""):
                    self._on_char_toggled(cid, cname, sel)
            )
            self._char_cards[char["id"]] = card
            self._char_hbox.addWidget(card)
        self._char_hbox.addStretch()

    def _load_items(self, shot_acc_ids: set | None = None):
        while self._items_hbox.count():
            it = self._items_hbox.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
        self._item_cards.clear()
        self._items_meta.clear()

        items: list[dict] = []
        seen_ids: set[str] = set()

        # Accessories linked to selected characters
        for char_data in self._char_data_map.values():
            acc_ids = char_data.get("accessory_ids", [])
            for acc in acc_api.list_accessories():
                if acc["id"] in acc_ids and acc["id"] not in seen_ids:
                    items.append({**acc, "_kind": "acc"})
                    seen_ids.add(acc["id"])

        # Accessories assigned to the shot (not necessarily linked to a character)
        if shot_acc_ids:
            all_accs = {a["id"]: a for a in acc_api.list_accessories()}
            for aid in shot_acc_ids:
                if aid not in seen_ids and aid in all_accs:
                    items.append({**all_accs[aid], "_kind": "acc"})
                    seen_ids.add(aid)

        if not items:
            if not self._char_data_map and not shot_acc_ids:
                self._update_items_placeholder()
            else:
                lbl = QLabel("Aucun accessoire assigné aux personnages sélectionnés.")
                lbl.setStyleSheet(f"color:{C['text_dim']};font-size:10px;background:transparent;")
                self._items_hbox.addWidget(lbl)
                self._items_hbox.addStretch()
            return

        for item in items:
            kind  = item.get("_kind", "acc")
            badge = "◈" if kind == "acc" else "✂"
            card  = _ThumbCard(
                item["id"],
                item.get("name", "?"),
                item.get("image_path", ""),
                badge,
            )
            iname = item.get("name", "")
            card.toggled.connect(
                lambda sel, iid=item["id"], iname=iname: self._on_item_toggled(iid, iname, sel)
            )
            self._item_cards[item["id"]]  = card
            self._items_meta[item["id"]] = item
            self._items_hbox.addWidget(card)
        self._items_hbox.addStretch()

    def _load_vehicles(self):
        while self._veh_hbox.count():
            it = self._veh_hbox.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
        self._vehicle_cards.clear()
        self._vehicles_meta.clear()

        vehicles = veh_api.list_vehicles()
        if not vehicles:
            lbl = QLabel("Aucun véhicule — crée-en un dans Véhicules.")
            lbl.setStyleSheet(f"color:{C['text_dim']};font-size:10px;background:transparent;")
            self._veh_hbox.addWidget(lbl)
            self._veh_hbox.addStretch()
            return

        for veh in vehicles:
            card = _ThumbCard(
                veh["id"],
                veh.get("name", "?"),
                veh.get("image_path", ""),
                "🚗",
            )
            vname = veh.get("name", "")
            card.toggled.connect(
                lambda sel, vid=veh["id"], vname=vname: self._on_vehicle_toggled(vid, vname, sel)
            )
            self._vehicle_cards[veh["id"]] = card
            self._vehicles_meta[veh["id"]] = veh
            self._veh_hbox.addWidget(card)
        self._veh_hbox.addStretch()

    def _load_decors(self):
        while self._decor_hbox.count():
            it = self._decor_hbox.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
        self._decor_cards.clear()
        self._decors_meta.clear()

        decors = dec_api.list_decors()
        if not decors:
            lbl = QLabel("Aucun décor — crée-en un dans Décors.")
            lbl.setStyleSheet(f"color:{C['text_dim']};font-size:10px;background:transparent;")
            self._decor_hbox.addWidget(lbl)
            self._decor_hbox.addStretch()
            return

        for decor in decors:
            card = _ThumbCard(
                decor["id"],
                decor.get("name", "?"),
                decor.get("image_path", ""),
                "◻",
            )
            dname = decor.get("name", "")
            card.toggled.connect(
                lambda sel, did=decor["id"], dname=dname: self._on_decor_toggled(did, dname, sel)
            )
            self._decor_cards[decor["id"]] = card
            self._decors_meta[decor["id"]] = decor
            self._decor_hbox.addWidget(card)
        self._decor_hbox.addStretch()

    def _on_decor_mode_toggled(self, checked: bool):
        pass  # état lu directement via get_decor_ref_free()

    # NB : le sélecteur « Image du décor » vit dans RENDU & AUDIO, sur l'onglet
    # lui-même (`_decor_ref_mode`), pas sur ce panneau de casting.

    def get_decor_ref_free(self) -> bool:
        return not self._decor_mode_cb.isChecked()

    def _update_items_placeholder(self):
        while self._items_hbox.count():
            it = self._items_hbox.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
        lbl = QLabel("Sélectionne un personnage pour voir ses accessoires.")
        lbl.setStyleSheet(f"color:{C['text_dim']};font-size:10px;background:transparent;")
        self._items_hbox.addWidget(lbl)
        self._items_hbox.addStretch()

    # ── Warning dialog ────────────────────────────────────────────────────────

    def _warn_not_in_shot(self, entity_name: str, entity_type: str) -> bool:
        """Returns True if user confirms adding entity not present in shot."""
        dlg = QDialog(self)
        dlg.setWindowTitle("Entité absente du plan")
        dlg.setFixedSize(380, 180)
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(20, 18, 20, 18)
        lay.setSpacing(10)

        lbl = QLabel(
            f"<b>{entity_name}</b> ({entity_type}) n'est pas présent(e) dans ce plan.<br><br>"
            "Voulez-vous l'ajouter quand même ? Cela modifiera le contenu envoyé à Seedance."
        )
        lbl.setWordWrap(True)
        lbl.setStyleSheet(f"color:{C['text_primary']};font-size:11px;background:transparent;")
        lay.addWidget(lbl)
        lay.addStretch()

        btn_row = QHBoxLayout()
        btn_no = QPushButton("Non, annuler")
        btn_no.setFixedHeight(34)
        btn_no.setStyleSheet(
            f"QPushButton{{background:transparent;color:{C['text_secondary']};"
            f"border:1px solid {C['border']};border-radius:7px;font-size:11px;padding:0 14px;}}"
            f"QPushButton:hover{{background:{C['bg3']};}}"
        )
        btn_no.clicked.connect(dlg.reject)
        btn_yes = QPushButton("Oui, ajouter")
        btn_yes.setFixedHeight(34)
        btn_yes.setStyleSheet(
            f"QPushButton{{background:{C['accent']};color:#07080f;"
            f"border:none;border-radius:7px;font-size:11px;font-weight:700;padding:0 14px;}}"
            f"QPushButton:hover{{background:#6eded6;}}"
        )
        btn_yes.clicked.connect(dlg.accept)
        btn_row.addWidget(btn_no)
        btn_row.addStretch()
        btn_row.addWidget(btn_yes)
        lay.addLayout(btn_row)

        return dlg.exec() == QDialog.DialogCode.Accepted

    # ── Handlers ──────────────────────────────────────────────────────────────

    def _on_char_toggled(self, char_id: str, char_name: str, selected: bool):
        if selected and self._active_shot is not None:
            shot_chars = [n.lower() for n in self._active_shot.get("character_names", [])]
            if shot_chars and char_name.lower() not in shot_chars:
                if not self._warn_not_in_shot(char_name, "personnage"):
                    # Revert selection
                    card = self._char_cards.get(char_id)
                    if card:
                        card.set_selected(False)
                    return

        if selected:
            fresh = casting_api.get_character(char_id)
            self._selected_char_ids.add(char_id)
            self._char_data_map[char_id] = fresh or {}
        else:
            self._selected_char_ids.discard(char_id)
            self._char_data_map.pop(char_id, None)

        self._selected_items.clear()
        self._load_items()
        self._update_context()

    def _on_item_toggled(self, item_id: str, item_name: str, selected: bool):
        if selected and self._active_shot is not None:
            shot_items = [n.lower() for n in self._active_shot.get("accessory_names", [])]
            if shot_items and item_name.lower() not in shot_items:
                if not self._warn_not_in_shot(item_name, "accessoire"):
                    card = self._item_cards.get(item_id)
                    if card:
                        card.set_selected(False)
                    return

        if selected:
            self._selected_items.add(item_id)
        else:
            self._selected_items.discard(item_id)
        self._update_context()

    def _on_vehicle_toggled(self, veh_id: str, veh_name: str, selected: bool):
        if selected and self._active_shot is not None:
            shot_vehs = [n.lower() for n in self._active_shot.get("vehicle_names", [])]
            if shot_vehs and veh_name.lower() not in shot_vehs:
                if not self._warn_not_in_shot(veh_name, "véhicule"):
                    card = self._vehicle_cards.get(veh_id)
                    if card:
                        card.set_selected(False)
                    return

        if selected:
            self._selected_vehicles.add(veh_id)
        else:
            self._selected_vehicles.discard(veh_id)
        self._update_context()

    def _on_decor_toggled(self, decor_id: str, decor_name: str, selected: bool):
        if selected and self._active_shot is not None:
            shot_decor_id = self._active_shot.get("decor_id", "")
            if shot_decor_id and decor_id != shot_decor_id:
                if not self._warn_not_in_shot(decor_name, "décor"):
                    card = self._decor_cards.get(decor_id)
                    if card:
                        card.set_selected(False)
                    return

        # Single-select: deselect all other décors
        for did, card in self._decor_cards.items():
            if did != decor_id:
                card.set_selected(False)

        self._selected_decor_id = decor_id if selected else None
        self._update_context()

    def _update_context(self):
        ctx = self.get_context()
        if ctx:
            skip = {"", "[COHÉRENCE VISUELLE — maintenir l'apparence identique pour TOUS les éléments ci-dessous tout au long de ce plan]"}
            lines = [
                l.split(":")[0].strip()  # show entity names only in the label
                for l in ctx.splitlines()
                if l and l not in skip and not l.startswith("CRITICAL")
            ]
            self._ctx_lbl.setText("  ·  ".join(lines))
        else:
            self._ctx_lbl.setText("")
        self.context_changed.emit(ctx)

    def get_context_parts(self) -> dict:
        """Returns structured data for display in the injection banner."""
        _eff_decor_id = self._selected_decor_id or (self._active_shot or {}).get("decor_id", "")
        _decor_name = (
            self._decors_meta.get(_eff_decor_id, {}).get("name", "")
            if _eff_decor_id else (self._active_shot or {}).get("decor_name", "")
        )
        return {
            "char_names":    [d.get("name", "") for d in self._char_data_map.values()],
            "item_names":    [self._items_meta.get(i, {}).get("name", "") for i in self._selected_items],
            "vehicle_names": [self._vehicles_meta.get(v, {}).get("name", "") for v in self._selected_vehicles],
            "decor_name":    _decor_name,
        }

    # ── Auto-select from shot ─────────────────────────────────────────────────

    def set_active_shot(self, shot: dict):
        """Auto-selects characters and vehicles matching this shot. Clears if shot is {}."""
        self._active_shot = shot if shot else None

        if not shot:
            # Clear all selections
            for card in self._char_cards.values():
                card.set_selected(False)
            self._selected_char_ids.clear()
            self._char_data_map.clear()
            for card in self._vehicle_cards.values():
                card.set_selected(False)
            self._selected_vehicles.clear()
            self._selected_items.clear()
            self._update_items_placeholder()
            for card in self._decor_cards.values():
                card.set_selected(False)
            self._selected_decor_id = None
            self._update_context()
            self._char_toggle.setChecked(False)
            self._items_toggle.setChecked(False)
            self._veh_toggle.setChecked(False)
            self._decor_toggle.setChecked(False)
            return

        shot_char_names = [n.lower() for n in (shot.get("character_names") or [])]
        shot_veh_names  = [n.lower() for n in (shot.get("vehicle_names")  or [])]

        def _name_matches(db_name: str, shot_names: list) -> bool:
            """Correspondance insensible à la casse et aux noms partiels."""
            c = db_name.lower().strip()
            if not c:
                return False
            return any(c == s or c in s or s in c for s in shot_names)

        # Auto-select characters
        self._selected_char_ids.clear()
        self._char_data_map.clear()
        for card in self._char_cards.values():
            card.set_selected(False)

        chars = casting_api.list_characters()
        for char in chars:
            if _name_matches(char.get("name", ""), shot_char_names):
                cid = char["id"]
                card = self._char_cards.get(cid)
                if card:
                    card.set_selected(True)
                self._selected_char_ids.add(cid)
                self._char_data_map[cid] = char

        if self._selected_char_ids:
            self._char_toggle.setChecked(True)

        # Reload items based on selected characters + shot accessories
        self._selected_items.clear()
        shot_acc_ids = set(shot.get("accessory_ids") or [])
        self._load_items(shot_acc_ids=shot_acc_ids)
        # Auto-select accessories assigned to the shot
        for aid in shot_acc_ids:
            if aid in self._item_cards:
                self._item_cards[aid].set_selected(True)
                self._selected_items.add(aid)

        if self._item_cards:
            self._items_toggle.setChecked(True)

        # Auto-select vehicles
        for card in self._vehicle_cards.values():
            card.set_selected(False)
        self._selected_vehicles.clear()

        for vid, meta in self._vehicles_meta.items():
            if _name_matches(meta.get("name", ""), shot_veh_names):
                card = self._vehicle_cards.get(vid)
                if card:
                    card.set_selected(True)
                self._selected_vehicles.add(vid)

        if self._selected_vehicles:
            self._veh_toggle.setChecked(True)

        # Auto-select décor
        for card in self._decor_cards.values():
            card.set_selected(False)
        self._selected_decor_id = None
        decor_id = shot.get("decor_id", "")
        if decor_id and decor_id in self._decor_cards:
            self._decor_cards[decor_id].set_selected(True)
            self._selected_decor_id = decor_id
            self._decor_toggle.setChecked(True)
        elif not decor_id:
            self._decor_toggle.setChecked(False)

        self._update_context()

    # ── Public ────────────────────────────────────────────────────────────────

    @staticmethod
    def _short(text: str, max_len: int = 180) -> str:
        """Truncate a description to keep prompt length manageable."""
        text = text.strip()
        return text[:max_len] + "…" if len(text) > max_len else text

    def get_context(self) -> str:
        has_chars    = bool(self._char_data_map)
        has_items    = bool(self._selected_items)
        has_vehicles = bool(self._selected_vehicles)
        has_decor    = bool(
            self._active_shot and (
                self._active_shot.get("decor_name") or self._active_shot.get("decor_id")
            )
        )
        if not has_chars and not has_items and not has_vehicles and not has_decor:
            return ""

        lines = [
            "[COHÉRENCE VISUELLE — maintenir l'apparence identique pour TOUS les éléments ci-dessous tout au long de ce plan]"
        ]

        # ── Characters ────────────────────────────────────────────────────────
        for char_data in self._char_data_map.values():
            name  = char_data.get("name", "")
            role  = char_data.get("role", "")
            line  = f'Personnage "{name}"'
            if role:
                line += f" ({role})"
            # N'inclure la description texte que si aucune image de référence n'existe.
            # Quand une image est présente, Seedance voit déjà le personnage visuellement —
            # la description texte est redondante et peut déclencher les filtres de contenu.
            has_image = bool(
                (char_data.get("image_path") and os.path.isfile(char_data.get("image_path", "")))
                or
                (char_data.get("sheet_path") and os.path.isfile(char_data.get("sheet_path", "")))
            )
            if not has_image:
                prompt = char_data.get("prompt", "").strip()
                if prompt:
                    line += f": {self._short(prompt)}"
            lines.append(line)

        # ── Accessories & HMC ────────────────────────────────────────────────
        for iid in self._selected_items:
            meta  = self._items_meta.get(iid, {})
            kind  = meta.get("_kind", "acc")
            iname = meta.get("name", "")
            if kind == "hmc":
                htype = meta.get("hmc_type", "Costume/HMC")
                line  = f'{htype} "{iname}"'
            else:
                cat  = meta.get("category", "")
                line = f'Accessoire "{iname}"' + (f" ({cat})" if cat else "")
            has_image = bool(
                meta.get("image_path") and os.path.isfile(meta.get("image_path", ""))
            )
            if not has_image:
                desc = self._short(meta.get("prompt") or meta.get("description") or "")
                if desc:
                    line += f": {desc}"
            lines.append(line)

        # ── Vehicles ─────────────────────────────────────────────────────────
        for vid in self._selected_vehicles:
            meta  = self._vehicles_meta.get(vid, {})
            vname = meta.get("name", "")
            cat   = meta.get("category", "")
            line  = f'Véhicule "{vname}"' + (f" ({cat})" if cat else "")
            has_image = bool(
                meta.get("image_path") and os.path.isfile(meta.get("image_path", ""))
            )
            if not has_image:
                desc = self._short(meta.get("prompt") or meta.get("description") or "")
                if desc:
                    line += f": {desc}"
            lines.append(line)

        # ── Décor sélectionné (manuel ou depuis le plan) ──────────────────────
        _eff_decor_id = self._selected_decor_id or (
            (self._active_shot or {}).get("decor_id", "") if not self._selected_decor_id else ""
        )
        if not _eff_decor_id and self._active_shot:
            _eff_decor_id = self._active_shot.get("decor_id", "")
        if _eff_decor_id:
            meta = self._decors_meta.get(_eff_decor_id)
            if not meta and self._active_shot:
                try:
                    import core.decors as _dec
                    meta = _dec.get_decor(_eff_decor_id)
                except Exception:
                    meta = None
            if meta:
                decor_name = meta.get("name", "")
                has_decor_image = bool(
                    meta.get("image_path") and os.path.isfile(meta.get("image_path", ""))
                )
                line = f'Décor "{decor_name}"'
                if not has_decor_image:
                    desc = self._short(meta.get("prompt") or meta.get("description") or "")
                    if desc:
                        line += f": {desc}"
                lines.append(line)
        elif self._active_shot and self._active_shot.get("decor_name") and not _eff_decor_id:
            lines.append(f'Décor "{self._active_shot["decor_name"]}"')

        lines.append(
            "CRITIQUE : Chaque personnage doit correspondre EXACTEMENT à la description ci-dessus "
            "— visage, coiffure, costume et traits physiques identiques. "
            "Le lieu doit correspondre exactement. Aucune dérive visuelle autorisée."
        )

        return "\n".join(lines) + "\n\n"

    def get_selected_images(self) -> list[str]:
        """Returns image paths of all selected entities (for thumbnail strip)."""
        paths = []
        for cid in self._selected_char_ids:
            char = self._char_data_map.get(cid, {})
            p = char.get("image_path", "")
            if p and os.path.isfile(p):
                paths.append(p)
        for iid in self._selected_items:
            meta = self._items_meta.get(iid, {})
            p = meta.get("image_path", "")
            if p and os.path.isfile(p):
                paths.append(p)
        for vid in self._selected_vehicles:
            meta = self._vehicles_meta.get(vid, {})
            p = meta.get("image_path", "")
            if p and os.path.isfile(p):
                paths.append(p)
        return paths

    def get_ref_images(self) -> list[str]:
        """Returns reference image paths for Seedance (priority: chars → decor → vehicles → accessories)."""
        paths = []
        # 1. Characters — face/appearance is most critical for consistency
        for cid in self._selected_char_ids:
            char = self._char_data_map.get(cid, {})
            p = char.get("sheet_path", "") or char.get("image_path", "")
            if p and os.path.isfile(p):
                paths.append(p)
        # 2. Decor — visual location reference (prefer manually selected, fallback to shot)
        _ref_decor_id = self._selected_decor_id or (self._active_shot or {}).get("decor_id", "")
        if _ref_decor_id:
            meta = self._decors_meta.get(_ref_decor_id)
            if not meta:
                try:
                    import core.decors as _dec
                    meta = _dec.get_decor(_ref_decor_id)
                except Exception:
                    meta = None
            if meta:
                p = meta.get("image_path", "")
                if p and os.path.isfile(p):
                    paths.append(p)
        # 3. Vehicles
        for vid in self._selected_vehicles:
            meta = self._vehicles_meta.get(vid, {})
            p = meta.get("image_path", "")
            if p and os.path.isfile(p):
                paths.append(p)
        # 4. Accessories & HMC
        for iid in self._selected_items:
            meta = self._items_meta.get(iid, {})
            p = meta.get("image_path", "")
            if p and os.path.isfile(p):
                paths.append(p)
        return paths

    def get_chars_without_images(self) -> list[str]:
        """Returns names of selected characters that have no usable portrait image."""
        missing = []
        for cid in self._selected_char_ids:
            char = self._char_data_map.get(cid, {})
            p = char.get("sheet_path", "") or char.get("image_path", "")
            if not p or not os.path.isfile(p):
                missing.append(char.get("name", f"#{cid[:6]}"))
        return missing

    def has_char_with_image(self) -> bool:
        """Returns True if at least one selected character has a usable portrait."""
        for cid in self._selected_char_ids:
            char = self._char_data_map.get(cid, {})
            p = char.get("sheet_path", "") or char.get("image_path", "")
            if p and os.path.isfile(p):
                return True
        return False

    def get_ref_mosaics(self, output_dir: str = "") -> tuple[list[str], list[str]]:
        """Returns (paths, roles) — parallel lists for Seedance reference images.
        Respects per-section 'Ne pas envoyer' checkboxes."""
        from core.mosaic import build_ref_mosaics

        # Respect per-section exclusion checkboxes
        no_char  = getattr(self, "_no_char_ref_cb",  None) and self._no_char_ref_cb.isChecked()
        no_item  = getattr(self, "_no_item_ref_cb",  None) and self._no_item_ref_cb.isChecked()
        no_veh   = getattr(self, "_no_veh_ref_cb",   None) and self._no_veh_ref_cb.isChecked()
        no_decor = getattr(self, "_no_decor_ref_cb", None) and self._no_decor_ref_cb.isChecked()

        decor_image_path = ""
        if not no_decor:
            _mosaic_decor_id = self._selected_decor_id or (self._active_shot or {}).get("decor_id", "")
            if _mosaic_decor_id:
                meta = self._decors_meta.get(_mosaic_decor_id)
                if not meta:
                    try:
                        import core.decors as _dec
                        meta = _dec.get_decor(_mosaic_decor_id)
                    except Exception:
                        meta = None
                if meta:
                    decor_image_path = meta.get("image_path", "")

            # Synchro décor (même axe) : si un fond a été figé pour ce (décor, axe),
            # il REMPLACE l'image du décor → continuité d'un champ/contrechamp à l'autre.
            if (getattr(self, "_decor_sync_cb", None) and self._decor_sync_cb.isChecked()
                    and self._active_shot):
                try:
                    import core.decor_sync as _ds
                    _dec_key = _mosaic_decor_id or self._active_shot.get("decor_name")
                    _synced = _ds.get_synced_bg(_dec_key, self._active_shot.get("camera_axis"))
                    if _synced:
                        decor_image_path = _synced
                except Exception:
                    pass

        # HMC items are NOT sent to Seedance — they feed character generation only
        acc_only = set() if no_item else {
            iid for iid in self._selected_items
            if self._items_meta.get(iid, {}).get("_kind") != "hmc"
        }
        selected_vehicles = set() if no_veh else self._selected_vehicles
        char_data_map = {} if no_char else self._char_data_map

        return build_ref_mosaics(
            char_data_map=char_data_map,
            decor_image_path=decor_image_path,
            items_meta=self._items_meta,
            selected_items=acc_only,
            vehicles_meta=self._vehicles_meta,
            selected_vehicles=selected_vehicles,
            output_dir=output_dir,
        )

    def refresh(self):
        prev_chars  = set(self._selected_char_ids)
        prev_vehs   = set(self._selected_vehicles)
        prev_decor  = self._selected_decor_id
        self._load_chars()
        self._load_vehicles()
        self._load_decors()
        self._selected_char_ids.clear()
        self._char_data_map.clear()
        for cid in prev_chars:
            if cid in self._char_cards:
                self._char_cards[cid].set_selected(True)
                fresh = casting_api.get_character(cid)
                self._selected_char_ids.add(cid)
                self._char_data_map[cid] = fresh or {}
        if self._char_data_map:
            self._load_items()
        else:
            self._selected_items.clear()
            self._update_items_placeholder()
        self._selected_vehicles.clear()
        for vid in prev_vehs:
            if vid in self._vehicle_cards:
                self._vehicle_cards[vid].set_selected(True)
                self._selected_vehicles.add(vid)
        self._selected_decor_id = None
        if prev_decor and prev_decor in self._decor_cards:
            self._decor_cards[prev_decor].set_selected(True)
            self._selected_decor_id = prev_decor
        self._update_context()


# ── Storyboard selector ───────────────────────────────────────────────────────

class StoryboardSelector(QWidget):
    shot_selected  = pyqtSignal(dict)
    shots_selected = pyqtSignal(list)

    def __init__(self):
        super().__init__()
        self._selected_shot_id:  str | None    = None
        self._selected_shot_ids: set[str]      = set()
        self._shot_cards:        dict[str, _ThumbCard] = {}
        self._shots_meta:        dict[str, dict]       = {}

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        lay.addWidget(section_label("Storyboard"))

        # Pastilles de GROUPES (plans récurrents / libellés couleur) : un clic
        # sélectionne d'un bloc tous les plans d'une même couleur → Rendu / Audio.
        self._chips_row = QHBoxLayout()
        self._chips_row.setContentsMargins(4, 0, 4, 0)
        self._chips_row.setSpacing(6)
        self._chips_row.setAlignment(Qt.AlignmentFlag.AlignLeft)
        _chips_wrap = QWidget()
        _chips_wrap.setStyleSheet("background:transparent;")
        _chips_wrap.setLayout(self._chips_row)
        lay.addWidget(_chips_wrap)

        self._inner = QWidget()
        self._inner.setStyleSheet("background:transparent;")
        self._hbox = QHBoxLayout(self._inner)
        self._hbox.setContentsMargins(4, 4, 12, 4)
        self._hbox.setSpacing(10)
        self._hbox.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )

        scroll = QScrollArea()
        scroll.setWidget(self._inner)
        scroll.setWidgetResizable(True)
        scroll.setFixedHeight(120)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setStyleSheet(
            f"QScrollArea{{background:rgba(124,107,255,0.04);"
            f"border:1px solid rgba(124,107,255,0.18);border-radius:10px;}}"
            f"QScrollBar:horizontal{{height:4px;background:{C['bg2']};"
            f"border-radius:2px;margin:0;}}"
            f"QScrollBar::handle:horizontal{{background:rgba(124,107,255,0.40);"
            f"border-radius:2px;min-width:30px;}}"
            f"QScrollBar::add-line:horizontal,QScrollBar::sub-line:horizontal{{width:0;}}"
        )
        lay.addWidget(scroll)

        # Lasso : cliquer-glisser sur le fond de la bande = sélection rectangle
        from PyQt6.QtWidgets import QRubberBand
        self._rubber = QRubberBand(QRubberBand.Shape.Rectangle, self._inner)
        self._rubber_origin = None
        self._last_clicked_id: str | None = None   # ancre du Maj+clic (plage)
        self._inner.installEventFilter(self)

        self._load_shots()

    def eventFilter(self, obj, ev):
        from PyQt6.QtCore import QEvent, QRect
        if obj is self._inner:
            t = ev.type()
            if (t == QEvent.Type.MouseButtonPress
                    and ev.button() == Qt.MouseButton.LeftButton
                    and self._inner.childAt(ev.position().toPoint()) is None):
                self._rubber_origin = ev.position().toPoint()
                self._rubber.setGeometry(QRect(self._rubber_origin, self._rubber_origin))
                self._rubber.show()
                return True
            if t == QEvent.Type.MouseMove and self._rubber_origin is not None:
                self._rubber.setGeometry(
                    QRect(self._rubber_origin, ev.position().toPoint()).normalized())
                return True
            if t == QEvent.Type.MouseButtonRelease and self._rubber_origin is not None:
                rect = self._rubber.geometry()
                self._rubber.hide()
                self._rubber_origin = None
                self._apply_lasso(rect)
                return True
        return super().eventFilter(obj, ev)

    def _apply_lasso(self, rect):
        """Sélectionne tous les plans dont la vignette croise le rectangle."""
        hits = [sid for sid, card in self._shot_cards.items()
                if rect.intersects(card.geometry())]
        if not hits:
            return
        self._selected_shot_ids = set(hits)
        for sid, card in self._shot_cards.items():
            card.set_selected(sid in self._selected_shot_ids)
        self._emit_selection()

    def _shot_order(self) -> list:
        def _num(s):
            try:
                return int(s.get("number") or 0)
            except (TypeError, ValueError):
                return 0
        return [s["id"] for s in sorted(self._shots_meta.values(), key=_num)]

    def _emit_selection(self):
        count = len(self._selected_shot_ids)
        if count == 1:
            self._selected_shot_id = next(iter(self._selected_shot_ids))
            fresh = sb_api.get_shot(self._selected_shot_id)
            if fresh:
                self._shots_meta[self._selected_shot_id] = fresh
            self.shot_selected.emit(self._shots_meta.get(self._selected_shot_id, {}))
        elif count == 0:
            self._selected_shot_id = None
            self.shot_selected.emit({})
        else:
            self._selected_shot_id = None
            shots_list = sorted(
                [self._shots_meta.get(sid, {}) for sid in self._selected_shot_ids],
                key=lambda s: int(s.get("number") or 0) if s.get("number") is not None else 0,
            )
            self.shot_selected.emit({})
            self.shots_selected.emit(shots_list)

    def _load_shots(self):
        while self._hbox.count():
            it = self._hbox.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
        self._shot_cards.clear()
        self._shots_meta.clear()

        shots = sb_api.list_shots()
        if not shots:
            lbl = QLabel("Aucun plan — crée-en un dans le Storyboard.")
            lbl.setStyleSheet(f"color:{C['text_dim']};font-size:10px;background:transparent;")
            self._hbox.addWidget(lbl)
            self._hbox.addStretch()
            return

        # Build décor image cache for thumbnail fallback
        decor_imgs: dict[str, str] = {}
        try:
            for d in dec_api.list_decors():
                if d.get("id"):
                    decor_imgs[d["id"]] = d.get("image_path", "")
        except Exception:
            pass

        total = len(shots)
        for i, shot in enumerate(shots):
            num   = shot.get("number", "?")
            title = shot.get("scene_title", "") or shot.get("decor_name", "")
            badge = f"#{num}"

            # Shot image: own first, then décor fallback
            img_path = shot.get("image_path", "")
            if not img_path:
                img_path = decor_imgs.get(shot.get("decor_id", ""), "")

            overlay = f"Plan {num}\n{i + 1} sur {total}"

            card = _ThumbCard(shot["id"], title or badge, img_path, badge,
                              overlay_text=overlay)
            card.toggled.connect(
                lambda sel, sid=shot["id"]: self._on_shot_toggled(sid, sel)
            )
            self._shot_cards[shot["id"]] = card
            self._shots_meta[shot["id"]] = shot
            self._hbox.addWidget(card)
        self._hbox.addStretch()
        self._rebuild_group_chips()

    def _rebuild_group_chips(self):
        """Une pastille par GROUPE de plans RÉCURRENTS présent (flag récurrent).
        Clic = sélectionner tous les plans de ce groupe (Rendu / Audio)."""
        if not hasattr(self, "_chips_row"):
            return
        while self._chips_row.count():
            it = self._chips_row.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
        seen, names = [], {}
        for sid in self._shot_order():
            s = self._shots_meta.get(sid, {})
            c = (s.get("recurrent_color") or "").strip()
            if c and c not in seen:
                seen.append(c)
                names[c] = s.get("recurrent_text") or ""
        if not seen:
            return
        _hdr = QLabel(translate("Groupes :"))
        _hdr.setStyleSheet(f"color:{C['text_dim']};font-size:10px;background:transparent;")
        self._chips_row.addWidget(_hdr)
        for c in seen:
            chip = QPushButton(names.get(c) or "●")
            chip.setCursor(Qt.CursorShape.PointingHandCursor)
            chip.setFixedHeight(22)
            chip.setToolTip(translate("Sélectionner tous les plans de ce groupe"))
            chip.setStyleSheet(
                f"QPushButton{{background:{c};color:#07080f;border:none;"
                f"border-radius:11px;font-size:9px;font-weight:800;padding:0 11px;}}"
                f"QPushButton:hover{{border:1px solid #ffffff;}}")
            chip.clicked.connect(lambda _=False, col=c: self._select_color_group(col))
            self._chips_row.addWidget(chip)
        self._chips_row.addStretch()

    def _select_color_group(self, color: str):
        ids = {sid for sid, s in self._shots_meta.items()
               if (s.get("recurrent_color") or "").strip() == color}
        if not ids:
            return
        self._selected_shot_ids = ids
        for sid, card in self._shot_cards.items():
            card.set_selected(sid in ids)
        self._emit_selection()

    def _on_shot_toggled(self, shot_id: str, selected: bool):
        from PyQt6.QtWidgets import QApplication
        mods  = QApplication.keyboardModifiers()
        shift = bool(mods & Qt.KeyboardModifier.ShiftModifier)
        ctrl  = bool(mods & Qt.KeyboardModifier.ControlModifier)

        if shift and self._last_clicked_id in self._shots_meta:
            # Maj+clic : sélectionne TOUTE LA PLAGE entre le dernier clic et ici
            order = self._shot_order()
            try:
                i1, i2 = order.index(self._last_clicked_id), order.index(shot_id)
            except ValueError:
                i1 = i2 = order.index(shot_id) if shot_id in order else 0
            self._selected_shot_ids |= set(order[min(i1, i2):max(i1, i2) + 1])
        elif ctrl:
            if selected:
                self._selected_shot_ids.add(shot_id)
            else:
                self._selected_shot_ids.discard(shot_id)
            self._last_clicked_id = shot_id
        else:
            self._selected_shot_ids = {shot_id} if selected else set()
            self._last_clicked_id = shot_id

        for sid, card in self._shot_cards.items():
            card.set_selected(sid in self._selected_shot_ids)
        self._emit_selection()

    def get_selected_shot(self) -> dict | None:
        if self._selected_shot_id:
            return self._shots_meta.get(self._selected_shot_id)
        return None

    def get_selected_shots(self) -> list[dict]:
        return sorted(
            [self._shots_meta.get(sid, {}) for sid in self._selected_shot_ids],
            key=lambda s: s.get("number", 0),
        )

    def refresh(self):
        prev_ids = set(self._selected_shot_ids)
        self._load_shots()
        self._selected_shot_ids.clear()
        self._selected_shot_id = None
        for sid in prev_ids:
            if sid in self._shot_cards:
                self._shot_cards[sid].set_selected(True)
                self._selected_shot_ids.add(sid)
        if len(self._selected_shot_ids) == 1:
            self._selected_shot_id = next(iter(self._selected_shot_ids))


# ── DaVinci status bar ────────────────────────────────────────────────────────

class _DaVinciBar(QWidget):
    connection_changed = pyqtSignal(bool)

    def __init__(self):
        super().__init__()
        self._prev_connected: bool | None = None
        self.setFixedHeight(36)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        logo = QLabel("DaVinci Resolve")
        logo.setStyleSheet(
            f"color:{C['text_secondary']};font-size:11px;font-weight:700;background:transparent;"
        )
        lay.addWidget(logo)

        self._btn_connect = QPushButton("Connecter")
        self._btn_connect.setFixedHeight(28)
        self._btn_connect.setStyleSheet(
            f"QPushButton{{background:transparent;color:{C['accent']};"
            f"border:1px solid {C['accent_dim']};border-radius:6px;"
            f"font-size:10px;font-weight:700;padding:0 10px;}}"
            f"QPushButton:hover{{background:rgba(78,205,196,0.12);}}"
        )
        self._btn_connect.clicked.connect(self._on_connect)
        lay.addWidget(self._btn_connect)

        self._dot = QLabel("●")
        self._dot.setStyleSheet(f"color:{C['red']};font-size:10px;background:transparent;")
        lay.addWidget(self._dot)

        self._status_lbl = QLabel("Non connecté")
        self._status_lbl.setStyleSheet(
            f"color:{C['text_dim']};font-size:10px;background:transparent;"
        )
        lay.addWidget(self._status_lbl)
        lay.addStretch()

        self._refresh()
        # Une connexion faite ailleurs (Paramètres, autre onglet) met la barre à
        # jour : avant le 04/10/2026, personne n'écoutait ce changement.
        try:
            from davinci.jobs import hub
            hub().changed.connect(self._refresh_cached)
        except Exception:
            pass

    def _refresh(self):
        self._apply(resolve.is_connected())

    def _refresh_cached(self):
        """État EN CACHE, sans appel réseau (après un changement signalé)."""
        self._apply(resolve._connected)

    def _apply(self, connected: bool):
        if connected:
            stale = resolve.outdated or not resolve.api_ok
            color = C['orange'] if stale else C['green']
            self._dot.setStyleSheet(f"color:{color};font-size:10px;background:transparent;")
            self._status_lbl.setText(translate(
                "Pont à mettre à jour" if resolve.outdated
                else ("API DaVinci indisponible" if not resolve.api_ok else "Connecté")))
            self._status_lbl.setStyleSheet(
                f"color:{color};font-size:10px;background:transparent;"
            )
            self._btn_connect.setText("✓ " + translate("Connecté"))
            self._btn_connect.setEnabled(False)
        else:
            self._dot.setStyleSheet(f"color:{C['red']};font-size:10px;background:transparent;")
            self._status_lbl.setText(translate("Non connecté"))
            self._status_lbl.setStyleSheet(
                f"color:{C['text_dim']};font-size:10px;background:transparent;"
            )
            self._btn_connect.setText(translate("Connecter"))
            self._btn_connect.setEnabled(True)
        self._status_lbl.setToolTip("")
        if connected != self._prev_connected:
            self._prev_connected = connected
            self.connection_changed.emit(connected)

    def show_import_result(self, ok: bool, text: str):
        """Résultat d'un import DaVinci fait en arrière-plan (ne touche pas à la
        progression : la génération suivante d'une file l'utilise déjà)."""
        color = C['green'] if ok else C['red']
        self._status_lbl.setText(text if len(text) <= 70 else text[:67] + "…")
        self._status_lbl.setToolTip(text)
        self._status_lbl.setStyleSheet(f"color:{color};font-size:10px;background:transparent;")

    def _on_connect(self):
        from davinci.jobs import run_job, notify
        from davinci.bridge import translated
        self._btn_connect.setEnabled(False)
        self._btn_connect.setText("…")

        def _done(res):
            ok, msg = res if isinstance(res, tuple) else (False, str((res or {}).get("error", "")))
            notify()
            self._apply(resolve._connected)
            if not ok:
                QMessageBox.warning(self, translate("Connexion impossible"), translated(msg))
            elif msg:
                QMessageBox.information(self, "DaVinci Resolve", translated(msg))
        run_job(resolve.connect, _done)


# ── Thumbnail strip ───────────────────────────────────────────────────────────

class _ThumbnailStrip(QWidget):
    _SZ = 32

    def __init__(self):
        super().__init__()
        self.setFixedHeight(self._SZ + 4)
        self._lay = QHBoxLayout(self)
        self._lay.setContentsMargins(0, 2, 0, 2)
        self._lay.setSpacing(4)
        self._lay.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

    def update_images(self, paths: list[str], count_label: QLabel | None = None):
        while self._lay.count():
            it = self._lay.takeAt(0)
            if it.widget():
                it.widget().deleteLater()

        shown = 0
        for path in paths[:8]:
            if not os.path.isfile(path):
                continue
            lbl = QLabel()
            lbl.setFixedSize(self._SZ, self._SZ)
            pix = QPixmap(path).scaled(
                self._SZ, self._SZ,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            pix = pix.copy(
                (pix.width()  - self._SZ) // 2,
                (pix.height() - self._SZ) // 2,
                self._SZ, self._SZ,
            )
            lbl.setPixmap(pix)
            lbl.setStyleSheet("border-radius:4px;border:1px solid rgba(78,205,196,0.3);")
            self._lay.addWidget(lbl)
            shown += 1

        if shown == 0:
            self.setVisible(False)
        else:
            self.setVisible(True)
            self._lay.addStretch()


# ── Continuity / Raccord bar ──────────────────────────────────────────────────

class _ContinuityBar(QFrame):
    """Shows previous-shot context and optionally injects a raccord prefix into the prompt."""

    def __init__(self):
        super().__init__()
        self._prev_shot: dict | None = None
        self.setVisible(False)
        self.setStyleSheet(
            f"QFrame{{background:rgba(124,107,255,0.08);"
            f"border:1px solid rgba(124,107,255,0.28);border-radius:8px;}}"
        )
        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 8, 12, 8)
        outer.setSpacing(6)

        # ── Rangée 1 : info raccord + checkbox prompt ─────────────────────────
        row1 = QHBoxLayout()
        row1.setContentsMargins(0, 0, 0, 0)
        row1.setSpacing(10)

        icon = QLabel("⟳")
        icon.setFixedWidth(18)
        icon.setStyleSheet(
            f"color:{C['accent']};font-size:15px;font-weight:700;"
            f"background:transparent;border:none;"
        )
        row1.addWidget(icon)

        col = QVBoxLayout()
        col.setSpacing(2)
        self._title_lbl = QLabel("Raccord automatique")
        self._title_lbl.setStyleSheet(
            f"color:{C['accent']};font-size:9px;font-weight:800;"
            f"letter-spacing:0.5px;background:transparent;border:none;"
        )
        self._info_lbl = QLabel("")
        self._info_lbl.setStyleSheet(
            f"color:{C['text_secondary']};font-size:10px;background:transparent;border:none;"
        )
        col.addWidget(self._title_lbl)
        col.addWidget(self._info_lbl)
        row1.addLayout(col, 1)

        self._cb = QCheckBox("Inclure dans le prompt")
        self._cb.setChecked(True)
        self._cb.setStyleSheet(
            f"QCheckBox{{color:{C['text_dim']};font-size:10px;background:transparent;border:none;}}"
            f"QCheckBox::indicator{{width:14px;height:14px;border-radius:3px;"
            f"border:1px solid {C['border_bright']};}}"
            f"QCheckBox::indicator:checked{{background:{C['accent']};border-color:{C['accent']};}}"
        )
        row1.addWidget(self._cb)
        outer.addLayout(row1)

        # ── Rangée 2 : continuer depuis la dernière frame (I2V) ───────────────
        self._i2v_row = QHBoxLayout()
        self._i2v_row_widget = QWidget()
        self._i2v_row_widget.setStyleSheet("background:transparent;")
        self._i2v_row_widget.setVisible(False)
        i2v_inner = QHBoxLayout(self._i2v_row_widget)
        i2v_inner.setContentsMargins(28, 0, 0, 0)
        i2v_inner.setSpacing(8)

        frame_icon = QLabel("🎬")
        frame_icon.setFixedWidth(18)
        frame_icon.setStyleSheet(
            "background:transparent;border:none;font-size:11px;"
        )
        i2v_inner.addWidget(frame_icon)

        self._i2v_cb = QCheckBox("Continuer depuis la dernière frame du plan précédent (I2V)")
        self._i2v_cb.setChecked(False)
        self._i2v_cb.setStyleSheet(
            f"QCheckBox{{color:{C['accent']};font-size:10px;font-weight:600;"
            f"background:transparent;border:none;}}"
            f"QCheckBox::indicator{{width:14px;height:14px;border-radius:3px;"
            f"border:1px solid {C['border_bright']};}}"
            f"QCheckBox::indicator:checked{{background:{C['accent']};border-color:{C['accent']};}}"
        )
        i2v_inner.addWidget(self._i2v_cb, 1)

        self._i2v_thumb = QLabel()
        self._i2v_thumb.setFixedSize(36, 20)
        self._i2v_thumb.setScaledContents(True)
        self._i2v_thumb.setStyleSheet(
            f"border:1px solid rgba(124,107,255,0.4);border-radius:3px;background:transparent;"
        )
        self._i2v_thumb.setVisible(False)
        i2v_inner.addWidget(self._i2v_thumb)

        outer.addWidget(self._i2v_row_widget)

    def update_shot(self, current_shot: dict, all_shots: list):
        """Finds the shot just before current_shot and updates display."""
        if not current_shot or not all_shots:
            self.setVisible(False)
            self._i2v_row_widget.setVisible(False)
            self._prev_shot = None
            return

        def _num(s):
            try: return int(s.get("number") or 0)
            except (TypeError, ValueError): return 0
        curr_num = _num(current_shot)
        prev: dict | None = None
        for s in sorted(all_shots, key=_num):
            if _num(s) < curr_num:
                prev = s

        if prev is None:
            self.setVisible(False)
            self._i2v_row_widget.setVisible(False)
            self._prev_shot = None
            return

        self._prev_shot = prev
        parts = [f"Plan {prev.get('number', '?')}"]
        if prev.get("decor_name"):
            parts.append(f"◻ {prev['decor_name']}")
        if prev.get("shot_time"):
            parts.append(prev["shot_time"])
        chars = prev.get("character_names", [])
        if chars:
            parts.append("👤 " + ", ".join(chars))

        self._info_lbl.setText("Raccord depuis : " + "  ·  ".join(parts))

        # Rangée I2V : visible seulement si le plan précédent a une dernière frame
        frame_path = prev.get("last_frame_path", "")
        if frame_path and os.path.isfile(frame_path):
            pix = QPixmap(frame_path)
            if not pix.isNull():
                self._i2v_thumb.setPixmap(pix)
                self._i2v_thumb.setVisible(True)
            self._i2v_row_widget.setVisible(True)
        else:
            self._i2v_thumb.setVisible(False)
            self._i2v_row_widget.setVisible(False)

        # Cinéma : la barre « Raccord automatique » a été RETIRÉE de l'UI — l'objet
        # est gardé sans parent ni layout, uniquement pour _prev_shot (toggle I2V
        # « Raccord automatique » de RENDU & AUDIO + get_i2v_frame). On ne l'affiche
        # JAMAIS : self.setVisible(True) sur un widget sans parent ouvrirait une
        # fenêtre flottante parasite (bug observé pendant la génération en série).
        self.setVisible(False)

    def build_continuity_prefix(self) -> str:
        """Returns an English raccord context prefix for the Seedance prompt, or ''."""
        # Cinéma : le raccord N'EST PLUS injecté automatiquement dans le prompt (il
        # dégradait le découpage du storyboard). Le raccord reste disponible via la
        # section RENDU & AUDIO (« Raccord automatique » → I2V depuis la dernière
        # frame du plan précédent), pas dans le texte du prompt.
        return ""
        if not self._cb.isChecked() or not self._prev_shot:   # noqa: code conservé
            return ""
        s = self._prev_shot
        lines = []

        # ── Location ──────────────────────────────────────────────────────────
        decor_name = s.get("decor_name", "")
        decor_id   = s.get("decor_id", "")
        if decor_name or decor_id:
            desc = ""
            if decor_id:
                try:
                    import core.decors as _dec
                    d = _dec.get_decor(decor_id)
                    if d:
                        decor_name = decor_name or d.get("name", "")
                        raw = (d.get("prompt") or d.get("description") or "").strip()
                        desc = raw[:160] + "…" if len(raw) > 160 else raw
                except Exception:
                    pass
            loc = f'Location "{decor_name}"'
            if desc:
                loc += f": {desc}"
            lines.append(loc)

        if s.get("shot_time"):
            lines.append(f"Time of day: {s['shot_time'].lower()}")

        # ── Characters with visual descriptions ───────────────────────────────
        char_ids = s.get("character_ids", [])
        if char_ids:
            try:
                import core.casting as _cast
                for cid in char_ids:
                    char = _cast.get_character(cid)
                    if not char:
                        continue
                    cname  = char.get("name", "")
                    cprompt = (char.get("prompt") or "").strip()
                    desc = cprompt[:160] + "…" if len(cprompt) > 160 else cprompt
                    line = f'Character "{cname}"'
                    if desc:
                        line += f": {desc} — identical costume and appearance"
                    else:
                        line += " — identical costume and appearance"
                    lines.append(line)
            except Exception:
                char_names = s.get("character_names", [])
                if char_names:
                    lines.append(
                        f"Characters: {', '.join(char_names)} — identical costumes, hairstyle, and appearance"
                    )

        # ── Vehicles ──────────────────────────────────────────────────────────
        veh_names = s.get("vehicle_names", [])
        if veh_names:
            lines.append(f"Vehicles: {', '.join(veh_names)} — same vehicle(s) as previous shot")

        prev_num = s.get("number", "?")
        body = "\n".join(f"  • {l}" for l in lines)
        prefix = (
            f"[SHOT CONTINUITY — this shot follows shot {prev_num}]\n"
            f"MAINTAIN EXACT VISUAL CONSISTENCY with the previous shot:\n"
            f"{body}\n"
            f"Seamless visual edit: same set dressing, same lighting, "
            f"no costume or location changes between cuts.\n"
        )
        return prefix

    def get_prev_last_frame(self) -> str:
        """Returns last_frame_path of previous shot if raccord is enabled, else ''."""
        if not self._cb.isChecked() or not self._prev_shot:
            return ""
        return self._prev_shot.get("last_frame_path", "")

    def get_i2v_frame(self) -> str:
        """Returns last_frame_path of prev shot when I2V continuity checkbox is enabled, else ''."""
        if not self._i2v_row_widget.isVisible() or not self._i2v_cb.isChecked():
            return ""
        if not self._prev_shot:
            return ""
        path = self._prev_shot.get("last_frame_path", "")
        return path if path and os.path.isfile(path) else ""


# ── Camera & optics picker (compact, for Seedance tab) ────────────────────────

class _CameraOpticsPicker(QFrame):
    """Compact focal picker for the Studio IA tab. Camera/optics/mic come from Image & Son."""

    def __init__(self):
        super().__init__()
        self._focal_from_shot: bool = False
        self.setStyleSheet("QFrame{background:transparent;border:none;}")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 2, 0, 2)
        lay.setSpacing(8)

        # Focal is defined in the storyboard — no override in Studio IA
        from core.storyboard import FOCALS
        self._cb_focal = combo(["— Aucune —"] + FOCALS)
        self._cb_focal.setVisible(False)
        self._focal_lbl = QLabel("Focale :")
        self._focal_lbl.setVisible(False)
        lay.addStretch()

    def _on_focal_changed(self):
        self._focal_from_shot = False
        self._update_focal_style()

    def _update_focal_style(self):
        color = C['accent'] if self._focal_from_shot else C['text_secondary']
        self._focal_lbl.setStyleSheet(
            f"color:{color};font-size:11px;font-weight:600;background:transparent;border:none;"
        )

    def set_focal_from_shot(self, focal: str):
        """Sets focal from storyboard shot (shown in red). Empty string clears the shot focal."""
        self._cb_focal.blockSignals(True)
        if focal:
            idx = self._cb_focal.findText(focal)
            if idx >= 0:
                self._cb_focal.setCurrentIndex(idx)
                self._focal_from_shot = True
            else:
                self._cb_focal.setCurrentIndex(0)
                self._focal_from_shot = False
        else:
            self._cb_focal.setCurrentIndex(0)
            self._focal_from_shot = False
        self._cb_focal.blockSignals(False)
        self._update_focal_style()

    def get_suffix(self) -> str:
        """Returns the English suffix (camera + optics + filters) to append to the Seedance prompt."""
        prefs = cam_prefs.get_camera_prefs()
        return build_camera_prompt_suffix(prefs)

    def refresh(self):
        pass  # camera/optics/mic come from Image & Son; no labels to refresh here


# ── Seed widget ───────────────────────────────────────────────────────────────

class _SeedWidget(QFrame):
    """Compact seed lock — keeps the same visual 'DNA' across shots when locked."""

    def __init__(self):
        super().__init__()
        self._locked = False
        self.setStyleSheet(
            f"QFrame{{background:{C['bg2']};border:1px solid {C['border']};border-radius:8px;}}"
        )
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 8, 12, 8)
        lay.setSpacing(8)

        self._lock_btn = QPushButton("🔓")
        self._lock_btn.setFixedSize(28, 28)
        self._lock_btn.setCheckable(True)
        self._lock_btn.setToolTip(
            "Verrouiller la graine visuelle — même apparence pour tous les plans"
        )
        self._lock_btn.setStyleSheet(
            f"QPushButton{{background:transparent;border:1px solid {C['border']};"
            f"border-radius:6px;font-size:13px;color:{C['text_dim']};}}"
            f"QPushButton:checked{{background:rgba(124,107,255,0.18);"
            f"border-color:{C['accent']};color:{C['accent']};}}"
            f"QPushButton:hover{{background:{C['bg3']};}}"
        )
        self._lock_btn.toggled.connect(self._on_toggle)
        lay.addWidget(self._lock_btn)

        col = QVBoxLayout()
        col.setSpacing(1)
        lbl_title = QLabel("Graine visuelle (Seed)")
        lbl_title.setStyleSheet(
            f"color:{C['text_secondary']};font-size:10px;font-weight:700;"
            f"background:transparent;border:none;"
        )
        self._lbl_hint = QLabel("Aléatoire — résultats variables à chaque génération")
        self._lbl_hint.setStyleSheet(
            f"color:{C['text_dim']};font-size:9px;background:transparent;border:none;"
        )
        col.addWidget(lbl_title)
        col.addWidget(self._lbl_hint)
        lay.addLayout(col, 1)

        self._seed_input = QLineEdit()
        self._seed_input.setPlaceholderText("0 – 999 999 999")
        self._seed_input.setFixedWidth(118)
        self._seed_input.setFixedHeight(26)
        self._seed_input.setValidator(QIntValidator(0, 999_999_999))
        self._seed_input.setEnabled(False)
        self._seed_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._seed_input.setStyleSheet(
            f"QLineEdit{{background:{C['bg3']};color:{C['text_primary']};"
            f"border:1px solid {C['border']};border-radius:5px;padding:3px 6px;"
            f"font-size:11px;font-family:'Consolas',monospace;}}"
            f"QLineEdit:enabled{{border-color:{C['accent']};}}"
            f"QLineEdit:disabled{{color:{C['text_dim']};}}"
        )
        lay.addWidget(self._seed_input)

    def _on_toggle(self, checked: bool):
        self._locked = checked
        self._lock_btn.setText("🔒" if checked else "🔓")
        self._seed_input.setEnabled(checked)
        if checked:
            self._lbl_hint.setText("Verrouillée — même ADN visuel pour tous les plans")
            self._lbl_hint.setStyleSheet(
                f"color:{C['accent']};font-size:9px;background:transparent;border:none;"
            )
        else:
            self._lbl_hint.setText("Aléatoire — résultats variables à chaque génération")
            self._lbl_hint.setStyleSheet(
                f"color:{C['text_dim']};font-size:9px;background:transparent;border:none;"
            )

    def get_seed(self) -> int | None:
        """Returns the locked seed value, or None if unlocked."""
        if not self._locked:
            return None
        text = self._seed_input.text().strip()
        if text:
            try:
                return int(text)
            except ValueError:
                pass
        return None

    def set_last_seed(self, seed: int):
        """After generation, record the seed that was used."""
        if seed and seed > 0:
            self._seed_input.setText(str(seed))


# ── GCS warning bar ───────────────────────────────────────────────────────────

class _GCSWarningBar(QFrame):
    """Shown after a generation when ref image uploads failed due to GCS being unavailable."""

    def __init__(self):
        super().__init__()
        self.setVisible(False)
        self.setStyleSheet(
            "QFrame{background:rgba(255,160,50,0.10);"
            "border:1px solid rgba(255,160,50,0.38);border-radius:8px;}"
        )
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 8, 12, 8)
        lay.setSpacing(10)

        icon = QLabel("⚠")
        icon.setFixedWidth(18)
        icon.setStyleSheet(
            "color:#ffa032;font-size:15px;font-weight:700;"
            "background:transparent;border:none;"
        )
        lay.addWidget(icon)

        col = QVBoxLayout()
        col.setSpacing(2)
        self._t1 = QLabel("Images de référence non transmises à Seedance")
        self._t1.setStyleSheet(
            "color:#ffa032;font-size:10px;font-weight:800;"
            "letter-spacing:0.3px;background:transparent;border:none;"
        )
        self._t2 = QLabel(
            "L'upload des images de référence (personnages, décors, véhicules) a échoué. "
            "Vérifie que ta clé fal.ai est correcte dans les Paramètres du plugin."
        )
        self._t2.setWordWrap(True)
        self._t2.setStyleSheet(
            f"color:{C['text_secondary']};font-size:10px;background:transparent;border:none;"
        )
        self._t3 = QLabel("")
        self._t3.setWordWrap(True)
        self._t3.setVisible(False)
        self._t3.setStyleSheet(
            "color:#ffa032;font-size:9px;font-family:'Consolas',monospace;"
            "background:transparent;border:none;"
        )
        col.addWidget(self._t1)
        col.addWidget(self._t2)
        col.addWidget(self._t3)
        lay.addLayout(col, 1)

        close = QPushButton("✕")
        close.setFixedSize(20, 20)
        close.setStyleSheet(
            f"QPushButton{{background:transparent;color:{C['text_dim']};"
            f"border:none;font-size:11px;font-weight:700;border-radius:4px;}}"
            f"QPushButton:hover{{color:{C['text_primary']};background:{C['bg3']};}}"
        )
        close.clicked.connect(lambda: self.setVisible(False))
        lay.addWidget(close)

    def show_warning(self, sent: int = 0, attempted: int = 0, detail: str = ""):
        if attempted > 0 and sent > 0:
            self._t1.setText(
                f"Images de référence partiellement transmises ({sent}/{attempted})"
            )
            self._t2.setText(
                "Certaines images de référence n'ont pas pu être uploadées — "
                "la génération a été lancée avec les images disponibles."
            )
        else:
            self._t1.setText("Images de référence non transmises à Seedance")
            self._t2.setText(
                "L'upload des images de référence (personnages, décors, véhicules) a échoué. "
                "Vérifie que ta clé fal.ai est correcte dans les Paramètres du plugin."
            )
        if detail:
            self._t3.setText(f"Détail : {detail}")
            self._t3.setVisible(True)
        else:
            self._t3.setVisible(False)
        self.setVisible(True)


# ── Creative control panel ────────────────────────────────────────────────────

_CREATIVE_DEFS = [
    # (key, group, fr_label, left_pole, right_pole, {pos: english_phrase})
    # pos=3 is neutral → no injection
    ("prompt_adherence", "RÉALISATION", "Interprétation", "Créatif", "Littéral", {
        1: "experimental free cinematic interpretation, prioritize visual impact over literal faithfulness",
        2: "loose creative adaptation, loosely inspired by the prompt",
        4: "close to the prompt with minor artistic liberties",
        5: "strictly faithful to the prompt description, literal visual rendering",
    }),
    ("camera_motion", "RÉALISATION", "Caméra", "Fixe", "Dynamique", {
        1: "completely static camera, locked tripod, absolutely no camera movement",
        2: "very subtle camera movement, nearly static",
        4: "active camera movement, noticeable dynamic motion",
        5: "highly dynamic handheld camera, fast kinetic movement",
    }),
    ("motion_strength", "RÉALISATION", "Mouvement", "Subtil", "Intense", {
        1: "minimal movement, near-static scene, very subtle micro-motions only",
        2: "gentle subtle motion, low scene dynamics, soft gentle movement",
        4: "strong visual dynamics, active motion, significant scene transformation",
        5: "maximum motion intensity, extreme visual transformation, full kinetic energy",
    }),
    ("drama_level", "RÉALISATION", "Atmosphère", "Calme", "Dramatique", {
        1: "calm peaceful atmosphere, minimal drama, serene quiet mood",
        2: "relaxed tone, mild gentle tension",
        4: "strong dramatic tension, intense cinematic atmosphere",
        5: "strong drama, high tension, deeply intense cinematic atmosphere",
    }),
    ("action_pace", "RÉALISATION", "Rythme", "Lent", "Rapide", {
        1: "very slow contemplative rhythm, long slow takes",
        2: "slow calm pace, deliberate unhurried timing",
        4: "fast-paced energetic rhythm, quick action",
        5: "very fast pace, high-energy rapid action sequence",
    }),
    ("lighting_contrast", "RÉALISATION", "Lumière", "Douce", "Contrastée", {
        1: "very soft diffused lighting, no harsh shadows, flat even illumination",
        2: "soft natural lighting, gentle soft shadows",
        4: "strong contrast, deep shadows, crisp bright highlights",
        5: "strong high contrast, dramatic chiaroscuro lighting",
    }),
    ("decor_fidelity", "FIDÉLITÉ", "Décor", "Libre", "Exact", {
        1: "creative setting interpretation, atmospheric impression only",
        2: "loosely inspired by the described location",
        4: "close match to the described decor and location",
        5: "exact decor reproduction, strict match to every described location detail",
    }),
    ("character_fidelity", "FIDÉLITÉ", "Personnages", "Libres", "Stricts", {
        1: "flexible character appearance, general type only",
        2: "loosely matching character description",
        4: "close match to character description and appearance",
        5: "strict character fidelity, exact match to described physical appearance",
    }),
    ("temporal_coherence", "FIDÉLITÉ", "Cohérence", "Variable", "Stable", {
        1: "allow temporal discontinuities and dreamlike visual transitions",
        2: "slightly loose temporal flow, some visual variation allowed",
        4: "strong temporal coherence, smooth consistent motion flow",
        5: "maximum temporal stability, perfectly consistent motion, no flickering",
    }),
    ("realism", "ESTHÉTIQUE", "Rendu", "Stylisé", "Réaliste", {
        1: "highly stylized surreal aesthetic, artistic painterly visual treatment",
        2: "stylized look with graphic or painterly quality",
        4: "mostly realistic with subtle cinematic treatment",
        5: "photorealistic documentary-style natural rendering",
    }),
    ("visual_density", "ESTHÉTIQUE", "Composition", "Épurée", "Riche", {
        1: "minimalist composition, clean empty frame, single subject focus",
        2: "simple clean composition, few visual elements",
        4: "rich detailed composition, many visual elements",
        5: "very dense visual composition, richly layered detail",
    }),
    ("depth_of_field", "ESTHÉTIQUE", "Prof. de champ", "Net", "Flou", {
        1: "deep focus, everything sharp, infinite depth of field, all elements crisp",
        2: "moderate depth of field, slight background softness",
        4: "shallow depth of field, soft blurred background, subject isolation, cinematic bokeh",
        5: "extreme shallow depth of field, heavy bokeh, strong background blur, wide-aperture lens",
    }),
    ("saturation", "ESTHÉTIQUE", "Saturation", "Désaturé", "Éclatant", {
        1: "desaturated palette, muted dull tones, near-monochromatic, low chroma",
        2: "subdued colors, soft muted tones, slightly desaturated palette",
        4: "vivid saturated colors, rich chromatic intensity, punchy color grading",
        5: "hyper-saturated, extremely vivid colors, intense high-chroma palette",
    }),
]

# Slider position (1-5) → Seedance safety_tolerance API value
_SAFETY_MAP = {1: 1, 2: 2, 3: 3, 4: 5, 5: 6}

_CREATIVE_PHRASES = {d[0]: d[5] for d in _CREATIVE_DEFS}


class _CreativeControlPanel(QFrame):
    """Collapsible panel — creative & fidelity controls for Seedance generation."""

    def __init__(self):
        super().__init__()
        self.setObjectName("creative_panel")
        self.setStyleSheet(
            f"QFrame#creative_panel{{background:{C['bg1']};"
            f"border:1px solid {C['border']};border-radius:10px;}}"
        )
        self._expanded = False
        self._sliders: dict[str, QSlider] = {}
        self._safety_slider: QSlider | None = None
        self._safety_val_lbl: QLabel | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Toggle header ──────────────────────────────────────────────────────
        self._header = QPushButton("⚙  Contrôles créatifs    ▶")
        self._header.setCursor(Qt.CursorShape.PointingHandCursor)
        self._header.setFixedHeight(36)
        self._header.setStyleSheet(
            f"QPushButton{{background:transparent;border:none;"
            f"color:{C['text_secondary']};font-size:11px;font-weight:700;"
            f"text-align:left;padding:0 14px;}}"
            f"QPushButton:hover{{color:{C['text_primary']};}}"
        )
        self._header.clicked.connect(self._toggle)
        root.addWidget(self._header)

        # ── Collapsible body ───────────────────────────────────────────────────
        self._body = QWidget()
        self._body.setVisible(False)
        body_lay = QVBoxLayout(self._body)
        body_lay.setContentsMargins(14, 4, 14, 12)
        body_lay.setSpacing(4)

        current_group = None
        for key, group, fr_label, left_pole, right_pole, _ in _CREATIVE_DEFS:
            if group != current_group:
                current_group = group
                if body_lay.count() > 0:
                    body_lay.addSpacing(6)
                g_lbl = QLabel(group)
                g_lbl.setStyleSheet(
                    f"color:{C['text_dim']};font-size:9px;font-weight:700;"
                    f"font-family:'Consolas',monospace;letter-spacing:1px;background:transparent;"
                )
                body_lay.addWidget(g_lbl)
            body_lay.addLayout(self._make_slider_row(key, fr_label, left_pole, right_pole))

        # Separator + safety tolerance
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background:{C['border']};")
        body_lay.addSpacing(8)
        body_lay.addWidget(sep)
        body_lay.addSpacing(6)

        ct_lbl = QLabel("CONTENU")
        ct_lbl.setStyleSheet(
            f"color:{C['text_dim']};font-size:9px;font-weight:700;"
            f"font-family:'Consolas',monospace;letter-spacing:1px;background:transparent;"
        )
        body_lay.addWidget(ct_lbl)
        body_lay.addLayout(self._make_safety_row())

        # Reset button
        body_lay.addSpacing(8)
        reset_row = QHBoxLayout()
        reset_row.addStretch()
        reset_btn = QPushButton("↺  Réinitialiser")
        reset_btn.setFixedHeight(26)
        reset_btn.setStyleSheet(
            f"QPushButton{{background:{C['bg3']};border:1px solid {C['border']};"
            f"border-radius:6px;color:{C['text_dim']};font-size:10px;padding:0 12px;}}"
            f"QPushButton:hover{{color:{C['text_primary']};border-color:{C['border_bright']};}}"
        )
        reset_btn.clicked.connect(self._reset)
        reset_row.addWidget(reset_btn)
        body_lay.addLayout(reset_row)

        root.addWidget(self._body)

    # ── Helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _slider_style() -> str:
        return (
            f"QSlider::groove:horizontal{{height:4px;background:{C['bg3']};border-radius:2px;}}"
            f"QSlider::handle:horizontal{{width:12px;height:12px;margin:-4px 0;"
            f"background:{C['accent']};border-radius:6px;}}"
            f"QSlider::sub-page:horizontal{{background:{C['accent_dim']};border-radius:2px;}}"
        )

    def _make_slider_row(self, key: str, fr_label: str,
                          left_pole: str, right_pole: str) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(8)
        row.setContentsMargins(0, 0, 0, 0)

        lbl = QLabel(fr_label)
        lbl.setFixedWidth(82)
        lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:10px;background:transparent;")
        row.addWidget(lbl)

        left_lbl = QLabel(left_pole)
        left_lbl.setFixedWidth(46)
        left_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        left_lbl.setStyleSheet(f"color:{C['text_dim']};font-size:9px;background:transparent;")
        row.addWidget(left_lbl)

        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(1, 5)
        slider.setValue(3)
        slider.setFixedHeight(18)
        slider.setStyleSheet(self._slider_style())
        self._sliders[key] = slider
        row.addWidget(slider, 1)

        right_lbl = QLabel(right_pole)
        right_lbl.setFixedWidth(56)
        right_lbl.setStyleSheet(f"color:{C['text_dim']};font-size:9px;background:transparent;")
        row.addWidget(right_lbl)

        val_lbl = QLabel("·")
        val_lbl.setFixedWidth(16)
        val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        val_lbl.setStyleSheet(
            f"color:{C['accent']};font-size:9px;font-weight:700;"
            f"font-family:'Consolas',monospace;background:transparent;"
        )
        row.addWidget(val_lbl)
        slider.valueChanged.connect(
            lambda v, lbl=val_lbl: lbl.setText("·" if v == 3 else str(v))
        )
        return row

    def _make_safety_row(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(8)
        row.setContentsMargins(0, 0, 0, 0)

        lbl = QLabel("Tolérance")
        lbl.setFixedWidth(82)
        lbl.setStyleSheet(f"color:{C['text_secondary']};font-size:10px;background:transparent;")
        row.addWidget(lbl)

        left_lbl = QLabel("Strict")
        left_lbl.setFixedWidth(46)
        left_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        left_lbl.setStyleSheet(f"color:{C['text_dim']};font-size:9px;background:transparent;")
        row.addWidget(left_lbl)

        self._safety_slider = QSlider(Qt.Orientation.Horizontal)
        self._safety_slider.setRange(1, 5)
        self._safety_slider.setValue(5)
        self._safety_slider.setFixedHeight(18)
        self._safety_slider.setStyleSheet(self._slider_style())
        row.addWidget(self._safety_slider, 1)

        right_lbl = QLabel("Permissif")
        right_lbl.setFixedWidth(56)
        right_lbl.setStyleSheet(f"color:{C['text_dim']};font-size:9px;background:transparent;")
        row.addWidget(right_lbl)

        self._safety_val_lbl = QLabel("6")
        self._safety_val_lbl.setFixedWidth(16)
        self._safety_val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._safety_val_lbl.setStyleSheet(
            f"color:{C['accent']};font-size:9px;font-weight:700;"
            f"font-family:'Consolas',monospace;background:transparent;"
        )
        row.addWidget(self._safety_val_lbl)
        self._safety_slider.valueChanged.connect(
            lambda v: self._safety_val_lbl.setText(str(_SAFETY_MAP[v]))
        )
        return row

    # ── Public API ────────────────────────────────────────────────────────────

    def _toggle(self):
        self._expanded = not self._expanded
        self._body.setVisible(self._expanded)
        arrow = "▼" if self._expanded else "▶"
        self._header.setText(f"⚙  Contrôles créatifs    {arrow}")

    def _reset(self):
        for slider in self._sliders.values():
            slider.setValue(3)
        if self._safety_slider:
            self._safety_slider.setValue(5)

    def get_creative_suffix(self) -> str:
        parts = []
        for key, slider in self._sliders.items():
            v = slider.value()
            if v == 3:
                continue
            phrase = _CREATIVE_PHRASES.get(key, {}).get(v, "")
            if phrase:
                parts.append(phrase)
        return ", ".join(parts)

    def get_safety_tolerance(self) -> int:
        return _SAFETY_MAP[self._safety_slider.value()] if self._safety_slider else 6


# ── Prompt preview — translate worker ─────────────────────────────────────────

class _PreviewTranslateWorker(QThread):
    done = pyqtSignal(str)

    def __init__(self, text: str):
        super().__init__()
        self._text = text

    def run(self):
        try:
            from core.lang import translate_to_english
            result = translate_to_english(self._text)
            self.done.emit(result or self._text)
        except Exception:
            self.done.emit(self._text)


class _FinalPromptWorker(QThread):
    """Produit le prompt FINAL de l'encart, EXACTEMENT comme l'envoi :
    api.video_prompt.compose() → prose anglaise dense (style, heure, fiches et son
    intégrés). Repli sur la traduction historique si la composition est indisponible
    (pas de clé, erreur API, prompt non éligible) — jamais bloquant.

    `composed` dit à l'UI quel chemin a été pris : le prompt final doit refléter le
    même chemin à l'envoi, sinon l'écran mentirait sur ce qui part réellement."""
    done = pyqtSignal(str, bool, str)   # (prompt_final, composed, raison_si_repli)

    def __init__(self, prompt: str, ctx: dict):
        super().__init__()
        self._prompt = prompt
        self._ctx = dict(ctx or {})

    def _with_dialogues(self, text: str) -> str:
        """Traduit UNIQUEMENT les dialogues vers la langue du plan (colonne
        « Langues » du Storyboard) — fait ICI pour que l'utilisateur VOIE les
        répliques dans la bonne langue ; l'envoi ne les retraduit donc pas."""
        lang = (self._ctx.get("dialogue_lang") or "en")
        try:
            from core.lang import translate_dialogues_to
            return translate_dialogues_to(text, lang) or text
        except Exception:
            return text

    def run(self):
        # Raison EXACTE d'un repli : affichée dans « Éléments injectés » pour que
        # l'utilisateur sache quoi corriger (au lieu d'un échec silencieux).
        why = ""
        try:
            from core.ai_provider import key_error as _ke
            why = _ke(task="video_prompt") or ""
        except Exception:
            why = ""
        if not why:
            try:
                from api.video_prompt import compose as _compose
                out = _compose(
                    self._prompt,
                    style_suffix=self._ctx.get("style_suffix", ""),
                    time_suffix=self._ctx.get("time_suffix", ""),
                    duration=self._ctx.get("duration"),
                    character_notes=self._ctx.get("character_notes", ""),
                    visual_context=self._ctx.get("visual_context", ""),
                    include_sound=bool(self._ctx.get("audio", True)),
                    sound_notes=self._ctx.get("sound_notes", ""),
                    # Grammaire du moteur SÉLECTIONNÉ (champs Seedance, phrase
                    # continue Veo, directive Kling…) — demande Matthieu 2026-07-25.
                    engine=self._ctx.get("engine", ""),
                )
                if out:
                    self.done.emit(self._with_dialogues(out), True, "")
                    return
                # Distinguer un ÉCHEC D'API (crédits, quota, clé) d'un rejet du
                # contrôle qualité : confondre les deux envoyait chercher un bug
                # dans l'app alors que le compte était à zéro (constat 2026-07-25).
                try:
                    from api.video_prompt import LAST_COMPOSE_ERROR as _lce
                except Exception:
                    _lce = ""
                why = _lce or "le moteur a renvoyé une prose invalide (contrôle qualité)"
            except Exception as e:
                why = f"erreur du moteur de composition ({type(e).__name__})"
        # Repli : le prompt est APLATI (aucune étiquette de section — un prompt
        # envoyé n'en contient jamais) puis traduit en anglais.
        try:
            from core.prompt_sections import flatten as _flat
            from core.lang import translate_to_english_ex
            _plain = _flat(self._prompt) or self._prompt
            _t, _terr = translate_to_english_ex(_plain)
            _t = _t or _plain
            # La traduction rend le texte INCHANGÉ quand elle ne peut pas
            # travailler. On remonte la VRAIE cause (crédits épuisés, quota, clé
            # invalide) : « indisponible » tout court envoyait chercher un bug dans
            # l'app alors que le compte API était à zéro (constat 2026-07-25).
            if _t.strip() == _plain.strip():
                _extra = ("le prompt n'a PAS pu être traduit en anglais — "
                          + (_terr or "moteur de traduction indisponible"))
                why = f"{why} ; {_extra}" if why else _extra
            self.done.emit(self._with_dialogues(_t), False, why)
        except Exception:
            self.done.emit(self._prompt, False, why or "assemblage indisponible")


# ── Tab T2V ───────────────────────────────────────────────────────────────────

class TabT2V(QScrollArea):
    generation_done = pyqtSignal(dict)
    # Texte d'estimation de prix (sélection × durée × grille du distributeur) —
    # relayé par SeedanceWidget dans le bandeau fixe SOUS les onglets, toujours
    # visible sans scroller (demande Matthieu 2026-07-16).
    price_estimate_changed = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._worker = None
        self._enhance_worker = None
        self._active_shot_title: str = ""
        self._active_shot: dict | None = None
        self._active_shot_apercus: list[str] = []
        self._active_mood_path: str = ""   # mood actif du plan (réf « Se référer au mood »)
        self._shot_lipsync_worker = None   # worker lip-sync post-génération (storyboard)
        self._pending_advance = (None, "") # (result, davinci_msg) en attente après lip-sync
        self._batch_queue:   list[dict] = []
        self._batch_total:   int        = 0
        self._batch_idx:     int        = 0
        self._is_batch_mode: bool       = False
        self._last_seed:     int | None = None
        # ── Mémoire des prompts finaux déjà composés ──────────────────────────
        # Composer un prompt final est un APPEL IA payant. Revenir sur un plan déjà
        # composé, sans rien avoir changé au storyboard, le refaisait payer une
        # deuxième fois (constat Matthieu 2026-07-25). La clé est l'empreinte de
        # TOUT ce qui entre dans la composition (texte du plan, moteur, durée, style,
        # fiches personnages, son, langue des dialogues…) : si l'un d'eux bouge, la
        # clé change et la composition est refaite — sinon elle est réutilisée
        # instantanément, sans réseau. Portée : la session (vidé à la fermeture).
        self._final_cache: dict[str, tuple] = {}
        self._final_cache_key_pending: str  = ""
        self._final_from_cache: bool        = False

        container = QWidget()
        self.setWidget(container)
        lay = QVBoxLayout(container)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(16)

        lay.addWidget(HelpBlock("Studio IA — Générer un clip vidéo IA", [
            "▸ Storyboard : sélectionnez un plan pour pré-remplir le prompt, la durée et la caméra automatiquement.",
            "▸ Batch : cochez plusieurs plans pour les générer en file d'attente.",
            "▸ Casting : ajoutez des personnages pour injecter leurs portraits comme images de référence visuelles.",
            "▸ Style de film : choisissez un preset ou importez une image de référence pour définir l'esthétique du clip.",
            "▸ Continuité : la dernière frame du plan précédent s'injecte automatiquement comme image de départ.",
            "▸ Seed : verrouillez un seed pour garantir la cohérence visuelle entre plusieurs clips.",
            "▸ Contrôles créatifs : réglez l'interprétation, le rythme, la fidélité et la tolérance de contenu.",
            "▸ Mode mock : sans clé fal.ai configurée, la génération est simulée localement (aucun crédit consommé).",
        ], C))

        # Bandeau « plan repris » (Historique → « ↑ HD ») — non-modal, masqué par
        # défaut, rempli par prefill_from_seed().
        self._reprise_banner = QLabel("")
        self._reprise_banner.setWordWrap(True)
        self._reprise_banner.setVisible(False)
        self._reprise_banner.setStyleSheet(
            f"QLabel{{background:rgba(124,107,255,0.12);border:1px solid {C['accent']};"
            f"border-radius:8px;color:{C['text_primary']};font-size:11px;padding:8px 12px;}}"
        )
        lay.addWidget(self._reprise_banner)

        # ── Référence visuelle (template de style) ────────────────────────────
        self._film_style_frame = QFrame()
        self._film_style_frame.setStyleSheet(
            f"QFrame{{background:rgba(124,107,255,0.08);"
            f"border:1px solid {C['accent_dim']};border-radius:8px;}}"
        )
        _fs_outer = QVBoxLayout(self._film_style_frame)
        _fs_outer.setContentsMargins(14, 12, 14, 12)
        _fs_outer.setSpacing(8)
        _fs_outer.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        _fs_lbl = QLabel("Choisir une référence visuelle")
        _fs_lbl.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        _fs_lbl.setStyleSheet(
            f"color:{C['accent']};font-size:11px;font-weight:700;"
            f"background:transparent;border:none;"
        )
        _fs_outer.addWidget(_fs_lbl)

        # Rectangle fixe — toujours visible, jamais redimensionné
        self._style_ref_path: str = ""
        _preview_frame = QFrame()
        _preview_frame.setFixedSize(160, 140)
        _preview_frame.setStyleSheet(
            f"QFrame{{background:{C['bg2']};border:1px solid {C['border_bright']};"
            f"border-radius:8px;}}"
        )
        _pf_lay = QVBoxLayout(_preview_frame)
        _pf_lay.setContentsMargins(4, 4, 4, 4)
        _pf_lay.setSpacing(0)

        self._style_ref_thumb = QLabel()
        self._style_ref_thumb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._style_ref_thumb.setStyleSheet("background:transparent;border:none;")
        _pf_lay.addWidget(self._style_ref_thumb, 1)

        _rect_row = QHBoxLayout()
        _rect_row.addStretch()
        _rect_row.addWidget(_preview_frame)
        _rect_row.addStretch()
        _fs_outer.addLayout(_rect_row)

        # Bouton "Template de style" — toujours visible
        self._btn_style_gallery = QPushButton("🖼  Template de style")
        self._btn_style_gallery.setFixedHeight(28)
        self._btn_style_gallery.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_style_gallery.setStyleSheet(
            f"QPushButton{{background:rgba(124,107,255,0.10);"
            f"color:{C['accent']};border:1px solid {C['accent_dim']};"
            f"border-radius:5px;font-size:10px;font-weight:700;padding:0 12px;}}"
            f"QPushButton:hover{{background:rgba(124,107,255,0.20);"
            f"border-color:{C['accent']};}}"
            f"QPushButton:pressed{{background:rgba(124,107,255,0.28);}}"
        )
        self._btn_style_gallery.clicked.connect(self._on_style_gallery)
        _btn_row = QHBoxLayout()
        _btn_row.addStretch()
        _btn_row.addWidget(self._btn_style_gallery)
        _btn_row.addStretch()
        _fs_outer.addLayout(_btn_row)

        # Bouton "Retirer" — visible seulement quand un template est sélectionné
        self._style_ref_clear_btn = QPushButton("× Retirer")
        self._style_ref_clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._style_ref_clear_btn.setFixedHeight(24)
        self._style_ref_clear_btn.setVisible(False)
        self._style_ref_clear_btn.setStyleSheet(
            f"QPushButton{{background:transparent;color:{C['text_dim']};"
            f"border:1px solid {C['border']};border-radius:4px;"
            f"font-size:10px;padding:0 8px;}}"
            f"QPushButton:hover{{color:{C['red']};border-color:{C['red']};}}"
            f"QPushButton:pressed{{color:rgba(230,80,80,0.7);}}"
        )
        self._style_ref_clear_btn.clicked.connect(self._on_style_ref_clear)
        _clear_row = QHBoxLayout()
        _clear_row.addStretch()
        _clear_row.addWidget(self._style_ref_clear_btn)
        _clear_row.addStretch()
        _fs_outer.addLayout(_clear_row)

        # ── En-tête repliable (comme dans Live — replié par défaut) ──────────
        self._film_style_frame.setVisible(False)
        self._btn_style_toggle = QPushButton("▸  Choisir les références")
        self._btn_style_toggle.setCheckable(True)
        self._btn_style_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_style_toggle.setStyleSheet(
            f"QPushButton{{background:{C['bg2']};color:{C['text_secondary']};"
            f"border:1px solid {C['border']};border-radius:8px;text-align:left;"
            f"font-size:11px;font-weight:700;padding:8px 14px;}}"
            f"QPushButton:hover{{background:{C['bg3']};color:{C['text_primary']};}}"
            f"QPushButton:checked{{color:{C['accent']};border-color:{C['accent_dim']};}}")

        def _toggle_style(checked):
            self._film_style_frame.setVisible(checked)
            self._btn_style_toggle.setText(
                ("▾  " if checked else "▸  ") + "Choisir les références")
        self._btn_style_toggle.toggled.connect(_toggle_style)
        # Menu « Choisir les références » RETIRÉ de l'affichage (demande Matthieu
        # 2026-07-23) : les références partent automatiquement (mosaïques casting/
        # décor/etc.). Les widgets restent vivants et cachés — aucune logique cassée.
        self._btn_style_toggle.setParent(self)
        self._btn_style_toggle.hide()
        self._film_style_frame.setParent(self)
        self._film_style_frame.hide()

        # ── Storyboard selector ───────────────────────────────────────────────
        self._storyboard = StoryboardSelector()
        self._storyboard.shot_selected.connect(self._on_shot_selected)
        self._storyboard.shots_selected.connect(self._on_shots_selected)
        lay.addWidget(self._storyboard)

        # Checkbox globale — désactive l'envoi de TOUTES les images de référence
        self._no_ref_global_cb = QCheckBox("⊘  Ne pas envoyer les images de référence")
        self._no_ref_global_cb.setToolTip(
            "Quand cochée, aucune image de référence (personnages, décors, accessoires, "
            "véhicules) n'est envoyée à Seedance — génération texte uniquement."
        )
        self._no_ref_global_cb.setStyleSheet(
            f"QCheckBox{{color:{C['text_dim']};font-size:10px;background:transparent;spacing:5px;}}"
            f"QCheckBox:hover{{color:{C['text_secondary']};}}"
            f"QCheckBox::indicator{{width:13px;height:13px;border:1px solid {C['border']};"
            f"border-radius:3px;background:{C['bg3']};}}"
            f"QCheckBox::indicator:checked{{background:{C['accent_dim']};"
            f"border-color:{C['accent']};}}"
        )
        # Case « Ne pas envoyer les images de référence » RETIRÉE de l'affichage
        # (demande Matthieu 2026-07-23) — le widget reste vivant (état lu à l'envoi).
        self._no_ref_global_cb.setParent(self)
        self._no_ref_global_cb.hide()

        # Description du plan sélectionné
        self._shot_desc_lbl = QLabel("")
        self._shot_desc_lbl.setWordWrap(True)
        self._shot_desc_lbl.setVisible(False)
        self._shot_desc_lbl.setStyleSheet(
            f"color:{C['text_secondary']};font-size:11px;font-style:italic;"
            f"background:transparent;border:none;padding:2px 0 4px 0;"
        )
        lay.addWidget(self._shot_desc_lbl)

        # ── Durée + ADN visuel (sur la même ligne) ───────────────────────────
        _dur_outer = QHBoxLayout()
        _dur_outer.setContentsMargins(0, 0, 0, 0)
        _dur_outer.setSpacing(8)

        _dur_lbl_w = QLabel("Durée :")
        _dur_lbl_w.setStyleSheet(
            f"color:{C['text_secondary']};font-size:10px;font-weight:600;"
            f"background:transparent;border:none;"
        )
        _dur_outer.addWidget(_dur_lbl_w)
        self.cb_dur = combo(["4 s", "5 s", "8 s", "10 s", "12 s", "15 s"])
        self.cb_dur.setFixedWidth(100)
        _dur_outer.addWidget(self.cb_dur)
        self._dur_lock_lbl = QLabel("")
        self._dur_lock_lbl.setStyleSheet(
            f"color:{C['red']};font-size:9px;font-family:'Consolas',monospace;"
            f"background:transparent;border:none;"
        )
        _dur_outer.addWidget(self._dur_lock_lbl)

        _dur_outer.addStretch()
        # Choix de durée RETIRÉ de l'affichage (2026-07-23) : la durée vient du
        # storyboard. Widgets vivants et cachés (cb_dur est lu à l'envoi).
        _dur_row_w = QWidget(self)
        _dur_row_w.setLayout(_dur_outer)
        _dur_row_w.hide()

        self._seed_lock_btn = QPushButton("🔓  ADN visuel — aléatoire")
        self._seed_lock_btn.setCheckable(True)
        self._seed_lock_btn.setFixedHeight(26)
        self._seed_lock_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._seed_lock_btn.setToolTip(
            "Verrouiller l'ADN visuel — même empreinte visuelle pour tous les plans"
        )
        self._seed_lock_btn.setStyleSheet(
            f"QPushButton{{background:transparent;border:1px solid {C['border']};"
            f"border-radius:6px;font-size:10px;font-weight:600;color:{C['text_dim']};"
            f"padding:0 10px;}}"
            f"QPushButton:checked{{background:rgba(124,107,255,0.12);"
            f"border-color:{C['accent']};color:{C['accent']};}}"
            f"QPushButton:hover{{background:{C['bg3']};}}"
        )
        self._seed_lock_btn.toggled.connect(self._on_seed_toggle)
        # L'ADN visuel vit désormais dans RENDU & AUDIO, en PREMIÈRE position
        # (demande Matthieu 2026-07-23) — inséré plus bas dans _raccords_lay.
        # Son verrouillage/déverrouillage automatique est inchangé.
        self._t2v_adn_row = QHBoxLayout()
        self._t2v_adn_row.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self._t2v_adn_row.addWidget(self._seed_lock_btn)
        # Seed verrouillée : transmise ou non par le distributeur (05/10/2026),
        # juste sous le bouton.
        from ui.seed_reprise import make_status_label as _seed_status_label
        self._seed_status_lbl = _seed_status_label()

        # ── Panel multi-sélection (visible uniquement lors d'une sélection multiple) ──
        self._multi_panel = QFrame()
        self._multi_panel.setVisible(False)
        if hasattr(self, "_multi_seed_lbl"):
            self._multi_seed_lbl.setVisible(False)
        self._multi_panel.setStyleSheet(
            f"QFrame{{background:rgba(124,107,255,0.07);"
            f"border:1px solid {C['accent_dim']};border-radius:10px;}}"
        )
        _mp_lay = QVBoxLayout(self._multi_panel)
        _mp_lay.setContentsMargins(20, 18, 20, 18)
        _mp_lay.setSpacing(10)
        _mp_header = QHBoxLayout()
        _mp_icon = QLabel("📋")
        _mp_icon.setFixedSize(32, 32)
        _mp_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        _mp_icon.setStyleSheet("font-size:18px;background:transparent;border:none;")
        self._multi_count_lbl = QLabel("0 plans sélectionnés")
        self._multi_count_lbl.setStyleSheet(
            f"color:{C['accent']};font-size:14px;font-weight:700;"
            f"background:transparent;border:none;"
        )
        _mp_header.addWidget(_mp_icon)
        _mp_header.addWidget(self._multi_count_lbl)
        _mp_header.addStretch()
        _mp_lay.addLayout(_mp_header)
        _mp_body1 = QLabel("Vous allez générer plusieurs plans en file d'attente.")
        _mp_body1.setWordWrap(True)
        _mp_body1.setStyleSheet(
            f"color:{C['text_secondary']};font-size:11px;background:transparent;border:none;"
        )
        _mp_lay.addWidget(_mp_body1)
        _mp_body2 = QLabel(
            "Chaque plan possède ses propres paramètres prédéfinis "
            "(prompt, focale, durée, casting…). "
            "Vous ne pouvez pas modifier les paramètres individuellement "
            "lors d'une sélection multiple."
        )
        _mp_body2.setWordWrap(True)
        _mp_body2.setStyleSheet(
            f"color:{C['text_dim']};font-size:10px;font-family:'Consolas',monospace;"
            f"background:transparent;border:none;"
        )
        _mp_lay.addWidget(_mp_body2)

        self._multi_seed_lbl = QLabel("")
        self._multi_seed_lbl.setWordWrap(True)
        self._multi_seed_lbl.setVisible(False)
        self._multi_seed_lbl.setStyleSheet(
            f"color:{C['accent']};font-size:10px;font-weight:700;"
            f"font-family:'Consolas',monospace;background:transparent;border:none;"
        )
        _mp_lay.addWidget(self._multi_seed_lbl)
        lay.addWidget(self._multi_panel)

        # ── Zone d'édition (masquée lors d'une sélection multiple) ───────────
        self._edit_zone = QWidget()
        self._edit_zone.setStyleSheet("background:transparent;")
        _ez_lay = QVBoxLayout(self._edit_zone)
        _ez_lay.setContentsMargins(0, 0, 0, 0)
        _ez_lay.setSpacing(16)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background:{C['border']};")
        _ez_lay.addWidget(sep)

        # ── Continuity / Raccord ──────────────────────────────────────────────
        # Encart « Raccord automatique » RETIRÉ de l'UI Cinéma (il injectait le
        # raccord dans le prompt et dégradait le découpage). On GARDE l'objet, non
        # affiché, pour ses données I2V (dernière frame du plan précédent) utilisées
        # par RENDU & AUDIO → « Raccord automatique ». Le raccord ne va donc plus
        # jamais dans le texte du prompt ; il reste cochable dans RENDU & AUDIO.
        self._continuity_bar = _ContinuityBar()
        self._continuity_bar.setVisible(False)

        # ── Éléments récurrents (casting · accessoires · véhicules) — repliable
        #    comme dans Live (replié par défaut : gagne de la place) ───────────
        self._casting = CastingSelector()
        self._casting.context_changed.connect(self._on_context_changed)
        self._casting.setVisible(False)
        self._btn_casting_toggle = QPushButton(
            "▸  Éléments récurrents  ·  casting · accessoires · véhicules")
        self._btn_casting_toggle.setCheckable(True)
        self._btn_casting_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_casting_toggle.setStyleSheet(
            f"QPushButton{{background:transparent;color:{C['accent']};"
            f"border:none;text-align:left;font-size:12px;font-weight:800;"
            f"letter-spacing:0.5px;padding:4px 2px;}}"
            f"QPushButton:hover{{color:{C['text_primary']};}}")

        def _toggle_casting(checked):
            self._casting.setVisible(checked)
            self._btn_casting_toggle.setText(
                ("▾  " if checked else "▸  ")
                + "Éléments récurrents  ·  casting · accessoires · véhicules")
        self._btn_casting_toggle.toggled.connect(_toggle_casting)
        _ez_lay.addWidget(self._btn_casting_toggle)
        _ez_lay.addWidget(self._casting)

        sep2 = QFrame()
        sep2.setFixedHeight(1)
        sep2.setStyleSheet(f"background:{C['border']};")
        _ez_lay.addWidget(sep2)

        # ── Camera & Optics picker ────────────────────────────────────────────
        self._camera_picker = _CameraOpticsPicker()
        self._camera_picker._cb_focal.currentIndexChanged.connect(self._update_injection_banner)
        _ez_lay.addWidget(self._camera_picker)

        # ── Prompt ────────────────────────────────────────────────────────────
        _ez_lay.addWidget(section_label("Prompt"))

        # Recomposer à la demande + case « automatique » MÉMORISÉE (demande
        # Matthieu 2026-10-04 : « quand je sélectionne un plan, il me fait
        # automatiquement une réécriture »). Décoché : un final déjà composé
        # (stocké ou en cache) s'affiche quand même, sans nouvel appel IA.
        from ui.compose_controls import ComposeControls
        self._compose_ctl = ComposeControls("studio_auto_compose")
        self._compose_ctl.recompose_requested.connect(self._recompose_now)
        self._compose_ctl.auto_changed.connect(self._on_auto_compose_changed)
        _ez_lay.addWidget(self._compose_ctl)

        # ── Ref mode badge (teal) — visible quand Seedance passera en mode Référence.
        #    Créé ici, mais AJOUTÉ AU LAYOUT plus bas, sous « Éléments injectés » et
        #    juste au-dessus des vignettes qu'il décrit (demande Matthieu 2026-07-25) :
        #    l'annonce « 2 images envoyées » et les images elles-mêmes se lisent
        #    ensemble, au lieu d'être séparées par tout l'encart de prompt.
        self._ref_mode_banner = QFrame()
        self._ref_mode_banner.setStyleSheet(
            f"QFrame{{background:rgba(78,205,196,0.09);"
            f"border:1px solid rgba(78,205,196,0.32);border-radius:6px;}}"
        )
        _rm_lay = QHBoxLayout(self._ref_mode_banner)
        _rm_lay.setContentsMargins(10, 6, 10, 6)
        _rm_lay.setSpacing(0)
        self._ref_mode_lbl = QLabel("")
        self._ref_mode_lbl.setWordWrap(True)
        self._ref_mode_lbl.setStyleSheet(
            f"color:{C['accent']};font-size:9px;font-weight:700;"
            f"font-family:'Consolas',monospace;background:transparent;border:none;"
        )
        _rm_lay.addWidget(self._ref_mode_lbl, 1)
        self._ref_mode_banner.setVisible(False)

        # ── Barre d'activité IA (au-dessus de l'encart) ───────────────────────
        # Une intervention IA sur le prompt (composition, traduction) prend
        # plusieurs secondes pendant lesquelles rien ne bougeait à l'écran
        # (demande Matthieu 2026-07-25).
        self._ai_busy_bar = QProgressBar()
        self._ai_busy_bar.setRange(0, 0)          # indéterminée
        self._ai_busy_bar.setFixedHeight(3)
        self._ai_busy_bar.setTextVisible(False)
        self._ai_busy_bar.setVisible(False)
        self._ai_busy_bar.setStyleSheet(
            f"QProgressBar{{background:{C['bg3']};border:none;border-radius:2px;}}"
            f"QProgressBar::chunk{{background:{C['accent']};border-radius:2px;}}"
        )
        _ez_lay.addWidget(self._ai_busy_bar)
        self._ai_busy_lbl = QLabel("")
        self._ai_busy_lbl.setVisible(False)
        self._ai_busy_lbl.setStyleSheet(
            f"color:{C['accent']};font-size:9px;font-style:italic;"
            f"background:transparent;border:none;"
        )
        _ez_lay.addWidget(self._ai_busy_lbl)

        prompt_frame, self.prompt_ta, self._btn_enhance, self._enhance_auto_cb = prompt_block(
            "Décris ta scène... ex: plan cinématique d'une forêt brumeuse au lever du soleil"
        )
        self._btn_enhance.clicked.connect(self._on_enhance)
        self.prompt_ta.textChanged.connect(self._on_prompt_text_changed)
        _ez_lay.addWidget(prompt_frame)

        # ── Prompt preview (« Éléments injectés ») ────────────────────────────
        self._prompt_preview = self._build_prompt_preview()
        _ez_lay.addWidget(self._prompt_preview)

        # Bandeau « MODE RÉFÉRENCE ACTIF » : sous le bloc, juste avant les vignettes.
        _ez_lay.addWidget(self._ref_mode_banner)

        # ── Vignettes des images de référence — SOUS le bloc « Éléments
        #    injectés » (demande Matthieu 2026-07-25) : toutes celles réellement
        #    envoyées, pas seulement les portraits du casting.
        self._thumb_strip = _ThumbnailStrip()
        self._thumb_strip.setVisible(False)
        _ez_lay.addWidget(self._thumb_strip)

        # ── Rendu & Audio (toujours visible, y compris en multi-sélection) ───
        self._options_container = QFrame()
        self._options_container.setStyleSheet(
            f"QFrame#options_container{{background:{C['bg2']};border:1px solid {C['border']};"
            f"border-radius:8px;padding:0px;}}"
        )
        self._options_container.setObjectName("options_container")
        _raccords_lay = QVBoxLayout(self._options_container)
        _raccords_lay.setContentsMargins(0, 0, 0, 0)
        _raccords_lay.setSpacing(1)

        # En-tête repliable (menu déroulant) — beaucoup d'options sous RENDU & AUDIO.
        self._raccords_open = False  # replié par défaut
        self._raccords_toggle_btn = QPushButton("▶  RENDU && AUDIO")
        self._raccords_toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._raccords_toggle_btn.setStyleSheet(
            f"QPushButton{{background:transparent;color:{C['accent']};border:none;"
            f"text-align:left;font-size:9px;letter-spacing:2px;"
            f"font-family:'Consolas',monospace;font-weight:700;padding:8px 14px 6px 14px;}}"
            f"QPushButton:hover{{color:{C['accent_dim']};}}"
        )
        _raccords_lay.addWidget(self._raccords_toggle_btn)

        # Corps repliable : toutes les options vivent dedans.
        self._raccords_body = QWidget()
        self._raccords_body.setStyleSheet("background:transparent;border:none;")
        _body_lay = QVBoxLayout(self._raccords_body)
        _body_lay.setContentsMargins(0, 0, 0, 0)
        _body_lay.setSpacing(1)
        self._raccords_body.setVisible(False)
        _raccords_lay.addWidget(self._raccords_body)

        def _toggle_raccords(*_a):
            self._raccords_open = not self._raccords_open
            self._raccords_body.setVisible(self._raccords_open)
            self._raccords_toggle_btn.setText(
                ("▼" if self._raccords_open else "▶") + "  RENDU && AUDIO")
        self._raccords_toggle_btn.clicked.connect(_toggle_raccords)

        # À partir d'ici, toutes les options s'ajoutent dans le CORPS repliable.
        _raccords_lay = _body_lay
        # ADN visuel en PREMIÈRE position de RENDU & AUDIO (2026-07-23).
        _raccords_lay.insertLayout(0, self._t2v_adn_row)
        _raccords_lay.insertWidget(1, self._seed_status_lbl)

        def _raccord_toggle(title, subtitle, checked):
            w = QFrame()
            w.setStyleSheet(
                f"QFrame{{background:transparent;border:none;border-top:1px solid {C['border']};"
                f"border-radius:0px;padding:4px;}}"
                f"QCheckBox{{color:{C['text_secondary']};background:transparent;border:none;}}"
                f"QCheckBox::indicator{{width:16px;height:16px;"
                f"border:1px solid {C['border_bright']};border-radius:4px;background:{C['bg3']};}}"
                f"QCheckBox::indicator:checked{{background:{C['accent']};border-color:{C['accent']};}}"
                f"QCheckBox::indicator:unchecked:hover{{border-color:{C['accent_dim']};}}"
            )
            lay = QHBoxLayout(w)
            lay.setContentsMargins(14, 8, 14, 8)
            col = QVBoxLayout()
            col.setSpacing(2)
            t = QLabel(title)
            t.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;font-weight:600;border:none;")
            col.addWidget(t)
            if subtitle:
                s = QLabel(subtitle)
                s.setStyleSheet(
                    f"color:{C['text_dim']};font-size:10px;font-family:'Consolas',monospace;border:none;"
                )
                col.addWidget(s)
            cb = QCheckBox()
            cb.setChecked(checked)
            lay.addLayout(col)
            lay.addStretch()
            lay.addWidget(cb)
            return w, cb

        self._audio_toggle_row, _audio_cb_inner = _raccord_toggle(
            "Audio natif", "Seedance génère le son ambiant et les effets sonores du clip", True
        )
        self._audio_cb = _audio_cb_inner
        _raccords_lay.addWidget(self._audio_toggle_row)

        self._music_toggle_row, _music_cb_inner = _raccord_toggle(
            "Musique générée", "Coché → piste musicale présente · Décoché → « no background music » injecté", False
        )
        self._music_cb = _music_cb_inner
        self._music_cb.stateChanged.connect(self._update_injection_banner)
        self._music_cb.stateChanged.connect(self._refresh_prompt_preview)
        _raccords_lay.addWidget(self._music_toggle_row)

        self._subtitle_toggle_row, _subtitle_cb_inner = _raccord_toggle(
            "Sous-titres", "Coché → sous-titres incrustés · Décoché → « no subtitles » injecté", False
        )
        self._subtitle_cb = _subtitle_cb_inner
        self._subtitle_cb.stateChanged.connect(self._refresh_prompt_preview)
        _raccords_lay.addWidget(self._subtitle_toggle_row)

        self._film_anchor_toggle_row, _film_anchor_cb_inner = _raccord_toggle(
            "Prise de vue réelle",
            "Ancre le rendu dans le filmage réel — ARRI 35mm, grain argentique, peau naturelle, no CGI, no 3D  ·  Automatiquement ignoré si le style 'Film réaliste' ou 'Photoréaliste' est actif (déjà inclus)",
            False,
        )
        self._film_anchor_cb = _film_anchor_cb_inner
        self._film_anchor_cb.stateChanged.connect(self._refresh_prompt_preview)
        _raccords_lay.addWidget(self._film_anchor_toggle_row)

        self._raccord_auto_toggle_row, _raccord_auto_cb_inner = _raccord_toggle(
            "Raccord automatique",
            "Utilise la dernière frame du plan précédent comme point de départ (I2V) — enchaîne les plans comme un Extend",
            False,
        )
        self._raccord_auto_cb = _raccord_auto_cb_inner
        _raccords_lay.addWidget(self._raccord_auto_toggle_row)

        # ── Ce que Seedance doit faire de l'image du décor ────────────────────
        # Demande Matthieu 2026-07-31 : « il utilise l'image de référence telle
        # quelle, comme un tableau fixe, il ne se balade pas à l'intérieur. Si
        # mon personnage est à gauche du cadre et que je fais un plan serré sur
        # lui, je m'attends à voir autre chose que le plan d'ensemble. »
        # Trois intentions distinctes, qu'aucune case à cocher ne pouvait dire.
        # Mise en page alignée sur les autres lignes de RENDU & AUDIO (demande
        # Matthieu 2026-07-31) : titre à GAUCHE, contrôle à DROITE, description
        # en dessous sur toute la largeur. Un réglage posé pleine largeur sous
        # son titre cassait la lecture en colonne de la section.
        self._decor_ref_row = QFrame()
        self._decor_ref_row.setStyleSheet(
            f"QFrame{{background:transparent;border:none;"
            f"border-top:1px solid {C['border']};border-radius:0px;padding:4px;}}")
        _dr_lay = QVBoxLayout(self._decor_ref_row)
        _dr_lay.setContentsMargins(14, 8, 14, 8)
        _dr_lay.setSpacing(4)
        _dr_head = QHBoxLayout()
        _dr_head.setContentsMargins(0, 0, 0, 0)
        _dr_head.setSpacing(8)
        _dr_t = QLabel(translate("Image du décor"))
        _dr_t.setStyleSheet(
            f"color:{C['text_secondary']};font-size:12px;font-weight:600;border:none;")
        _dr_head.addWidget(_dr_t)
        _dr_head.addStretch()
        self._decor_ref_combo = QComboBox()
        self._decor_ref_combo.addItem(
            translate("Lieu — la caméra s'y déplace selon l'axe et la valeur du plan"),
            "lieu")
        self._decor_ref_combo.addItem(
            translate("Identique — l'image EST le cadrage, seule l'action bouge"),
            "identique")
        self._decor_ref_combo.addItem(
            translate("Inspiration — ambiance et palette seulement, espace libre"),
            "inspiration")
        self._decor_ref_combo.setFixedHeight(28)
        self._decor_ref_combo.setMinimumWidth(330)
        # Flèche à GAUCHE (demande Matthieu) — le texte des options est long, la
        # flèche collée à droite se retrouvait loin du libellé qu'elle ouvre.
        self._decor_ref_combo.setStyleSheet(
            f"QComboBox{{background:{C['bg3']};border:1px solid {C['border']};"
            f"border-radius:6px;color:{C['text_primary']};font-size:11px;"
            f"padding:0 8px 0 24px;}}"
            f"QComboBox:focus{{border-color:{C['accent']};}}"
            f"QComboBox::drop-down{{border:none;width:18px;"
            f"subcontrol-origin:padding;subcontrol-position:left center;}}"
            f"QComboBox QAbstractItemView{{background:{C['bg3']};"
            f"border:1px solid {C['border_bright']};color:{C['text_primary']};"
            f"selection-background-color:{C['accent_dim']};}}")
        self._decor_ref_combo.setToolTip(translate(
            "Ce que le moteur doit faire de l'image de la fiche décor.\n"
            "« Lieu » : elle dit OÙ se passe la scène, le cadrage vient du plan.\n"
            "« Identique » : elle dit AUSSI comment c'est cadré.\n"
            "« Inspiration » : elle ne donne que l'ambiance."))
        _dr_head.addWidget(self._decor_ref_combo)
        _dr_lay.addLayout(_dr_head)
        _dr_desc = QLabel(translate(
            "Ce que le moteur fait de l'image de la fiche décor : le lieu où se "
            "passe la scène, le cadrage exact du plan, ou une simple ambiance."))
        _dr_desc.setWordWrap(True)
        _dr_desc.setStyleSheet(
            f"color:{C['text_dim']};font-size:10px;font-family:'Consolas',monospace;"
            f"border:none;background:transparent;")
        _dr_lay.addWidget(_dr_desc)
        _raccords_lay.addWidget(self._decor_ref_row)

        self._dyn_cam_toggle_row = toggle_row(
            "Caméra dynamique",
            "Changement d'angle toutes les 2 secondes",
            False,
        )
        self._dyn_cam_cb = self._dyn_cam_toggle_row.findChild(QCheckBox)
        self._dyn_cam_cb.stateChanged.connect(self._refresh_prompt_preview)
        # (caché quand un plan est actif — voir plus bas). ⚠ Pas de
        # setVisible(True) AVANT l'ajout à la mise en page : la rangée, encore
        # sans parent, devenait une fenêtre de premier niveau le temps de la
        # construction (mesuré le 23/09/2026).
        _raccords_lay.addWidget(self._dyn_cam_toggle_row)  # → RENDU & AUDIO, après Raccord automatique

        self._decor_sync_toggle_row, _decor_sync_cb_inner = _raccord_toggle(
            "Synchroniser le décor (même axe)",
            "Réutilise le décor d'un plan déjà généré dans le même axe : on extrait le "
            "fond du clip (personnage retiré par IA) comme référence — décor identique "
            "d'un champ/contrechamp à l'autre",
            False,
        )
        self._decor_sync_cb = _decor_sync_cb_inner
        _raccords_lay.addWidget(self._decor_sync_toggle_row)

        # Vidéo exportée de la vue 3D en référence vidéo (Matthieu 30/10/2026 :
        # « une option à cocher dans RENDU & AUDIO, décochée par défaut »). Les
        # secondes de la vidéo de référence sont facturées en plus : jamais d'office.
        self._previs_toggle_row, self._previs_cb = _raccord_toggle(
            "Prévisualisation de la vue 3D",
            "Envoie à Seedance la vidéo exportée du plan (onglet 3D, menu Action) comme "
            "vidéo de référence : il en suit la caméra, le cadre et la place des "
            "personnages. Ses secondes sont facturées en plus du plan.",
            False,
        )
        _raccords_lay.addWidget(self._previs_toggle_row)

        # Se référer au mood — envoie le mood validé du plan comme image de référence
        # Seedance (rôle « mood ») pour une cohésion exacte avec le mood (composition,
        # cadrage, lumière, couleurs). Comme côté Live, mais ici en référence d'image.
        self._mood_ref_toggle_row, _mood_ref_cb_inner = _raccord_toggle(
            "Se référer au mood",
            "Envoie le mood validé du plan comme image de référence → cohésion exacte "
            "(composition, cadrage, lumière, couleurs) avec le mood. Sans effet si le "
            "plan n'a pas de mood.",
            False,
        )
        self._mood_ref_cb = _mood_ref_cb_inner
        self._mood_ref_cb.stateChanged.connect(self._refresh_prompt_preview)
        _raccords_lay.addWidget(self._mood_ref_toggle_row)

        # Enchaîner les moods (image de début → fin) — plan i : mood du plan en image
        # de début, mood du plan SUIVANT (file batch) en image de fin → transitions
        # fluides. N'agit QUE sur les moteurs gérant l'image de fin (end-frame).
        self._mood_chain_toggle_row, _mood_chain_cb_inner = _raccord_toggle(
            "Enchaîner les moods (image de début → fin)",
            "Plan i : le mood du plan en image de début, le mood du plan SUIVANT en "
            "image de fin → transitions fluides entre plans. ⚠ Fonctionne uniquement "
            "avec les moteurs gérant l'image de fin (Seedance 2.0 / 1.5 Pro, Kling v3 Pro).",
            False,
        )
        self._mood_chain_cb = _mood_chain_cb_inner
        _raccords_lay.addWidget(self._mood_chain_toggle_row)

        # Synchronisation labiale (lip-sync) — post-traitement APRÈS génération :
        # recale les lèvres sur une voix (doublage/TTS auto depuis le dialogue, ou
        # un audio attaché au plan). Payant (par minute).
        # Titre + case (SANS sous-titre — la description vient APRÈS le moteur).
        self._lipsync_toggle_row, _lipsync_cb_inner = _raccord_toggle(
            "Resynchroniser les lèvres (lip-sync)", "", False,
        )
        self._lipsync_cb = _lipsync_cb_inner
        _raccords_lay.addWidget(self._lipsync_toggle_row)

        # Moteur lip-sync (défaut Sync 2 Pro) — REMONTÉ sur la ligne du titre,
        # à droite, comme « Image du décor » (demande Matthieu 2026-07-31). Le
        # libellé « Moteur lip-sync » est retiré : la ligne s'appelle déjà
        # « Resynchroniser les lèvres », le nom du moteur se lit dans le menu.
        from api.lipsync import (LIPSYNC_ENGINES as _LSE, LIPSYNC_ENGINE_ORDER as _LSO,
                                 get_lipsync_engine as _get_ls)
        self._lipsync_engine_combo = QComboBox()
        self._lipsync_engine_combo.setFixedHeight(28)
        self._lipsync_engine_combo.setMinimumWidth(210)
        self._lipsync_engine_combo.setStyleSheet(
            f"QComboBox{{background:{C['bg2']};border:1px solid {C['border']};"
            f"border-radius:6px;color:{C['text_primary']};font-size:11px;"
            f"padding:0 8px 0 24px;}}"
            f"QComboBox::drop-down{{border:none;width:20px;"
            f"subcontrol-origin:padding;subcontrol-position:left center;}}"
            f"QComboBox QAbstractItemView{{background:{C['bg3']};"
            f"border:1px solid {C['border_bright']};color:{C['text_primary']};"
            f"selection-background-color:{C['accent_dim']};}}"
        )
        for _k in _LSO:
            _e = _LSE[_k]
            self._lipsync_engine_combo.addItem(f"{_e['name']} · {_e['price']}", _k)
        _cur_ls = _get_ls()
        for _i in range(self._lipsync_engine_combo.count()):
            if self._lipsync_engine_combo.itemData(_i) == _cur_ls:
                self._lipsync_engine_combo.setCurrentIndex(_i)
                break

        def _save_ls_engine(*_a):
            from core.config import load_config, save_config
            _c = load_config()
            _c["lipsync_engine"] = self._lipsync_engine_combo.currentData() or "sync2pro"
            save_config(_c)
        self._lipsync_engine_combo.currentIndexChanged.connect(_save_ls_engine)
        # Inséré dans la ligne du titre, JUSTE AVANT la case à cocher (dernier
        # widget du layout) — même position que les contrôles des autres lignes.
        _ls_head = self._lipsync_toggle_row.layout()
        _ls_head.insertWidget(max(0, _ls_head.count() - 1), self._lipsync_engine_combo)

        # Description du lip-sync — APRÈS le moteur, alignée à 14 (comme le moteur).
        _ls_desc_wrap = QWidget()
        _ls_desc_wrap.setStyleSheet("background:transparent;border:none;")
        _ls_desc_lay = QHBoxLayout(_ls_desc_wrap)
        _ls_desc_lay.setContentsMargins(14, 0, 14, 8)
        _ls_desc = QLabel(
            "Après génération, recale les lèvres sur une voix : doublage/TTS auto depuis "
            "le dialogue du plan, ou un audio attaché. Post-traitement payant (par minute).")
        _ls_desc.setWordWrap(True)
        _ls_desc.setStyleSheet(
            f"color:{C['text_dim']};font-size:10px;font-family:'Consolas',monospace;"
            f"border:none;background:transparent;")
        _ls_desc_lay.addWidget(_ls_desc)
        _raccords_lay.addWidget(_ls_desc_wrap)

        lay.addWidget(self._edit_zone)

        # ── Rendu & Audio (toujours visible, y compris multi-sélection) ───────
        lay.addWidget(self._options_container)

        # ── Contrôles créatifs ────────────────────────────────────────────────
        self._creative = _CreativeControlPanel()
        lay.addWidget(self._creative)

        # ── Paramètres de génération (toujours visibles, y compris en multi-sélection) ──
        grid = QGridLayout()
        grid.setSpacing(12)
        # Moteurs ouverts à TOUS ceux compatibles avec le workflow storyboard —
        # les t2v purs (Veo, Sora) sont écartés. use_keyframes=False : le Cinéma
        # n'envoie JAMAIS de keyframes de moods (mécanisme Live/Mapping), les
        # libellés n'affichent donc que raccord i2v + réfs. Seedance 2.0 marqué
        # « recommandé » — les autres moteurs ne donnent pas encore d'aussi
        # bons résultats sur ce workflow.
        from core.engine_caps import sequence_engines
        # Le DISTRIBUTEUR choisit les moteurs proposés (demande Matthieu
        # 30/11/2026, core/studio_distribution) : PiAPI ne montre que ce que
        # PiAPI vend, AIODOS ses propres modèles, ComfyUI les gabarits de ce PC.
        from core import studio_distribution as _sd
        self._engine_dist = _sd.current()
        self.cb_model = combo(self._engines_for_dist(self._engine_dist) or sequence_engines(_ENGINES, use_keyframes=False,
                                               recommended=("seedance-2.0",)))
        self.cb_model.currentIndexChanged.connect(self._on_engine_changed)
        self.cb_ratio = combo(["16:9 — Paysage", "9:16 — Portrait", "4:3", "3:4"])
        # Résolutions initiales pour Seedance 2.0 (moteur par défaut)
        _default_key = self.cb_model.currentData() or "seedance-2.0"
        _default_res = _ENGINE_RESOLUTIONS.get(_default_key, ["1080p", "720p", "480p"])
        self.cb_res = combo(_default_res)
        # Défaut par moteur (ex. Seedance = 720p) même si un autre item est en tête.
        _def_res = _ENGINE_DEFAULT_RES.get(_default_key)
        if _def_res:
            _di = self.cb_res.findData(_def_res)
            if _di >= 0:
                self.cb_res.setCurrentIndex(_di)
        # Distributeur — au même endroit que le moteur de génération (demande
        # Matthieu 2026-10-04) : prix du plan chez chacun, choix écrit dans la
        # config, options impossibles chez lui grisées (_apply_distrib_constraints).
        from ui.distrib_picker import DistributorPicker
        self._distrib = DistributorPicker()
        self._distrib.changed.connect(self._on_distrib_changed)
        self._distrib_probe = None
        self._distrib_images: dict | None = None
        self._distrib_forced: dict = {}

        for (row, col), lbl, widget in [
            ((0, 0), "Distributeur", self._distrib),
            ((0, 1), "Moteur de génération", self.cb_model),
            ((1, 0), "Résolution", self.cb_res),
            ((1, 1), "Ratio",      self.cb_ratio),
        ]:
            g = QWidget()
            l = QVBoxLayout(g)
            l.setContentsMargins(0, 0, 0, 0)
            l.setSpacing(6)
            l.addWidget(section_label(lbl))
            l.addWidget(widget)
            grid.addWidget(g, row, col)
        lay.addLayout(grid)
        lay.addWidget(self._distrib.hint)

        # ── Module externe du moteur (ComfyUI, H3 local) : bandeau non bloquant
        # dès la sélection — « pas installé — PANDORA peut l'installer » ─────
        from ui.external_banner import ExternalBanner
        self._external_banner = ExternalBanner()
        lay.addWidget(self._external_banner)

        # ── Banner compatibilité références (moteurs texte-seul) ───────────────
        self._ref_compat_banner = QLabel(
            "⚠  Ce moteur ne supporte pas les images de référence nativement. "
            "Vos personnages, décors et accessoires seront convertis en mots-clés de style "
            "via Claude Vision et ajoutés au prompt texte."
        )
        self._ref_compat_banner.setWordWrap(True)
        self._ref_compat_banner.setStyleSheet(
            "background:rgba(255,79,106,0.12);"
            f"color:{C['red']};"
            "border:1px solid rgba(255,79,106,0.45);"
            "border-radius:6px;padding:8px 12px;font-size:11px;font-weight:600;"
        )
        self._ref_compat_banner.setVisible(False)
        lay.addWidget(self._ref_compat_banner)

        self._davinci_bar = _DaVinciBar()

        # ── GCS warning (shown after failed uploads) ───────────────────────────
        self._gcs_warning = _GCSWarningBar()
        lay.addWidget(self._gcs_warning)

        self.progress = ProgressBlock()
        lay.addWidget(self.progress)

        self.btn_generate = QPushButton("▶▶  Lancer la file d'attente")
        self.btn_generate.setMinimumHeight(46)
        # Vérification du solde fal.ai retirée : on lance directement la file.
        self.btn_generate.clicked.connect(self.start_generation)
        self._billing_worker = None
        self._balance_lbl = QLabel("")
        self._balance_lbl.setStyleSheet(
            f"color:{C['text_dim']};font-size:9px;"
            f"font-family:'Consolas',monospace;background:transparent;"
        )

        _rep_lbl = QLabel("×")
        _rep_lbl.setFixedWidth(14)
        _rep_lbl.setStyleSheet(f"color:{C['text_dim']};font-size:13px;background:transparent;")
        self._spinbox_repeat = QSpinBox()
        self._spinbox_repeat.setRange(1, 10)
        self._spinbox_repeat.setValue(1)
        self._spinbox_repeat.setFixedSize(54, 46)
        self._spinbox_repeat.setToolTip(
            "Nombre de générations (1–10)\n"
            "En mode multi-plan, répète chaque plan N fois."
        )
        self._spinbox_repeat.setStyleSheet(f"""
            QSpinBox{{background:{C['bg3']};border:1px solid {C['border']};
            border-radius:8px;color:{C['text_primary']};font-size:13px;font-weight:700;
            padding:0 4px;}}
            QSpinBox::up-button,QSpinBox::down-button{{width:16px;border:none;
            background:{C['bg3']};border-radius:3px;}}
        """)

        self.btn_cancel = QPushButton("Annuler")
        self.btn_cancel.setVisible(False)
        self.btn_cancel.setFixedWidth(100)
        self.btn_cancel.setStyleSheet(f"""
            QPushButton{{background:{C['bg3']};color:{C['text_secondary']};
            border:1px solid {C['border']};border-radius:8px;font-size:12px;
            font-weight:700;padding:13px;}}
            QPushButton:hover{{background:{C['border']};color:{C['text_primary']};}}
        """)
        self.btn_cancel.clicked.connect(self.cancel_generation)

        self._import_cb = QCheckBox("Import auto dans DaVinci Media Pool après génération")
        _dv_ok = resolve.is_connected()
        self._import_cb.setChecked(_dv_ok)
        self._import_cb.setEnabled(_dv_ok)
        self._import_cb.setToolTip(
            "" if _dv_ok
            else translate("Lancez le pont dans DaVinci Resolve (Espace de travail → Scripts "
                           "→ seedance_bridge), puis connectez-vous pour activer cette option")
        )
        self._import_cb.setStyleSheet(f"color:{C['text_secondary']};font-size:11px;")
        lay.addWidget(self._import_cb)

        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(0, 0, 0, 0)
        btn_row.setSpacing(8)
        # Spacer symétrique du bloc « × N » (14 + 8 + 54) : le TEXTE du bouton
        # reste centré avec le logo PANDORA (retour 2026-06-13)
        _sym_spacer = QWidget()
        _sym_spacer.setFixedWidth(76)
        _sym_spacer.setStyleSheet("background:transparent;")
        btn_row.addWidget(_sym_spacer)
        btn_row.addWidget(self.btn_generate, 1)
        btn_row.addWidget(_rep_lbl)
        btn_row.addWidget(self._spinbox_repeat)
        btn_row.addWidget(self.btn_cancel)
        lay.addLayout(btn_row)

        balance_row = QHBoxLayout()
        balance_row.setContentsMargins(0, 0, 0, 0)
        balance_row.addStretch()
        balance_row.addWidget(self._balance_lbl)
        lay.addLayout(balance_row)

        # ── Ouvrir le dossier des vidéos — pleine largeur, style « ghost »
        #    uniforme (comme Live) ; la barre DaVinci passe DESSOUS ────────────
        self._btn_open_folder = QPushButton(translate("Ouvrir le dossier des vidéos"))
        self._btn_open_folder.setFixedHeight(30)
        self._btn_open_folder.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_open_folder.setStyleSheet(
            f"QPushButton{{background:transparent;color:{C['text_secondary']};"
            f"border:1px solid {C['border']};border-radius:7px;"
            f"font-size:11px;font-weight:700;padding:0 14px;}}"
            f"QPushButton:hover{{background:{C['bg3']};color:{C['text_primary']};"
            f"border-color:{C['border_bright']};}}"
            f"QPushButton:pressed{{background:{C['bg3']};}}"
        )
        self._btn_open_folder.clicked.connect(self._open_output_folder)
        lay.addWidget(self._btn_open_folder)

        # « DaVinci Resolve Studio connecté » SOUS le bouton (retour 2026-06-13)
        lay.addWidget(self._davinci_bar)
        self._davinci_bar.connection_changed.connect(self._on_davinci_connection_changed)

        # ── Source de l'ESTIMATION DE PRIX ────────────────────────────────────
        # Le bandeau d'estimation n'est PLUS affiché DANS l'onglet (doublon retiré
        # 2026-07-20) : seul le footer fixe de SeedanceWidget l'affiche, alimenté par
        # le signal price_estimate_changed. On GARDE `_price_lbl` (référencé, non
        # ajouté au layout) comme simple porteur du texte émis.
        price_frame = QFrame()
        price_h = QHBoxLayout(price_frame)
        price_h.setContentsMargins(0, 0, 0, 0)
        self._price_lbl = QLabel("")
        self._price_lbl.setWordWrap(True)
        price_h.addWidget(self._price_lbl, 1)
        self._price_frame = price_frame   # anti-GC (parent de _price_lbl) — NON affiché
        for _sig in (
            getattr(self, "cb_model", None), getattr(self, "cb_res", None),
            getattr(self, "cb_dur", None),
        ):
            try:
                if _sig is not None:
                    _sig.currentIndexChanged.connect(self._refresh_price_estimate)
            except Exception:
                pass
        # Le menu Distributeur affiche le prix du plan COURANT : il suit la
        # résolution et la durée (le moteur passe déjà par _on_engine_changed).
        for _sig in (getattr(self, "cb_res", None), getattr(self, "cb_dur", None)):
            try:
                if _sig is not None:
                    _sig.currentIndexChanged.connect(self._refresh_distrib)
            except Exception:
                pass
        # Premier remplissage : le menu Résolution vient d'être construit depuis
        # la table fal — il doit déjà suivre le distributeur choisi.
        self._on_distrib_changed()
        try:
            self._storyboard.shots_selected.connect(lambda *_: self._refresh_price_estimate())
            self._storyboard.shot_selected.connect(lambda *_: self._refresh_price_estimate())
        except Exception:
            pass
        self._refresh_price_estimate()

        lay.addStretch()

        self._refresh_style_badge()
        # Moteur visé par le projet (tous les widgets existent désormais).
        self._apply_target_engine()

    # ── Storyboard + context handlers ─────────────────────────────────────────

    def _on_shot_selected(self, shot: dict):
        try:
            self._on_shot_selected_impl(shot)
        except Exception as exc:
            import traceback
            print(f"[T2V] _on_shot_selected error: {exc}\n{traceback.format_exc()}", flush=True)

    def _on_shot_selected_impl(self, shot: dict):
        # Reset multi-select UI
        self._multi_panel.setVisible(False)
        if hasattr(self, "_multi_seed_lbl"):
            self._multi_seed_lbl.setVisible(False)
        self._edit_zone.setVisible(True)
        self._camera_picker._cb_focal.setEnabled(True)
        # Retire le placeholder "— s" inséré lors de la multi-sélection
        self.cb_dur.blockSignals(True)
        if self.cb_dur.itemText(0) == "— s":
            self.cb_dur.removeItem(0)
        self.cb_dur.blockSignals(False)
        if not self._is_batch_mode:
            self.btn_generate.setText("▶▶  Lancer la file d'attente")

        if not shot:
            self._active_shot_title = ""
            self._active_shot = None
            self._active_shot_apercus = []
            self._camera_picker.set_focal_from_shot("")
            self._casting.set_active_shot({})
            self._continuity_bar.update_shot({}, [])
            self.cb_dur.setEnabled(True)
            self.cb_dur.setToolTip("")
            if hasattr(self, "_dur_lock_lbl"):
                self._dur_lock_lbl.setText("")
            self._shot_desc_lbl.setVisible(False)
            self._shot_desc_lbl.setText("")
            if hasattr(self, "_dyn_cam_toggle_row"):
                self._dyn_cam_toggle_row.setVisible(True)
            self._update_injection_banner()
            self._refresh_prompt_preview()
            return

        # Hide dynamic camera option when a storyboard shot is active
        if hasattr(self, "_dyn_cam_toggle_row"):
            self._dyn_cam_toggle_row.setVisible(False)
            if self._dyn_cam_cb:
                self._dyn_cam_cb.setChecked(False)

        # Show shot description below the storyboard strip
        _desc = (shot.get("description") or shot.get("comments") or "").strip()
        if _desc:
            _num = shot.get("number", "")
            _title = shot.get("scene_title") or shot.get("decor_name") or ""
            _prefix = f"Plan {_num}" + (f" — {_title}" if _title else "") + " : "
            _max = 200
            _text = _desc if len(_desc) <= _max else _desc[:_max].rstrip() + "…"
            self._shot_desc_lbl.setText(_prefix + _text)
            self._shot_desc_lbl.setVisible(True)
        else:
            self._shot_desc_lbl.setVisible(False)
            self._shot_desc_lbl.setText("")

        # Update raccord bar with all shots in the current storyboard
        all_shots = sb_api.list_shots()
        self._continuity_bar.update_shot(shot, all_shots)

        # Auto-set duration from shot
        dur = shot.get("duration")
        if dur is not None:
            try:
                self._set_duration_from_shot(float(dur))
            except (TypeError, ValueError):
                pass

        # Store shot title for file naming — format SQ{seq}_P{num}
        try:
            _seq = int(shot.get("seq_num", 0))
        except (TypeError, ValueError):
            _seq = 0
        try:
            _num = int(shot.get("number", 0))
        except (TypeError, ValueError):
            _num = 0
        if _seq and _num:
            self._active_shot_title = f"SQ{_seq}_P{_num}"
        elif _num:
            self._active_shot_title = f"P{_num}"
        else:
            self._active_shot_title = "plan"

        # Track active shot for last-frame extraction
        self._active_shot = shot

        # Auto-set focal from shot before set_active_shot so the banner is consistent
        self._camera_picker.set_focal_from_shot(shot.get("focal", ""))

        # Load aperçu/mood images for thumbnail strip
        _apercu_data = sb_api.load_apercus(shot.get("id", ""))
        _all_apercus = _apercu_data.get("paths", [])
        self._active_shot_apercus = [p for p in _all_apercus if os.path.isfile(p)]
        # Mood ACTIF (sélectionné via active_idx) du plan — réf « Se référer au mood ».
        _ai = _apercu_data.get("active_idx", 0)
        _active_mood = _all_apercus[_ai] if 0 <= _ai < len(_all_apercus) else ""
        if not (_active_mood and os.path.isfile(_active_mood)):
            _active_mood = self._active_shot_apercus[0] if self._active_shot_apercus else ""
        self._active_mood_path = _active_mood if (_active_mood and os.path.isfile(_active_mood)) else ""

        # Auto-select entities from shot
        self._casting.set_active_shot(shot)

        # Fill prompt
        if shot.get("seedance_prompt"):
            self._prompt_is_final = False
            self.prompt_ta.setPlainText(shot["seedance_prompt"])
            self._update_injection_banner()
            # Assemblage du prompt FINAL (traduction EN + injections écrites) qui
            # remplacera l'encart — WYSIWYG : ce qui est affiché est ce qui part.
            self._schedule_final_assembly()
            return
        _num   = shot.get("number", "")
        _title = shot.get("scene_title") or shot.get("decor_name") or ""
        parts  = []
        header = f"Plan {_num}" if _num else "Plan"
        if _title:
            header += f" — {_title}"
        parts.append(header)
        char_names = shot.get("character_names", [])
        if char_names:
            parts.append(f"Personnages : {', '.join(char_names)}")
        if shot.get("decor_name"):
            parts.append(f"Décor : {shot['decor_name']}")
        if shot.get("shot_time"):
            parts.append(f"Heure : {shot['shot_time']}")
        if shot.get("camera_movement"):
            parts.append(f"Mouvement : {shot['camera_movement']}")
        if shot.get("focal"):
            parts.append(f"Focale : {shot['focal']}")
        if shot.get("comments"):
            parts.append(shot["comments"])
        self._prompt_is_final = False
        self.prompt_ta.setPlainText("\n".join(parts))
        self._update_injection_banner()
        self._refresh_prompt_preview()
        self._schedule_final_assembly()

    def _on_shots_selected(self, shots: list):
        count = len(shots)
        if count < 2:
            return
        self._multi_count_lbl.setText(f"{count} plans sélectionnés")
        self._multi_panel.setVisible(True)
        self._edit_zone.setVisible(False)
        self._shot_desc_lbl.setVisible(False)
        self.cb_dur.blockSignals(True)
        self.cb_dur.insertItem(0, "— s")
        self.cb_dur.setCurrentIndex(0)
        self.cb_dur.blockSignals(False)
        self.cb_dur.setEnabled(False)
        self.cb_dur.setToolTip("🔒 Paramètres propres à chaque plan")
        if hasattr(self, "_dur_lock_lbl"):
            self._dur_lock_lbl.setText("🔒 Paramètres propres à chaque plan")
        self._camera_picker._cb_focal.setEnabled(False)

        # Auto-verrouille l'ADN visuel pour cohérence entre les clips
        if not self._seed_lock_btn.isChecked():
            self._seed_lock_btn.setChecked(True)
        if self._last_seed is None:
            import random
            self._last_seed = random.randint(1, 999_999_999)
        if hasattr(self, "_multi_seed_lbl"):
            self._multi_seed_lbl.setText("🔒  ADN visuel verrouillé — cohérence visuelle activée")
            self._multi_seed_lbl.setVisible(True)

        if not self._is_batch_mode:
            self.btn_generate.setText("▶▶  Lancer la file d'attente")

    def _all_reference_images(self) -> list:
        """TOUTES les images qui partent réellement avec le plan : entités du
        casting (personnages, décor, accessoires, HMC, véhicules), template visuel,
        mood du plan et images d'inspiration. Dédoublonné, ordre stable.

        ⚠ Source = `get_ref_images()`, c'est-à-dire EXACTEMENT la liste envoyée au
        moteur — et non `get_selected_images()`, qui omet le DÉCOR. Le bandeau
        annonçait « 2 images envoyées » (perso + décor) pendant que les vignettes
        n'en montraient qu'une (constat Matthieu 2026-07-25). Les deux affichages
        lisent désormais la même source."""
        paths = []

        def _add(p):
            if p and os.path.isfile(p) and p not in paths:
                paths.append(p)

        try:
            for p in self._casting.get_ref_images():
                _add(p)
        except Exception:
            pass
        _add(getattr(self, "_style_ref_path", ""))
        if getattr(self, "_mood_ref_cb", None) and self._mood_ref_cb.isChecked():
            _add(getattr(self, "_active_mood_path", ""))
        for p in (self._active_shot or {}).get("reference_images", [])[:3]:
            _add(p)
        return paths

    def _refresh_ref_thumbs(self):
        try:
            imgs = self._all_reference_images()
            self._thumb_strip.update_images(imgs)
            self._thumb_strip.setVisible(bool(imgs))
        except Exception:
            pass

    def _on_context_changed(self, _ctx: str):
        self._refresh_ref_thumbs()
        self._update_injection_banner()
        self._refresh_prompt_preview()

    # ── Prompt preview ────────────────────────────────────────────────────────

    def _build_prompt_preview(self) -> QFrame:
        from PyQt6.QtCore import QTimer as _QTimer
        self._preview_translate_timer = _QTimer(self)
        self._preview_translate_timer.setSingleShot(True)
        # Débounce court : l'assemblage du prompt FINAL se déclenche à la SÉLECTION
        # d'un plan (plus à chaque frappe) — le délai n'absorbe que les balayages
        # rapides de la bande de plans.
        self._preview_translate_timer.setInterval(500)
        self._preview_translate_timer.timeout.connect(self._start_preview_translate)
        self._preview_translate_worker = None
        self._preview_translated_text: str | None = None
        # WYSIWYG (demande Matthieu 2026-07-24) : quand un plan est sélectionné,
        # l'ENCART prompt est remplacé par le prompt FINAL (traduit en anglais,
        # toutes les injections texte écrites dedans) et part TEL QUEL à l'envoi.
        # _prompt_is_final : l'encart contient ce prompt final (éditable).
        # _assembly_source : photo du texte au lancement — si l'utilisateur édite
        # pendant la traduction, on n'écrase JAMAIS sa saisie.
        self._prompt_is_final = False
        self._assembly_source: str | None = None
        self._suppress_prompt_signal = False
        self._final_sound_notes = ""
        self._final_was_composed = False
        self._final_assembly_failed = False
        self._final_fallback_reason = ""
        self._final_ip_removed: list = []
        self._final_engine = ""      # moteur pour lequel le prompt a été assemblé
        self._preview_expanded = False  # replié par défaut

        frame = QFrame()
        frame.setStyleSheet(
            f"QFrame{{background:{C['bg2']};border:1px solid rgba(255,79,106,0.45);"
            f"border-radius:10px;}}"
        )
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(14, 0, 14, 0)
        lay.setSpacing(0)

        # ── Header cliquable ──────────────────────────────────────────────────
        hdr_w = QWidget()
        hdr_w.setCursor(Qt.CursorShape.PointingHandCursor)
        hdr_w.setStyleSheet("background:transparent;")
        hdr_lay = QHBoxLayout(hdr_w)
        hdr_lay.setContentsMargins(0, 9, 0, 9)
        hdr_lay.setSpacing(6)

        self._preview_arrow = QLabel("▶")
        self._preview_arrow.setStyleSheet(
            f"color:{C['red']};font-size:9px;background:transparent;border:none;"
        )
        _h_lbl = QLabel("◈  Éléments injectés")
        _h_lbl.setStyleSheet(
            f"color:{C['red']};font-size:10px;font-weight:700;"
            f"background:transparent;border:none;"
        )
        self._preview_spinner = QLabel()
        self._preview_spinner.setStyleSheet(
            f"color:{C['text_dim']};font-size:9px;font-style:italic;"
            f"background:transparent;border:none;"
        )
        self._preview_spinner.setVisible(False)
        _note = QLabel("ajoutés au prompt depuis le Storyboard & les réglages")
        _note.setStyleSheet(
            f"color:{C['text_dim']};font-size:9px;background:transparent;border:none;"
        )
        hdr_lay.addWidget(self._preview_arrow)
        hdr_lay.addWidget(_h_lbl)
        hdr_lay.addStretch()
        hdr_lay.addWidget(self._preview_spinner)
        hdr_lay.addWidget(_note)
        lay.addWidget(hdr_w)

        # ── Corps (masqué par défaut) ─────────────────────────────────────────
        self._preview_body_container = QWidget()
        self._preview_body_container.setStyleSheet("background:transparent;")
        self._preview_body_container.setVisible(False)
        body_lay = QVBoxLayout(self._preview_body_container)
        body_lay.setContentsMargins(0, 0, 0, 10)
        body_lay.setSpacing(6)

        _sep = QFrame()
        _sep.setFrameShape(QFrame.Shape.HLine)
        _sep.setStyleSheet("background:rgba(255,79,106,0.30);max-height:1px;")
        body_lay.addWidget(_sep)

        self._preview_body = QLabel("(prompt vide)")
        self._preview_body.setWordWrap(True)
        self._preview_body.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self._preview_body.setStyleSheet(
            f"color:{C['text_secondary']};font-size:10px;"
            f"font-family:'Consolas',monospace;"
            f"background:transparent;border:none;"
        )
        body_lay.addWidget(self._preview_body)
        lay.addWidget(self._preview_body_container)

        def _toggle():
            self._preview_expanded = not self._preview_expanded
            self._preview_arrow.setText("▼" if self._preview_expanded else "▶")
            self._preview_body_container.setVisible(self._preview_expanded)
            if self._preview_expanded:
                self._refresh_prompt_preview()

        hdr_w.mousePressEvent = lambda e: _toggle()

        return frame

    def _on_prompt_text_changed(self):
        # Bandeau de reprise : le prompt part-il encore à l'identique ? (même
        # pour un remplacement programmatique, d'où l'appel avant le garde)
        from ui.seed_reprise import on_prompt_edited
        on_prompt_edited(self)
        if getattr(self, "_suppress_prompt_signal", False):
            return   # remplacement programmatique par l'assemblage — ne rien faire
        # Édition manuelle : on annule tout assemblage EN COURS (jamais écraser la
        # saisie de l'utilisateur). Un prompt DÉJÀ final reste final : l'utilisateur
        # ajuste le texte exact qui partira au moteur (WYSIWYG).
        self._assembly_source = None
        # Le texte n'est plus celui qui a été composé/réutilisé : la mention
        # « réutilisé » n'a plus lieu d'être.
        self._final_from_cache = False
        self._refresh_prompt_preview()

    def _recompose_now(self):
        """Bouton « Recomposer le prompt » (04/10/2026) : recharge le prompt du
        plan et le fait réécrire par l'IA — composition FRAÎCHE, même si
        l'automatique est décoché ou qu'un final existe déjà."""
        try:
            shot = self._active_shot or {}
            if shot.get("seedance_prompt"):
                self._prompt_is_final = False
                self._suppress_prompt_signal = True
                try:
                    self.prompt_ta.setPlainText(shot["seedance_prompt"])
                finally:
                    self._suppress_prompt_signal = False
            self._force_compose = True
            self._schedule_final_assembly()
        except Exception:
            pass

    def _on_auto_compose_changed(self, on: bool):
        """Cocher « automatique » sur un plan pas encore composé le compose
        aussitôt ; décocher ne retire rien d'affiché."""
        try:
            if on and self._active_shot and not getattr(self, "_prompt_is_final", False):
                self._schedule_final_assembly()
        except Exception:
            pass

    def _schedule_final_assembly(self):
        """Programme l'assemblage du prompt FINAL de l'encart pour le plan qui vient
        d'être sélectionné (débounce court pour les balayages de plans)."""
        self._final_compose_skipped = False
        self._assembly_source = self.prompt_ta.toPlainText().strip()
        # Son CAPTURÉ ici (et pas seulement au lancement de la traduction) : la
        # section [🎵 SOUND DESIGN] disparaît de l'encart à l'assemblage, et elle
        # doit continuer d'alimenter le Sound Design à l'envoi.
        try:
            from core.prompt_sections import sound_of as _so
            self._final_sound_notes = _so(self._assembly_source)
        except Exception:
            self._final_sound_notes = ""
        self._preview_translate_timer.start()

    def _sync_film_anchor_with_style(self):
        """En style « Film réaliste », la prise de vue réelle est déjà incluse dans le
        rendu → on coche AUTOMATIQUEMENT le toggle « Prise de vue réelle » de RENDU &
        AUDIO pour le signaler. On ne fait que cocher (jamais décocher) : hors de ce
        style, le choix de l'utilisateur est laissé intact."""
        cb = getattr(self, "_film_anchor_cb", None)
        if cb is None:
            return
        try:
            import core.style as _sa
            realistic = _sa.get_style_key() in {"realistic"}
        except Exception:
            realistic = False
        if realistic and not cb.isChecked():
            cb.setChecked(True)   # déclenche _refresh_prompt_preview via stateChanged

    def showEvent(self, e):
        super().showEvent(e)
        # À chaque retour sur l'onglet : si le style « Film réaliste » est actif, la
        # prise de vue réelle est cochée d'office (le style peut avoir changé ailleurs).
        self._sync_film_anchor_with_style()
        # …et le moteur suit un moteur visé choisi entre-temps dans le Scénario.
        self._apply_target_engine()
        # Distributeur changé entre-temps dans les Paramètres : résolutions,
        # prix et options regrisées relus.
        try:
            from core.media_provider import get_video_provider
            if get_video_provider() != getattr(self, "_distrib_seen", None):
                self._on_distrib_changed()
        except Exception:
            pass

    def _decor_ref_mode(self) -> str:
        """Ce que le moteur doit faire de l'image du décor : « lieu » (défaut),
        « identique » ou « inspiration ». Voir RENDU & AUDIO › Image du décor."""
        _c = getattr(self, "_decor_ref_combo", None)
        if _c is None:
            return "lieu"
        return _c.currentData() or "lieu"

    def _refresh_prompt_preview(self, *_):
        if not hasattr(self, "_preview_body") or not self._preview_expanded:
            return
        text = self._build_full_preview_text(self._preview_translated_text)
        self._preview_body.setText(text)

    def _start_preview_translate(self):
        # Assemblage du prompt FINAL de l'encart : on traduit le CORPS sans la
        # section SOUND DESIGN (le son part au Sound Design). Le STYLE VISUEL est
        # CONSERVÉ et donc TRADUIT avec le corps — souvent écrit en français, il
        # doit figurer traduit dans le prompt final (comme api/real.py).
        src = getattr(self, "_assembly_source", None)
        if not src or self.prompt_ta.toPlainText().strip() != src:
            # édition utilisateur entre-temps → on n'écrase jamais ; et aucune
            # composition ne viendra : la file ne doit pas l'attendre.
            self._final_compose_skipped = True
            return
        # « Recomposer le prompt » (04/10/2026) : composition FRAÎCHE demandée —
        # ni le final stocké ni le cache ne la remplacent. Consommé ici.
        _force = bool(getattr(self, "_force_compose", False))
        self._force_compose = False
        if hasattr(self, "_compose_ctl"):
            self._compose_ctl.set_note("")
        # ── Le plan porte déjà son prompt FINAL ? On le LIT (2026-08-09) ──────
        # Architecture à l'endroit : le Storyboard est la source, le Studio lit.
        # Conditions strictes — le texte de l'encart est bien le structuré du
        # plan (pas une saisie manuelle), le final est FRAIS, et il a été écrit
        # pour CE moteur et CETTE forme (sinon sa grammaire ne correspond plus
        # → on recompose, chemin historique conservé comme filet).
        try:
            from core import final_prompt as _fp, prompt_form as _pfm
            _shot = self._active_shot or {}
            # Le final stocké a été composé avec les briques DU PLAN (termes
            # caméra, no subtitles) et la bible. Si un réglage PROPRE AU STUDIO
            # ajoute une brique de plus (raccord de continuité, anti-CGI,
            # caméra dynamique, caméra Image & Son, sous-titres réactivés…),
            # le stocké ne la contient pas → on compose, chemin historique.
            _COVERED = {
                "Cohérence visuelle (casting/décor)",     # bible du composeur
                "Caméra du plan (valeur, axe, focale, distance, hauteur, "
                "mouvement, vitesse)",                    # plan_injections
                "Sous-titres désactivés",                 # plan_injections
            }
            _studio_extra = [l for l, _t, _m in self._text_injections()
                             if l not in _COVERED]
            if (_shot and not _studio_extra and not _force
                    and src == (_shot.get("seedance_prompt") or "").strip()
                    and _fp.state_of(_shot) == _fp.FRESH
                    and (_shot.get(_fp.F_ENGINE) or "") == self._get_model()
                    and (_shot.get(_fp.F_FORM) or "") == _pfm.get_form()):
                _stored = _fp.text_of(_shot)
                if _stored:
                    self._final_cache_key_pending = ""
                    self._final_from_cache = True
                    self._on_preview_translated(_stored, True, "")
                    return
        except Exception:
            pass
        from core.prompt_sections import strip_for_video as _sfv_prev, sound_of as _so_prev
        self._final_sound_notes = _so_prev(src)
        # Corps + briques pré-composition = EXACTEMENT ce que start_generation
        # soumet au composeur → l'encart montrera la prose réellement envoyée.
        prompt_fr = self._build_pre_compose_prompt(_sfv_prev(src))
        if not prompt_fr:
            self._final_compose_skipped = True
            return
        _ctx = self._compose_context()
        # ── Déjà composé à l'identique ? On réutilise, sans appel IA ──────────
        _key = self._final_cache_key(prompt_fr, _ctx)
        _hit = None if _force else self._final_cache.get(_key)
        if _hit is not None:
            self._final_cache_key_pending = ""
            self._final_from_cache = True
            self._on_preview_translated(*_hit)
            return
        # ── Recomposition automatique DÉCOCHÉE : pas d'appel IA à la sélection
        # (04/10/2026). Le texte du plan reste affiché ; l'envoi le composera
        # comme avant si rien ne l'a été ici.
        if not _force and not self._compose_ctl.is_auto():
            self._final_cache_key_pending = ""
            self._compose_ctl.set_note(translate(
                "prompt du plan — non recomposé (automatique désactivé)"))
            # La file d'attente part AUSSITÔT : elle attendait ici un prompt
            # final qui ne viendrait jamais — 90 s par plan (constat Matthieu
            # 04/10/2026, « j'avais pourtant désactivé la recomposition »).
            self._final_compose_skipped = True
            return
        self._final_cache_key_pending = _key
        self._final_from_cache = False
        # Anti-crash : un QThread basé sur run() n'a pas de boucle d'événements, donc
        # quit() est INOPÉRANT. Réassigner la variable laissait l'ancien thread être
        # collecté par le GC PENDANT qu'il tournait → « QThread: Destroyed while
        # thread is still running » → plantage de l'app (typiquement en sélectionnant
        # des plans coup sur coup). abandon_thread() le garde référencé + bloque ses
        # signaux jusqu'à sa fin.
        if self._preview_translate_worker is not None:
            from core.worker import abandon_thread
            abandon_thread(self._preview_translate_worker)
            self._preview_translate_worker = None
        self._preview_spinner.setText("⟳  composition du prompt final…")
        self._preview_spinner.setVisible(True)
        # Barre d'activité au-dessus de l'encart : l'utilisateur voit qu'une IA
        # travaille sur son prompt (plusieurs secondes).
        if hasattr(self, "_ai_busy_bar"):
            try:
                from core.ai_provider import ai_name_for_task as _ant
                _who = _ant("video_prompt")
            except Exception:
                _who = "l'IA"
            self._ai_busy_lbl.setText(
                f"⟳  Composition du prompt final par {_who}…")
            self._ai_busy_lbl.setVisible(True)
            self._ai_busy_bar.setVisible(True)
        self._preview_translate_worker = _FinalPromptWorker(prompt_fr, _ctx)
        self._preview_translate_worker.done.connect(self._on_preview_translated)
        self._preview_translate_worker.start()

    def _compose_context(self) -> dict:
        """Contexte du plan transmis au composeur — identique à celui de l'envoi.

        Extrait dans sa propre méthode pour servir DEUX usages : l'appel au
        composeur, et l'empreinte du cache. Les deux doivent voir exactement les
        mêmes entrées, sinon on réutiliserait un prompt périmé."""
        try:
            from api.video_prompt import (character_notes_for_shot as _vpn,
                                          visual_context_for_shot as _vpc)
            _cnotes, _vctx = _vpn(self._active_shot or {}), _vpc(self._active_shot or {})
        except Exception:
            _cnotes = _vctx = ""
        import core.style as _sa_c
        _cam_c = self._camera_picker.get_suffix() if hasattr(self, "_camera_picker") else ""
        _st_c = (self._active_shot.get("shot_time") if self._active_shot else "") or ""
        return {
            "style_suffix": (_sa_c.get_video_suffix_no_cam() if _cam_c
                             else _sa_c.get_video_suffix()),
            "time_suffix":  self._SHOT_TIME_EN_PREVIEW.get(_st_c, ""),
            "duration":     self._get_duration(),
            "character_notes": _cnotes,
            "visual_context":  _vctx,
            "sound_notes":     getattr(self, "_final_sound_notes", ""),
            "audio": (self._audio_cb.isChecked()
                      if (hasattr(self, "_audio_cb") and self._audio_cb) else True),
            # Langue des dialogues du plan (colonne « Langues » du Storyboard) :
            # appliquée dès l'assemblage pour être VISIBLE dans l'encart.
            "dialogue_lang": (self._active_shot or {}).get("dialogue_lang", "en") or "en",
            # Moteur sélectionné → grammaire de sortie du composeur.
            "engine": self._get_model(),
        }

    # Au-delà, on purge les plus anciennes entrées (un long balayage de plans ne
    # doit pas faire enfler la mémoire indéfiniment).
    _FINAL_CACHE_MAX = 200

    def _final_cache_key(self, prompt_fr: str, ctx: dict) -> str:
        """Empreinte de TOUT ce qui détermine le prompt final. Une seule chose
        change (le texte du plan, le moteur, la durée, le style, une fiche
        personnage…) → clé différente → recomposition."""
        import hashlib, json
        # ⚠ La FORME du prompt (Storyboard → « Forme du prompt ») entre dans la
        # composition sans passer par ctx : elle est lue à l'intérieur de
        # format_rules(). Omise ici, le cache renvoyait l'ancienne composition
        # et basculer fiche ↔ phrase ne changeait RIEN à l'écran — défaut
        # signalé par Matthieu le 2026-08-09. L'invariant de cette clé, c'est
        # « TOUT ce qui détermine le prompt final » : la forme en fait partie.
        try:
            from core import prompt_form as _pf
            _form = _pf.get_form()
        except Exception:
            _form = ""
        payload = json.dumps({"p": prompt_fr, "c": ctx, "f": _form},
                             sort_keys=True, ensure_ascii=False, default=str)
        return hashlib.sha1(payload.encode("utf-8")).hexdigest()

    def _remember_final(self, translated: str, composed: bool, why: str):
        """Range le résultat d'une composition sous sa clé d'entrée."""
        key = getattr(self, "_final_cache_key_pending", "")
        if not key:
            return
        self._final_cache_key_pending = ""
        # On ne mémorise PAS un échec dû à l'API (crédits, réseau) : il doit être
        # retenté au prochain passage, sinon un plan resterait bloqué en repli
        # jusqu'à la fermeture de l'app.
        if why:
            return
        self._final_cache[key] = (translated, composed, why)
        # ── Conservation avec le PLAN ─────────────────────────────────────────
        # Le cache ci-dessus meurt à la fermeture. Le Storyboard doit pouvoir
        # RELIRE le prompt réellement envoyé (vue « Prompt final ») sans
        # relancer une composition payante : on le range donc à côté du plan,
        # avec le document de travail qui l'a produit — c'est lui qui dira si
        # le prompt est périmé après une retouche.
        try:
            if self._active_shot and translated:
                from core import final_prompt as _fp, prompt_form as _pfm
                _fp.remember(
                    self._active_shot, translated,
                    (self._active_shot.get("seedance_prompt") or ""),
                    engine=self._get_model(), form=_pfm.get_form(),
                )
        except Exception:
            pass   # rater la mémorisation ne doit pas casser une génération réussie
        if len(self._final_cache) > self._FINAL_CACHE_MAX:
            for _old in list(self._final_cache)[:len(self._final_cache) - self._FINAL_CACHE_MAX]:
                self._final_cache.pop(_old, None)

    def _on_preview_translated(self, translated: str, composed: bool = False,
                               why: str = ""):
        # Mémorisé AVANT tout : le résultat reste valable pour cette clé même si
        # l'utilisateur a édité l'encart entre-temps et qu'on ne l'installe pas.
        self._remember_final(translated, composed, why)
        self._preview_spinner.setVisible(False)
        if hasattr(self, "_ai_busy_bar"):
            self._ai_busy_bar.setVisible(False)
            self._ai_busy_lbl.setVisible(False)
        self._refresh_ref_thumbs()
        self._final_fallback_reason = why or ""
        # ALERTE VISIBLE même bloc replié : un compte API à zéro bloque TOUT le
        # pipeline (composition + traduction) et le prompt repart en français.
        # Enfoui dans un bloc fermé, l'avertissement passait inaperçu et faisait
        # chercher un bug dans l'app (constat Matthieu 2026-07-25).
        _low = (why or "").lower()
        if "crédit" in _low or "credit" in _low or "quota" in _low:
            self._preview_spinner.setText("⚠  Crédits IA épuisés — rechargez le compte")
            self._preview_spinner.setStyleSheet(
                f"color:{C['red']};font-size:9px;font-weight:700;"
                f"background:transparent;border:none;")
            self._preview_spinner.setToolTip(why)
            self._preview_spinner.setVisible(True)
        else:
            self._preview_spinner.setStyleSheet(
                f"color:{C['text_dim']};font-size:9px;font-style:italic;"
                f"background:transparent;border:none;")
        src = getattr(self, "_assembly_source", None)
        if not src or self.prompt_ta.toPlainText().strip() != src:
            return   # l'utilisateur a édité pendant l'assemblage → sa saisie prime
        final = self._assemble_final_prompt_text(translated, composed)
        if not final.strip():
            return
        # GARDE MÉTIER : un prompt FINAL ne contient JAMAIS d'étiquettes de section
        # ([🎬 ACTION]…). S'il en reste, c'est que la composition ET la traduction
        # ont échoué (clé absente, API muette) : on LAISSE le prompt de travail en
        # place plutôt que d'installer un prompt non conforme, mi-français
        # mi-anglais, que l'envoi expédierait tel quel (constat Matthieu 2026-07-24).
        try:
            from core.prompt_sections import is_structured as _is_struct
            if _is_struct(final):
                self._prompt_is_final = False
                self._assembly_source = None
                self._final_assembly_failed = True
                self._refresh_prompt_preview()
                return
        except Exception:
            pass
        # Noms d'IP / studios retirés du PAYLOAD (dossier fal.ai : déclencheurs de
        # filtre, et pièce gênante dans un dossier de livraison). Les DESCRIPTEURS
        # de style sont conservés — ce sont eux qui produisent le rendu. Jamais
        # silencieux : les noms retirés sont listés dans « Éléments injectés ».
        try:
            from core.engine_grammar import strip_ip_names as _strip_ip
            final, self._final_ip_removed = _strip_ip(final)
        except Exception:
            self._final_ip_removed = []
        if not final.strip():
            return
        self._final_assembly_failed = False
        self._final_was_composed = bool(composed)
        self._final_engine = self._get_model()
        # Remplacer l'encart par le prompt FINAL (anglais, injections écrites) —
        # signaux coupés pour ne pas déclencher _on_prompt_text_changed.
        self._suppress_prompt_signal = True
        try:
            self.prompt_ta.setPlainText(final)
        finally:
            self._suppress_prompt_signal = False
        self._prompt_is_final = True
        self._assembly_source = None
        self._refresh_prompt_preview()

    # Heure du plan → suffixe d'éclairage en anglais (partagé assemblage / envoi).
    # SOURCE UNIQUE : core/prompt_sync.SHOT_TIME_EN — la même table sert au
    # Studio ET à la synchronisation du Storyboard. Un doublon local aurait
    # divergé à la première retouche (et le final stocké n'aurait plus été
    # celui que le Studio compose).
    from core.prompt_sync import SHOT_TIME_EN as _SHOT_TIME_EN_PREVIEW

    def _post_compose_injections(self, composed: bool) -> list:
        """Briques ajoutées APRÈS la composition (miroir exact d'api/real.py).
        Composé : la prose intègre déjà style/heure/son/fiches → seuls les contrôles
        créatifs (réglages explicites de l'utilisateur) sont recollés. Non composé :
        heure, style, musique et cohérence personnage le sont aussi."""
        import core.style as _sa
        inj = []
        if not composed:
            _st = (self._active_shot.get("shot_time") if self._active_shot else "") or ""
            ts = self._SHOT_TIME_EN_PREVIEW.get(_st, "")
            if ts:
                inj.append(("Heure du plan (éclairage)", ts, "comma_prefix"))
            _prev_cam = self._camera_picker.get_suffix() if hasattr(self, "_camera_picker") else ""
            vs = _sa.get_video_suffix_no_cam() if _prev_cam else _sa.get_video_suffix()
            from core.prompt_sections import style_of as _style_of_prev
            if not _style_of_prev(self.prompt_ta.toPlainText()).strip() and vs:
                inj.append(("Style vidéo du projet", vs, "comma_suffix"))
            if not (hasattr(self, "_music_cb") and self._music_cb and self._music_cb.isChecked()):
                inj.append(("Musique désactivée",
                            "no music, no background music, no soundtrack, "
                            "no musical score, natural ambient sound only", "comma_suffix"))
            if any(os.path.isfile(d.get("sheet_path", "") or d.get("image_path", "") or "")
                   for d in self._casting._char_data_map.values()):
                inj.append(("Cohérence personnage (réfs casting)",
                            "exact same person as the reference image, "
                            "identical face features, same skin tone, same hair color and style, "
                            "same clothing, strict visual consistency", "comma_suffix"))
        cs = self._creative.get_creative_suffix()
        if cs:
            inj.append(("Contrôles créatifs", cs, "comma_suffix"))
        return inj

    def _text_injections(self) -> list:
        """Briques de TEXTE ajoutées au prompt AVANT la composition — écrites dans
        l'encart par l'assemblage du prompt final, ou ajoutées à l'envoi en mode
        libre. [(label FR, texte, mode)] ; l'ordre EST celui de start_generation."""
        inj = []
        ctx = self._casting.get_context()
        if ctx:
            inj.append(("Cohérence visuelle (casting/décor)", ctx, "ctx"))
        if self._active_shot:
            # TOUS les champs techniques du plan (demande Matthieu 2026-07-25) :
            # valeur, axe, focale, distance, hauteur, mouvement, vitesse. Avant, seuls
            # la focale et le mouvement partaient — l'axe caméra, la valeur de plan,
            # la distance, la hauteur et la vitesse se perdaient entre le Storyboard
            # et le moteur alors qu'ils sont renseignés dans le tableau.
            from core.shot_terms import camera_terms
            _cam_bits = camera_terms(self._active_shot)
            if _cam_bits:
                inj.append(("Caméra du plan (valeur, axe, focale, distance, hauteur, "
                            "mouvement, vitesse)", ", ".join(_cam_bits), "dash_prefix"))
        if (hasattr(self, "_dyn_cam_cb") and self._dyn_cam_cb
                and self._dyn_cam_cb.isChecked() and not self._active_shot):
            inj.append(("Caméra dynamique",
                        "change the camera angle every 2 seconds "
                        "alternating between several types of shots", "comma_suffix"))
        else:
            cam = self._camera_picker.get_suffix() if hasattr(self, "_camera_picker") else ""
            if cam:
                inj.append(("Caméra Image & Son", cam, "comma_suffix"))
        import core.style as _sa
        _film_anchor_active = (hasattr(self, "_film_anchor_cb") and self._film_anchor_cb
                               and self._film_anchor_cb.isChecked())
        if _film_anchor_active and _sa.get_style_key() not in {"realistic"}:
            inj.append(("Prise de vue réelle (anti-CGI)",
                        "shot on ARRI Alexa 35mm film, photorealistic live action footage, "
                        "real human actors, authentic film grain, natural skin texture and pores, "
                        "no CGI, no 3D render, no computer animation, no digital art, "
                        "organic depth of field, natural practical lighting", "comma_suffix"))
        cont = self._continuity_bar.build_continuity_prefix()
        if cont:
            inj.append(("Raccord / continuité", cont, "nl_prefix"))
        if not (hasattr(self, "_subtitle_cb") and self._subtitle_cb
                and self._subtitle_cb.isChecked()):
            inj.append(("Sous-titres désactivés", "no subtitles", "comma_suffix"))
        # Heure, style, musique, cohérence personnage et contrôles créatifs ne sont
        # PAS ici : ils sont passés séparément au composeur (style/heure) ou recollés
        # après lui → voir _post_compose_injections().
        return inj

    @staticmethod
    def _apply_injections(text: str, injections: list) -> str:
        """Applique des briques [(label, texte, mode)] à un prompt, dans l'ordre.

        Corps déplacé dans core/prompt_sync.apply_injections : la
        synchronisation du Storyboard assemble avec la MÊME fonction — deux
        copies auraient divergé à la première retouche, et le final stocké
        n'aurait plus été celui que le Studio envoie."""
        from core.prompt_sync import apply_injections
        return apply_injections(text, injections)

    def _build_pre_compose_prompt(self, body: str) -> str:
        """Texte soumis au composeur : corps du plan + briques pré-composition,
        exactement comme start_generation les assemble avant l'appel."""
        return self._apply_injections(body, self._text_injections())

    def _assemble_final_prompt_text(self, body_out: str, composed: bool = False) -> str:
        """Prompt FINAL de l'encart (WYSIWYG).

        composed=True  : `body_out` est la prose composée (style/heure/son/fiches déjà
                         intégrés) → seules les briques post-composition sont ajoutées.
        composed=False : repli traduction → le corps a déjà reçu les briques
                         pré-composition, on ajoute les post-composition du chemin
                         historique (heure, style, musique, cohérence, créatifs).
        Ce texte part ensuite TEL QUEL au moteur (aucune réinjection)."""
        fp = (body_out or "").strip()
        if not fp:
            return ""
        return self._apply_injections(fp, self._post_compose_injections(composed))

    def _send_time_injection_lines(self) -> list:
        """Briques réellement ajoutées À L'ENVOI, jamais écrites dans l'encart.

        Chaque ligne teste EXACTEMENT les mêmes conditions que start_generation /
        api.real, moteur sélectionné compris. Auparavant elles étaient affichées sur
        des conditions approximatives : la cohérence personnage était annoncée alors
        qu'elle est neutralisée en mode final, et le template visuel alors qu'il ne
        s'applique qu'à Seedance avec une clé vision (constat Matthieu 2026-07-25)."""
        out = []
        _final = bool(getattr(self, "_prompt_is_final", False))
        _model = self._get_model()
        _is_seed = _model in _SEEDANCE_ENGINES
        _no_ref = bool(getattr(self, "_no_ref_global_cb", None)
                       and self._no_ref_global_cb.isChecked())
        # Les images de référence ne partent QUE sur Seedance et si « aucune réf »
        # n'est pas coché (start_generation) → sans elles, pas de rôle « character ».
        _refs_active = _is_seed and not _no_ref
        _has_char_ref = _refs_active and any(
            os.path.isfile(d.get("sheet_path", "") or d.get("image_path", "") or "")
            for d in self._casting._char_data_map.values())

        # Cohérence personnage : recollée par api.real UNIQUEMENT en mode libre non
        # composé. En mode final le paramètre part vide (WYSIWYG).
        if _has_char_ref and not _final:
            out.append("+ Cohérence personnage (réfs casting) : "
                       "« exact same person as the reference image… » — "
                       "seulement si la composition n'a pas lieu")

        # Template visuel : analysé par le moteur de VISION configuré, et seulement
        # si l'image de style part réellement (Seedance).
        _sref = getattr(self, "_style_ref_path", "")
        if _sref and os.path.isfile(_sref):
            try:
                from core.ai_provider import key_error as _ke, ai_name_for_task as _an
                _vision_ok = _ke(task="vision") is None
                _vname = _an("vision")
            except Exception:
                _vision_ok, _vname = False, "vision"
            if _refs_active and _vision_ok:
                out.append(f"+ Template visuel : mots-clés extraits de l'image par "
                           f"{_vname}, ajoutés en fin de prompt")
            elif not _refs_active:
                out.append("⚠ Template visuel ignoré : les images de référence ne "
                           "partent que sur Seedance (et sans « aucune référence »)")
            else:
                out.append("⚠ Template visuel ignoré : moteur de vision non configuré")

        # Dialogues — dire la vérité selon le mode ET le moteur.
        _dlang = (self._active_shot or {}).get("dialogue_lang", "en") if self._active_shot else "en"
        if _final:
            out.append(f"✓ Dialogues déjà traduits vers « {_dlang} » dans le prompt "
                       "ci-dessus (seules les répliques entre guillemets)")
        elif _is_seed:
            out.append(f"+ Dialogues entre guillemets : traduits vers « {_dlang} » "
                       "à l'envoi (seules les répliques, pas le reste du prompt)")
        else:
            # Les moteurs externes n'appellent jamais translate_dialogues_to.
            out.append(f"⚠ Dialogues NON traduits vers « {_dlang} » sur ce moteur — "
                       "sélectionne un plan pour obtenir un prompt final traduit")
        return out

    def _build_full_preview_text(self, translated_user: str | None = None) -> str:
        """Bloc « ◈ Éléments injectés dans le prompt » : liste UNIQUEMENT ce qui est
        injecté/envoyé et qui n'est PAS écrit dans l'encart — jamais le prompt
        lui-même (demande Matthieu 2026-07-24, non éditable)."""
        lines = []

        if getattr(self, "_prompt_is_final", False):
            # Grammaire réellement employée + alerte si le moteur a changé depuis.
            try:
                from core.engine_grammar import grammar_label, grammar_for
                _cur = self._get_model()
                _asm = getattr(self, "_final_engine", "") or _cur
                lines.append(f"⌥ Grammaire : {grammar_label(_asm)}")
                if grammar_for(_asm) != grammar_for(_cur):
                    lines.append("⚠ Le moteur a changé depuis l'assemblage — "
                                 "resélectionne le plan pour réécrire le prompt "
                                 "dans la grammaire du nouveau moteur.")
            except Exception:
                pass
            _ip = getattr(self, "_final_ip_removed", []) or []
            if _ip:
                lines.append("⌦ Noms de franchise/studio retirés du prompt : "
                             + ", ".join(_ip)
                             + " — les descripteurs de style sont conservés "
                               "(ces noms déclenchent des filtres).")
            if getattr(self, "_final_was_composed", False):
                lines.append("✓ L'encart contient le prompt FINAL — prose composée par "
                             "l'IA, envoyé tel quel (les éléments texte y sont déjà écrits).")
                if getattr(self, "_final_from_cache", False):
                    lines.append("♻ Déjà composé pour ce plan et rien n'a changé depuis — "
                                 "prompt réutilisé, aucun crédit consommé.")
            else:
                lines.append("✓ L'encart contient le prompt FINAL — sections aplaties "
                             "et traduites, envoyé tel quel.")
                _why = getattr(self, "_final_fallback_reason", "")
                lines.append("⚠ Prose composée non disponible"
                             + (f" : {_why}" if _why else "")
                             + " — le prompt reste correct, mais moins dense.")
            # Les briques du plan sont FONDUES dans le prompt : sans ce rappel elles
            # disparaissaient totalement de l'écran en mode final (constat 2026-07-25).
            _fondues = [lbl for lbl, _t, _m in
                        (self._text_injections() + self._post_compose_injections(
                            getattr(self, "_final_was_composed", False)))]
            if _fondues:
                lines.append("")
                lines.append("━━━ FONDUS DANS LE PROMPT CI-DESSUS ━━━")
                lines.append("· " + "  ·  ".join(_fondues))
        else:
            if getattr(self, "_final_assembly_failed", False):
                lines.append("⚠ Prompt final indisponible (composition et traduction "
                             "injoignables — vérifiez la clé IA dans Paramètres).")
                lines.append("   L'encart garde le prompt de travail ; la traduction "
                             "et les ajouts seront faits à l'envoi.")
                lines.append("")
            inj = self._text_injections() + self._post_compose_injections(False)
            if inj:
                lines.append("━━━ AJOUTÉS AU PROMPT À L'ENVOI ━━━")
                for label, txt, _mode in inj:
                    _short = txt if len(txt) <= 110 else txt[:110] + "…"
                    lines.append(f"+ {label} : {_short}")
                # api/real intègre heure, style, musique et cohérence DANS la prose
                # quand la composition réussit : ces quatre briques ne sont alors pas
                # recollées telles quelles. Le dire plutôt que de laisser croire.
                lines.append("   (si la composition IA réussit, heure/style/musique/"
                             "cohérence sont intégrés à la prose, non recollés)")

        _residual = self._send_time_injection_lines()
        if _residual:
            lines.append("")
            lines.append("━━━ APPLIQUÉS À L'ENVOI ━━━")
            lines.extend(_residual)

        # Variables du récap PARAMÈTRES (recalculées localement).
        import core.style as _sa
        _prev_cam = self._camera_picker.get_suffix() if hasattr(self, "_camera_picker") else ""
        vs = _sa.get_video_suffix_no_cam() if _prev_cam else _sa.get_video_suffix()
        from core.prompt_sections import style_of as _style_of_prev
        _baked_prev = _style_of_prev(self.prompt_ta.toPlainText()).strip()
        _applied_style = _baked_prev or vs
        music_on = (hasattr(self, "_music_cb") and self._music_cb
                    and self._music_cb.isChecked())
        cs = self._creative.get_creative_suffix()

        # ── IMAGES ENVOYÉES ───────────────────────────────────────────────────
        img_lines = []

        # Personnages
        char_entries = []
        for cid in self._casting._selected_char_ids:
            char_data = self._casting._char_data_map.get(cid, {})
            name = char_data.get("name", "?")
            img = char_data.get("sheet_path", "") or char_data.get("image_path", "")
            if img and os.path.isfile(img):
                char_entries.append(f"{name} [{os.path.basename(img)}]")
            else:
                char_entries.append(f"{name} [⚠ sans portrait]")
        if char_entries:
            img_lines.append(f"Personnages : {' · '.join(char_entries)}")

        # Décor
        _eff_decor_id = self._casting._selected_decor_id or (self._active_shot or {}).get("decor_id", "")
        _decor_meta = self._casting._decors_meta.get(_eff_decor_id, {}) if _eff_decor_id else {}
        _decor_name = _decor_meta.get("name", "") or (self._active_shot or {}).get("decor_name", "")
        _decor_img  = _decor_meta.get("image_path", "")
        if _decor_name:
            _di = f" [{os.path.basename(_decor_img)}]" if _decor_img and os.path.isfile(_decor_img) else ""
            img_lines.append(f"Décor : {_decor_name}{_di}")

        # Accessoires, HMC, Véhicules
        acc_e, hmc_e, veh_e = [], [], []
        for iid in self._casting._selected_items:
            m = self._casting._items_meta.get(iid, {})
            n = m.get("name", "?")
            i = m.get("image_path", "")
            _ie = f" [{os.path.basename(i)}]" if i and os.path.isfile(i) else ""
            kind = m.get("_kind", "")
            (hmc_e if kind == "hmc" else acc_e).append(f"{n}{_ie}")
        for vid in self._casting._selected_vehicles:
            m = self._casting._vehicles_meta.get(vid, {})
            n = m.get("name", "?")
            i = m.get("image_path", "")
            _ie = f" [{os.path.basename(i)}]" if i and os.path.isfile(i) else ""
            veh_e.append(f"{n}{_ie}")
        if acc_e:
            img_lines.append(f"Accessoires : {' · '.join(acc_e)}")
        if hmc_e:
            img_lines.append(f"HMC : {' · '.join(hmc_e)}")
        if veh_e:
            img_lines.append(f"Véhicules : {' · '.join(veh_e)}")

        # Style de film (image de référence)
        _sref = getattr(self, "_style_ref_path", "")
        if _sref and os.path.isfile(_sref):
            # Nom EXACT du moteur de vision configuré (l'analyse passe par
            # ai_provider task="vision", pas forcément Claude).
            try:
                from core.ai_provider import ai_name_for_task as _anv
                _vn = _anv("vision")
            except Exception:
                _vn = "le moteur de vision"
            img_lines.append(f"Template visuel : [{os.path.basename(_sref)}] → analysé par {_vn}")

        if img_lines:
            lines.append("")
            lines.append("━━━ IMAGES ENVOYÉES ━━━")
            lines.extend(img_lines)

        # ── PARAMÈTRES ────────────────────────────────────────────────────────
        param_lines = []

        # Caméra
        if hasattr(self, "_camera_picker"):
            _prefs = cam_prefs.get_camera_prefs()
            _body = _prefs.get("camera_body", "").strip()
            if _body:
                _brand = _prefs.get("camera_brand", "").strip()
                param_lines.append(f"Caméra : {(_brand + ' ' + _body).strip()}")
            _opts = _prefs.get("optics_series", "").strip()
            if _opts:
                _ob = _prefs.get("optics_brand", "").strip()
                param_lines.append(f"Optiques : {(_ob + ' ' + _opts).strip()}")
            _filters = _prefs.get("filters", [])
            if _filters:
                param_lines.append(f"Filtre(s) : {', '.join(_filters)}")
            _mic = " ".join(filter(None, [_prefs.get("mic_category","").strip(), _prefs.get("mic_model","").strip()]))
            if _mic:
                param_lines.append(f"Micro : {_mic}")
        # ── Plan du storyboard : TOUS les champs, pas seulement la focale ──────
        # (demande Matthieu 2026-07-25 — l'écran n'en montrait qu'un sur dix.)
        _sh = self._active_shot or {}
        if _sh:
            from core.storyboard import SHOT_SIZE_LABELS as _SZL
            _pairs = [
                ("Valeur de plan", _SZL.get((_sh.get("shot_size") or "").strip(),
                                            _sh.get("shot_size", ""))),
                ("Axe caméra",     _sh.get("camera_axis", "")),
                ("Mouvement",      _sh.get("camera_movement", "")),
                ("Focale",         _sh.get("focal", "")),
                ("Optique",        _sh.get("optic", "")),
                ("Distance",       _sh.get("camera_distance", "")),
                ("Hauteur",        _sh.get("camera_height", "")),
                ("Vitesse",        _sh.get("speed", "")),
                ("Décor",          _sh.get("decor_name", "")),
                ("Heure",          _sh.get("shot_time", "")),
            ]
            _shot_line = "  ·  ".join(f"{k} : {str(v).strip()}"
                                      for k, v in _pairs
                                      if str(v).strip() and str(v).strip() != "—")
            # Ordre de lecture demandé (Matthieu 2026-07-25) : les réglages du plan,
            # puis leur traduction juste dessous — les deux lignes se lisent alors en
            # vis-à-vis —, puis la durée, le son et l'ADN visuel.
            if _shot_line:
                param_lines.append(f"Plan  ← storyboard :  {_shot_line}")
            # Traduction anglaise réellement injectée dans le prompt : c'est la même
            # liste que ci-dessus, mot pour mot, telle que le moteur la reçoit. Elle
            # n'est PLUS tronquée — la tronquer cachait précisément ce qu'elle sert
            # à vérifier.
            try:
                from core.shot_terms import camera_terms as _ct
                _terms = _ct(_sh)
                if _terms:
                    param_lines.append("  → Traduction des paramètres du storyboard : « "
                                       + ", ".join(_terms) + " »")
            except Exception:
                pass
            _dur_shot = _sh.get("duration", "")
            _dlg_shot = _sh.get("dialogue_lang", "en") or "en"
            try:
                from core.lang import lang_label as _ll
                _dlg_shot = _ll(_dlg_shot)
            except Exception:
                pass
            param_lines.append(
                f"Durée : {self._get_duration()}s"
                + (f" (plan : {_dur_shot}s)" if str(_dur_shot).strip() else "")
                + f"  ·  Langue des dialogues : {_dlg_shot}")

        # Son
        audio_on = (hasattr(self, "_audio_cb") and self._audio_cb and self._audio_cb.isChecked())
        subtitle_on = (hasattr(self, "_subtitle_cb") and self._subtitle_cb and self._subtitle_cb.isChecked())
        snd = []
        snd.append(f"Audio natif : {'✓' if audio_on else '✗'}")
        snd.append(f"Musique : {'✓' if music_on else '✗ → no background music injecté'}")
        snd.append(f"Sous-titres : {'✓' if subtitle_on else '✗ → no subtitles injecté'}")
        param_lines.append("Son : " + "  ·  ".join(snd))

        # ADN visuel
        seed = self._get_seed()
        if seed is not None:
            param_lines.append(f"ADN visuel : {seed} 🔒")

        # Référence mood (« Se référer au mood ») — retour honnête : si activé mais
        # que le plan n'a pas de mood, on le signale (rien ne sera envoyé).
        if getattr(self, "_mood_ref_cb", None) and self._mood_ref_cb.isChecked():
            param_lines.append(
                "Référence mood : ✓ mood envoyé comme image de référence"
                if getattr(self, "_active_mood_path", "")
                else "Référence mood : ⚠ activé, mais ce plan n'a pas de mood (rien envoyé)"
            )

        # Template / style vidéo — on affiche le style RÉELLEMENT collé (baké du
        # plan en priorité, sinon style projet), cohérent avec le prompt ci-dessus.
        if _applied_style:
            _sname = (_sa.get_style() or {}).get("label", "Style")
            _vshort = _applied_style[:80] + ("…" if len(_applied_style) > 80 else "")
            param_lines.append(f"Template : {_sname} → « {_vshort} »")

        # Contrôles créatifs
        if cs:
            _cs_short = cs[:100] + ("…" if len(cs) > 100 else "")
            param_lines.append(f"Créatifs : {_cs_short}")

        if param_lines:
            lines.append("")
            lines.append("━━━ PARAMÈTRES ━━━")
            lines.extend(param_lines)

        return "\n".join(lines)

    def _assemble_preview_prompt(self, translated_user: str | None = None) -> str:
        return self._build_full_preview_text(translated_user)

    def _update_injection_banner(self, *_):
        if not hasattr(self, "_ref_mode_banner"):
            return
        # La seed suit les références (fal ne la lit qu'en mode référence).
        from ui.seed_reprise import refresh_status as _seed_refresh
        _seed_refresh(self)

        ref_imgs = self._casting.get_ref_images()
        chars_missing = self._casting.get_chars_without_images()
        style_ref_path = getattr(self, "_style_ref_path", "")
        style_ref_active = bool(style_ref_path and os.path.isfile(style_ref_path))

        lines = []
        if ref_imgs or style_ref_active:
            total = len(ref_imgs) + (1 if style_ref_active else 0)
            ctx_parts = self._casting.get_context_parts()
            char_with_img = [
                d.get("name", "") for cid, d in self._casting._char_data_map.items()
                if os.path.isfile(d.get("sheet_path", "") or d.get("image_path", "") or "")
            ]
            slots = []
            if char_with_img:
                slots.append(f"Perso. : {', '.join(char_with_img)}")
            if ctx_parts.get("decor_name"):
                slots.append(f"Décor : {ctx_parts['decor_name']}")
            others = [*ctx_parts.get("vehicle_names", []),
                      *[self._casting._items_meta.get(i, {}).get("name", "")
                        for i in self._casting._selected_items]]
            others = [o for o in others if o]
            if others:
                slots.append(f"Autres : {', '.join(others)}")
            if style_ref_active:
                slots.append(f"Style : {os.path.basename(style_ref_path)}")
            txt = f"◈ MODE RÉFÉRENCE ACTIF — {total} image(s) envoyée(s) à Seedance"
            if slots:
                txt += "\n   " + "  ·  ".join(slots)
            lines.append(txt)

        if chars_missing:
            names = ", ".join(f'"{n}"' for n in chars_missing)
            s = "s" if len(chars_missing) > 1 else ""
            lines.append(
                f"⚠ Portrait{s} manquant{s} : {names} — Seedance génère un personnage aléatoire sans portrait."
            )

        if lines:
            self._ref_mode_lbl.setText("\n".join(lines))
            self._ref_mode_banner.setVisible(True)
        else:
            self._ref_mode_banner.setVisible(False)

    # ── Generation ────────────────────────────────────────────────────────────

    _DUR_OPTIONS = [4, 5, 8, 10, 12, 15]

    def _get_duration(self) -> int:
        idx = self.cb_dur.currentIndex()
        return self._DUR_OPTIONS[idx] if 0 <= idx < len(self._DUR_OPTIONS) else 5

    def _set_duration_from_shot(self, seconds: float):
        """Sets the duration combo to the option closest to the shot's duration, then locks it."""
        best_idx = min(range(len(self._DUR_OPTIONS)),
                       key=lambda i: abs(self._DUR_OPTIONS[i] - seconds))
        self.cb_dur.setCurrentIndex(best_idx)
        self.cb_dur.setEnabled(False)
        self.cb_dur.setToolTip("🔒 Durée définie par le storyboard")
        if hasattr(self, "_dur_lock_lbl"):
            self._dur_lock_lbl.setText(f"🔒 {self._DUR_OPTIONS[best_idx]}s — depuis storyboard")

    def _get_model(self) -> str:
        return self.cb_model.currentData() or "seedance-2.0"

    def _refresh_duration_options(self):
        """Options de durée = fenêtre du moteur sélectionné (2026-08-09).

        Seedance 2.5 accepte 30 s (plan-séquence natif) : le combo doit les
        proposer — il était figé à 15 s pour tout le monde. Les moteurs hors
        famille Seedance gardent leur plafond historique de 15 s (leurs bornes
        réelles sont gérées par leurs propres workers)."""
        try:
            from core.target_engine import shot_duration_max
            hi = shot_duration_max(self._get_model())
        except Exception:
            hi = 15
        opts = [d for d in (4, 5, 8, 10, 12, 15, 20, 25, 30) if d <= hi]
        if opts == list(self._DUR_OPTIONS):
            return
        cur = self._get_duration()
        self._DUR_OPTIONS = opts           # attribut d'instance (masque la classe)
        if not hasattr(self, "cb_dur"):
            return
        locked = not self.cb_dur.isEnabled()   # verrou « durée du storyboard »
        # Multi-sélection : le repère « — s » reste en tête (chaque plan garde
        # sa durée) — il disparaissait au changement de moteur.
        multi = self.cb_dur.count() > 0 and self.cb_dur.itemText(0) == "— s"
        # Verrou du storyboard : on RELIT la durée du plan. Repartir de la valeur
        # affichée gardait 15 s pour un plan de 30 s sélectionné sous Seedance
        # 2.0, même après le passage à la 2.5 (constat Matthieu 2026-10-03).
        _shot = getattr(self, "_active_shot", None) or {}
        if locked and not multi and _shot.get("duration"):
            try:
                cur = float(_shot["duration"])
            except (TypeError, ValueError):
                pass
        self.cb_dur.blockSignals(True)
        self.cb_dur.clear()
        self.cb_dur.addItems([f"{d} s" for d in opts])
        best = min(range(len(opts)), key=lambda i: abs(opts[i] - cur))
        self.cb_dur.setCurrentIndex(best)
        if multi:
            self.cb_dur.insertItem(0, "— s")
            self.cb_dur.setCurrentIndex(0)
        self.cb_dur.blockSignals(False)
        self.cb_dur.setEnabled(not locked)
        if locked and not multi and hasattr(self, "_dur_lock_lbl"):
            self._dur_lock_lbl.setText(f"🔒 {opts[best]}s — depuis storyboard")

    def _on_engine_changed(self):
        key = self._get_model()
        # Les durées offertes dépendent du moteur (30 s en 2.5).
        self._refresh_duration_options()
        # Le bandeau n'existe qu'après la grille : le signal peut partir pendant
        # la construction (défaut posé sur le combo).
        _banner = getattr(self, "_external_banner", None)
        if _banner is not None:
            _banner.set_engine(key)
        # Le prompt final est écrit DANS la grammaire du moteur : changer de moteur
        # doit le réassembler, sinon on enverrait des champs « Camera: » à Veo ou une
        # phrase continue à Seedance (demande Matthieu 2026-07-25). On ne réassemble
        # que si la grammaire change réellement, et jamais par-dessus une saisie
        # manuelle en cours.
        try:
            from core.engine_grammar import grammar_for
            _prev = getattr(self, "_final_engine", "")
            if (self._active_shot and getattr(self, "_prompt_is_final", False)
                    and _prev and grammar_for(_prev) != grammar_for(key)):
                _shot_prompt = (self._active_shot.get("seedance_prompt") or "").strip()
                if _shot_prompt:
                    self._prompt_is_final = False
                    self._suppress_prompt_signal = True
                    try:
                        self.prompt_ta.setPlainText(_shot_prompt)
                    finally:
                        self._suppress_prompt_signal = False
                    self._schedule_final_assembly()
        except Exception:
            pass
        self.cb_ratio.setEnabled(key not in _FIXED_RATIO_ENGINES)
        self._rebuild_res_options(key)
        if hasattr(self, "_ref_compat_banner"):
            self._ref_compat_banner.setVisible(key in _TEXT_FALLBACK_ENGINES
                                               or str(key).startswith("aiodos:")
                                               or self._gen_is_text_only(key))
        self._refresh_distrib()
        # « Éléments injectés » relit la durée et la résolution du NOUVEAU
        # moteur : il ne se recalculait qu'au changement de grammaire (2.0 → 2.5,
        # même grammaire : le panneau restait sur « Durée : 15s »).
        self._refresh_prompt_preview()

    def _rebuild_res_options(self, key: str):
        """Options du menu Résolution pour ce moteur — et pour le DISTRIBUTEUR
        qui le sert : seules ses résolutions, à son prix (les libellés
        affichaient le tarif fal quel que soit le choix, constat Matthieu
        2026-10-04)."""
        options = _ENGINE_RESOLUTIONS.get(key, [("1080p", "1080p"), ("720p", "720p"), ("480p", "480p")])
        try:
            from ui.distrib_picker import resolution_options as _res_opts
            options = _res_opts(key, options)
        except Exception:
            pass
        # Modèle d'AIODOS : la taille vient du modèle, une seule entrée (03/12/2026)
        native = str(key).startswith("aiodos:")
        if native:
            from core import aiodos_native as _an
            options = [_an.resolution_option(key)]
        elif str(key).startswith("comfy_gen:"):
            # Gabarit ComfyUI : petit côté 480 ou 720, au format du ratio (04/12/2026)
            options = [("480p", "480p"), ("720p", "720p")]
        prev = self.cb_res.currentData() or self.cb_res.currentText()
        self.cb_res.blockSignals(True)
        self.cb_res.clear()
        for r in options:
            if isinstance(r, tuple):
                self.cb_res.addItem(r[0], r[1])
            else:
                self.cb_res.addItem(r, r)
        # Restaurer la sélection précédente (par valeur API) ; sinon le défaut du
        # moteur (_ENGINE_DEFAULT_RES, ex. Seedance = 720p), sinon le premier item.
        idx = self.cb_res.findData(prev)
        if idx < 0:
            idx = self.cb_res.findData(_ENGINE_DEFAULT_RES.get(key, ""))
        self.cb_res.setCurrentIndex(max(0, idx))
        self.cb_res.blockSignals(False)
        self.cb_res.setEnabled(key not in _FIXED_RES_ENGINES and not native)

    # ── Distributeur (menu à côté du moteur, 2026-10-04) ──────────────────────

    @staticmethod
    def _gen_is_text_only(key: str) -> bool:
        """Gabarit ComfyUI « texte → vidéo » : les références ne partent pas."""
        if not str(key).startswith("comfy_gen:"):
            return False
        try:
            from core import comfy_gen as _g
            return _g.mode_of(_g.describe(key) or {}) == "t2v"
        except Exception:
            return True

    def _engines_for_dist(self, dist: str) -> list:
        """Les moteurs [(libellé, clé)] du distributeur : ceux du workflow
        storyboard (sequence_engines), et en tête les modèles d'AIODOS, qui
        partent de la description seule pour l'instant (« texte seul »)."""
        try:
            from core import studio_distribution as _sd
            from core import aiodos_native as _an
            from core.engine_caps import sequence_engines
            items = _sd.engines_for(dist, _ENGINES)
            native = [(f"{lbl}  · " + translate("texte seul"), key) for lbl, key in items
                      if _an.is_native(key)]
            # Gabarits de génération ComfyUI : hors de la table des capacités
            # (sequence_engines les écarterait), leur libellé dit déjà t2v / i2v.
            gen = [e for e in items if str(e[1]).startswith("comfy_gen:")]
            plain = [e for e in items if not _an.is_native(e[1]) and e not in gen]
            return native + sequence_engines(plain, use_keyframes=False,
                                             recommended=("seedance-2.0",)) + gen
        except Exception:
            return []

    def _rebuild_engines(self, dist: str):
        """Reconstruit le menu des moteurs pour ce distributeur, en gardant le
        moteur choisi s'il y est encore."""
        items = self._engines_for_dist(dist)
        if not items:
            return
        cur = self._get_model()
        self.cb_model.blockSignals(True)
        try:
            self.cb_model.clear()
            for lbl, key in items:
                self.cb_model.addItem(lbl, key)
            i = self.cb_model.findData(cur)
            self.cb_model.setCurrentIndex(i if i >= 0 else 0)
        finally:
            self.cb_model.blockSignals(False)
        if self._get_model() != cur:
            self._on_engine_changed()

    def _on_distrib_changed(self, _pid: str = ""):
        """Nouveau distributeur : la liste des moteurs suit (30/11/2026), puis
        résolutions et prix relus, options regrisées, estimation recalculée."""
        if _pid and _pid != getattr(self, "_engine_dist", ""):
            self._engine_dist = _pid
            self._rebuild_engines(_pid)
        self._rebuild_res_options(self._get_model())
        # Le même moteur peut changer de chemin (MiniMax H3 : ComfyUI de ce PC ou
        # AIODOS) : le bandeau relit l'état du bon module (constat 04/12/2026).
        _banner = getattr(self, "_external_banner", None)
        if _banner is not None:
            _banner.set_engine(self._get_model())
        self._refresh_distrib()
        try:
            self._refresh_price_estimate()
        except Exception:
            pass

    def _refresh_distrib(self, *_a):
        """Prix du plan courant chez chaque distributeur + options impossibles
        chez celui qui servira le moteur."""
        picker = getattr(self, "_distrib", None)
        if picker is None or not hasattr(self, "cb_res"):
            return
        key = self._get_model()
        try:
            from ui.distrib_picker import availability
            from core.media_provider import get_video_provider
            from api.distrib_probe import needs_probe
            self._distrib_seen = get_video_provider()
            if needs_probe():
                self._start_distrib_probe()
            res = self.cb_res.currentData() or self.cb_res.currentText()
            av = availability(key, res)
            # Aucun distributeur activé ne peut recevoir d'images : l'envoi les
            # retire (_imgs_blocked), et les cases qui en envoient sont grisées.
            self._distrib_images = {"ok": bool(av["ref"]), "why": av["why_ref"]}
            audio = bool(self._audio_cb.isChecked()) if getattr(self, "_audio_cb", None) else True
            picker.refresh(key, res, float(self._get_duration() or 0), audio=audio,
                           engine_label=self.cb_model.currentText().split("  ")[0],
                           avail=av)
            self._apply_distrib_constraints(av)
            # Autre distributeur ou autre moteur : la seed passe-t-elle encore ?
            from ui.seed_reprise import refresh_status as _seed_refresh
            _seed_refresh(self)
        except Exception:
            pass

    def _start_distrib_probe(self):
        """Sondes GRATUITES (api/distrib_probe) : compte fal utilisable ? dépôt
        PiAPI ouvert ? Une seule à la fois ; la précédente est PARQUÉE."""
        # Onglet AFFICHÉ seulement, et jamais hors écran : les harnais créent
        # l'onglet (parfois l'affichent) en mode « offscreen » — la sonde partait
        # alors avec les VRAIES clés de la config, et son fil encore vivant à la
        # destruction de l'onglet faisait avorter le processus (0xC0000409,
        # 04/10/2026). Même garde que la découverte des modèles IA.
        from PyQt6.QtGui import QGuiApplication
        if not self.isVisible() or QGuiApplication.platformName() == "offscreen":
            return
        prev = getattr(self, "_distrib_probe", None)
        if prev is not None and is_running(prev):
            return
        # Réseau coupé : rien n'est retenu, la sonde se relancerait à chaque
        # rafraîchissement — une par minute au plus.
        import time as _time
        if _time.monotonic() - getattr(self, "_distrib_probe_at", -1e9) < 60:
            return
        self._distrib_probe_at = _time.monotonic()
        if prev is not None:
            abandon_thread(prev)
        from api.distrib_probe import FactsProbe, keep_alive
        w = keep_alive(FactsProbe())
        w.done.connect(lambda _f: self._on_distrib_changed())
        self._distrib_probe = w
        w.start()

    def _apply_distrib_constraints(self, av: dict):
        """Grise (et décoche) ce qu'AUCUN distributeur activé ne sait faire, avec
        la raison au survol ; rétablit l'état d'avant dès que c'est possible.

        Demande Matthieu 2026-10-04 : « qu'on ne puisse pas cocher les options
        qui ne sont pas possibles ». En multi-distributeurs, une option que le
        premier ne sait pas faire part chez le suivant : elle reste cochable.
        En mono, seul le premier compte."""
        imgs_ok = bool(av.get("ref"))
        i2v_ok = bool(av.get("i2v"))
        mute_ok = bool(av.get("mute"))
        why_imgs = translate("Aucun distributeur activé ne peut recevoir d'images : "
                             "{why}").format(why=av.get("why_ref", ""))
        why_i2v = translate("Aucun distributeur activé ne propose l'image de début / fin "
                            "sur ce moteur : {why}").format(why=av.get("why_i2v", ""))
        rules = [
            # (case, rangée, autorisé, valeur imposée si interdit, raison)
            (getattr(self, "_mood_ref_cb", None), getattr(self, "_mood_ref_toggle_row", None),
             imgs_ok, False, why_imgs),
            (getattr(self, "_decor_sync_cb", None), getattr(self, "_decor_sync_toggle_row", None),
             imgs_ok, False, why_imgs),
            (getattr(self, "_mood_chain_cb", None), getattr(self, "_mood_chain_toggle_row", None),
             imgs_ok and i2v_ok, False, why_imgs if not imgs_ok else why_i2v),
            (getattr(self, "_raccord_auto_cb", None),
             getattr(self, "_raccord_auto_toggle_row", None),
             imgs_ok and i2v_ok, False, why_imgs if not imgs_ok else why_i2v),
            (getattr(self, "_no_ref_global_cb", None), getattr(self, "_no_ref_global_cb", None),
             imgs_ok, True, why_imgs),
            (getattr(self, "_audio_cb", None), getattr(self, "_audio_toggle_row", None),
             mute_ok, True, translate("Aucun distributeur activé ne permet de couper le "
                                      "son sur ce moteur : {why}").format(
                                          why=av.get("why_mute", ""))),
        ]
        for cb, row, allowed, forced, why in rules:
            if cb is None:
                continue
            forced_before = cb in self._distrib_forced
            if not allowed:
                if not forced_before:
                    # État ET infobulle d'origine, rendus tels quels plus tard.
                    self._distrib_forced[cb] = (cb.isChecked(),
                                                row.toolTip() if row is not None else "")
                if cb.isChecked() != forced:
                    cb.setChecked(forced)
                cb.setEnabled(False)
                if row is not None:
                    row.setToolTip(why)
            elif forced_before:
                prev_checked, prev_tip = self._distrib_forced.pop(cb)
                cb.setEnabled(True)
                if row is not None:
                    row.setToolTip(prev_tip)
                if cb.isChecked() != prev_checked:
                    cb.setChecked(prev_checked)

    def _apply_target_engine(self):
        """Moteur de l'onglet = moteur VISÉ par le projet, celui pour lequel le
        storyboard et ses prompts finaux ont été écrits.

        Appliqué quand ce moteur visé CHANGE (ouverture du projet, nouveau choix
        dans le Scénario) — jamais par-dessus un choix fait ici à la main pour
        le même moteur visé. L'onglet démarrait toujours sur Seedance 2.0 : un
        plan de 30 s écrit pour la 2.5 partait à 15 s (constat 2026-10-03)."""
        try:
            from core import target_engine as _te
            if not _te.has_choice():
                return
            key = _te.get_target_engine()
        except Exception:
            return
        if not key or key == getattr(self, "_target_applied", None):
            return
        idx = self.cb_model.findData(key)
        if idx < 0:
            return       # moteur visé absent du workflow storyboard
        self._target_applied = key
        if idx != self.cb_model.currentIndex():
            self.cb_model.setCurrentIndex(idx)

    def _on_seed_toggle(self, checked: bool):
        if checked:
            self._seed_lock_btn.setText("🔒  ADN visuel — garder pour tous les plans")
        else:
            self._seed_lock_btn.setText("🔓  ADN visuel — aléatoire")
            self._last_seed = None
        self._update_injection_banner()

    def _get_seed(self) -> int | None:
        if not self._seed_lock_btn.isChecked():
            return None
        return self._last_seed

    def prefill_from_seed(self, entry: dict):
        """Reprend un plan de l'Historique : prompt RÉELLEMENT envoyé (qui
        repartira tel quel), réglages d'origine, seed verrouillée, et ce que le
        distributeur en fera — ui/seed_reprise, commun aux deux éditions. La
        seed garde le rendu PROCHE, pas identique (ByteDance ne le garantit pas) ;
        les références du plan d'origine ne sont pas restaurées ici."""
        from ui.seed_reprise import apply_reprise
        apply_reprise(self, entry)


    def _start_davinci_import(self, path: str, shot: dict):
        """Importe le clip dans DaVinci en arrière-plan ; le résultat (ou la vraie
        erreur du pont) s'affiche dans la barre DaVinci du Studio."""
        from davinci.importer import import_clip_async
        from davinci.bridge import translated
        name = os.path.basename(path)

        def _done(ok: bool, err: str, sub_bin: str):
            try:
                if ok:
                    where = f"PANDORA/{sub_bin}" if sub_bin else "PANDORA"
                    self._davinci_bar.show_import_result(True, f"✓ {name} → {where}")
                else:
                    self._davinci_bar.show_import_result(
                        False, translate("Import DaVinci impossible :") + " "
                        + translated(err).split("\n")[0])
            except Exception:
                pass
        import_clip_async(path, shot, _done)

    def _check_davinci_connection(self) -> bool:
        """Returns True if ok to proceed, False if user cancelled."""
        if resolve.is_connected():
            return True
        # Tentative silencieuse avant d'afficher le dialogue — couvre les faux
        # négatifs transitoires (ping raté après un import dans on_finished).
        ok_silent, _ = resolve.connect()
        if ok_silent:
            self._davinci_bar._refresh()
            return True
        reply = QMessageBox.question(
            self, "DaVinci non connecté",
            "Vous n'êtes pas connecté à DaVinci Resolve.\n\n"
            "Voulez-vous tenter la connexion avant de générer ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No |
            QMessageBox.StandardButton.Cancel,
        )
        if reply == QMessageBox.StandardButton.Cancel:
            return False
        if reply == QMessageBox.StandardButton.Yes:
            ok, msg = resolve.connect()
            self._davinci_bar._refresh()
            if not ok:
                from davinci.bridge import translated
                QMessageBox.warning(self, translate("Connexion impossible"), translated(msg))
        return True

    # ── Garde-fou crédit fal.ai ───────────────────────────────────────────────

    def _start_with_credit_check(self):
        from api.billing import BillingCheckWorker, get_cached_balance
        cached = get_cached_balance()
        if cached is not None:
            self._on_billing_result(*cached)
            return
        self.btn_generate.setEnabled(False)
        self.btn_generate.setText("Vérification du solde…")
        self._billing_worker = BillingCheckWorker()
        self._billing_worker.result.connect(self._on_billing_result)
        self._billing_worker.failed.connect(self._on_billing_failed)
        self._billing_worker.start()

    def _on_billing_result(self, balance: float, currency: str):
        self.btn_generate.setEnabled(True)
        self.btn_generate.setText("▶▶  Lancer la file d'attente")
        from api.billing import WARN_THRESHOLD, BLOCK_THRESHOLD, _DASHBOARD_URL
        sym = "$" if currency.upper() == "USD" else currency
        # Mise à jour du label de solde
        if balance <= 1.0:
            color = C['red']
        elif balance < WARN_THRESHOLD:
            color = "#f5c518"
        else:
            color = C['text_dim']
        self._balance_lbl.setText(f"Solde fal.ai : {sym}{balance:.2f}")
        self._balance_lbl.setStyleSheet(
            f"color:{color};font-size:9px;"
            f"font-family:'Consolas',monospace;background:transparent;"
        )
        # Blocage si solde épuisé
        if balance <= BLOCK_THRESHOLD:
            from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout
            from PyQt6.QtGui import QDesktopServices
            from PyQt6.QtCore import QUrl
            dlg = QDialog(self)
            dlg.setWindowTitle("Solde insuffisant — fal.ai")
            dlg.setMinimumWidth(420)
            dlg.setStyleSheet(f"background:{C['bg1']};")
            v = QVBoxLayout(dlg)
            v.setContentsMargins(24, 20, 24, 20)
            v.setSpacing(14)
            ico = QLabel("⛔")
            ico.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ico.setStyleSheet("font-size:36px;background:transparent;")
            v.addWidget(ico)
            title = QLabel("Solde fal.ai insuffisant")
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            title.setStyleSheet(f"color:{C['red']};font-size:15px;font-weight:700;background:transparent;")
            v.addWidget(title)
            msg = QLabel(
                f"Votre solde actuel est de <b>{sym}{balance:.2f}</b>.<br><br>"
                "La génération a été annulée pour éviter un débit imprévu.<br>"
                "Rechargez votre compte fal.ai pour continuer."
            )
            msg.setWordWrap(True)
            msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
            msg.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
            v.addWidget(msg)
            h = QHBoxLayout()
            btn_dash = QPushButton("🔗  Recharger sur fal.ai →")
            btn_dash.setMinimumHeight(36)
            btn_dash.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_dash.setStyleSheet(
                f"QPushButton{{background:{C['accent']};color:#07080f;"
                f"border:none;border-radius:8px;font-size:12px;font-weight:700;padding:0 16px;}}"
                f"QPushButton:hover{{background:#6eded6;}}"
            )
            btn_dash.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(_DASHBOARD_URL)))
            btn_close = QPushButton("Fermer")
            btn_close.setMinimumHeight(36)
            btn_close.setStyleSheet(
                f"QPushButton{{background:{C['bg3']};color:{C['text_secondary']};"
                f"border:1px solid {C['border']};border-radius:8px;font-size:12px;padding:0 16px;}}"
                f"QPushButton:hover{{background:{C['border']};}}"
            )
            btn_close.clicked.connect(dlg.accept)
            h.addWidget(btn_dash)
            h.addWidget(btn_close)
            v.addLayout(h)
            dlg.exec()
            return
        # Avertissement si solde faible
        if balance < WARN_THRESHOLD:
            from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout
            from PyQt6.QtGui import QDesktopServices
            from PyQt6.QtCore import QUrl
            dlg = QDialog(self)
            dlg.setWindowTitle("Solde faible — fal.ai")
            dlg.setMinimumWidth(420)
            dlg.setStyleSheet(f"background:{C['bg1']};")
            v = QVBoxLayout(dlg)
            v.setContentsMargins(24, 20, 24, 20)
            v.setSpacing(14)
            ico = QLabel("⚠️")
            ico.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ico.setStyleSheet("font-size:32px;background:transparent;")
            v.addWidget(ico)
            title = QLabel("Solde fal.ai faible")
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            title.setStyleSheet(f"color:#f5c518;font-size:15px;font-weight:700;background:transparent;")
            v.addWidget(title)
            msg = QLabel(
                f"Votre solde actuel est de <b>{sym}{balance:.2f}</b>.<br><br>"
                "Il reste peu de crédit — une longue génération pourrait dépasser ce solde.<br>"
                "Vérifiez votre compte avant de lancer une série de clips."
            )
            msg.setWordWrap(True)
            msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
            msg.setStyleSheet(f"color:{C['text_secondary']};font-size:12px;background:transparent;")
            v.addWidget(msg)
            h = QHBoxLayout()
            btn_dash = QPushButton("🔗  Voir mon compte fal.ai")
            btn_dash.setMinimumHeight(36)
            btn_dash.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_dash.setStyleSheet(
                f"QPushButton{{background:rgba(245,197,24,0.15);color:#f5c518;"
                f"border:1px solid rgba(245,197,24,0.4);border-radius:8px;"
                f"font-size:12px;font-weight:700;padding:0 16px;}}"
                f"QPushButton:hover{{background:rgba(245,197,24,0.25);}}"
            )
            btn_dash.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(_DASHBOARD_URL)))
            btn_go = QPushButton("▶  Générer quand même")
            btn_go.setMinimumHeight(36)
            btn_go.setStyleSheet(
                f"QPushButton{{background:{C['bg3']};color:{C['text_secondary']};"
                f"border:1px solid {C['border']};border-radius:8px;font-size:12px;padding:0 16px;}}"
                f"QPushButton:hover{{background:{C['border']};}}"
            )
            btn_go.clicked.connect(dlg.accept)
            btn_cancel = QPushButton("Annuler")
            btn_cancel.setMinimumHeight(36)
            btn_cancel.setStyleSheet(
                f"QPushButton{{background:transparent;color:{C['text_dim']};"
                f"border:none;font-size:12px;padding:0 10px;}}"
                f"QPushButton:hover{{color:{C['text_primary']};}}"
            )
            btn_cancel.clicked.connect(dlg.reject)
            h.addWidget(btn_dash)
            h.addWidget(btn_go)
            h.addWidget(btn_cancel)
            v.addLayout(h)
            if not dlg.exec():
                return
        self.start_generation()

    def _on_billing_failed(self, _err: str):
        # Fail-open : on ne bloque pas si l'API billing est inaccessible
        self.btn_generate.setEnabled(True)
        self.btn_generate.setText("▶▶  Lancer la file d'attente")
        self.start_generation()

    def _on_davinci_connection_changed(self, connected: bool):
        self._import_cb.setEnabled(connected)
        if not connected:
            self._import_cb.setChecked(False)
            self._import_cb.setToolTip(translate(
                "Lancez le pont dans DaVinci Resolve (Espace de travail → Scripts "
                "→ seedance_bridge), puis connectez-vous pour activer cette option"))
        else:
            self._import_cb.setChecked(True)
            self._import_cb.setToolTip("")

    def _mood_path_for_shot(self, shot: dict) -> str:
        """Chemin du mood ACTIF d'un plan (même logique que _on_shot_selected) —
        utilisé comme image de FIN (mood du plan suivant) de l'enchaînement des moods."""
        import core.storyboard as _sb
        try:
            data = _sb.load_apercus(shot.get("id", ""))
        except Exception:
            return ""
        all_paths = data.get("paths", []) or []
        ai = data.get("active_idx", 0)
        cand = all_paths[ai] if 0 <= ai < len(all_paths) else ""
        if cand and os.path.isfile(cand):
            return cand
        for p in all_paths:
            if p and os.path.isfile(p):
                return p
        return ""

    def _start_batch_generation(self, shots: list):
        count = len(shots)
        dlg = QMessageBox(self)
        dlg.setWindowTitle(translate("Génération en série"))
        # Qui facture : le distributeur RÉEL du moteur choisi (« fal.ai » était écrit
        # en dur alors que PiAPI servait les plans — constat Matthieu 04/10/2026).
        from core.media_provider import billing_notice
        _audio = bool(self._audio_cb.isChecked()) if getattr(self, "_audio_cb", None) else True
        dlg.setText(
            f"{translate('Vous avez sélectionné')} {count} {translate('plans.')}\n\n"
            + translate("La génération sera lancée en file d'attente — un clip après l'autre.")
            + "\n\n" + billing_notice(self._get_model(), self.cb_res.currentData() or "", _audio)
        )
        dlg.setStandardButtons(
            QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel
        )
        dlg.setDefaultButton(QMessageBox.StandardButton.Cancel)
        if dlg.exec() != QMessageBox.StandardButton.Ok:
            return
        repeat = self._spinbox_repeat.value() if hasattr(self, "_spinbox_repeat") else 1
        expanded = [s for s in shots for _ in range(repeat)]
        self._batch_queue   = expanded
        self._batch_total   = len(expanded)
        self._batch_idx     = 0
        self._is_batch_mode = True
        self._repeat_remaining = 0  # géré par l'expansion de la queue en batch
        self._process_next_batch_shot()

    def _process_next_batch_shot(self):
        if not self._batch_queue:
            return
        shot = self._batch_queue.pop(0)
        self._batch_idx += 1
        self._on_shot_selected(shot)
        self.btn_generate.setText(
            f"▶  Plan {self._batch_idx}/{self._batch_total} en cours…"
        )
        # La file ATTEND le prompt final (composition) avant de lancer : sans cette
        # attente elle partait 120 ms après la sélection, donc par le chemin
        # historique — le MÊME plan aurait donné deux prompts différents selon qu'il
        # est généré à l'unité ou en série (demande Matthieu 2026-07-24 : identique).
        self._await_final_then_generate()

    # Filet : au-delà de cette attente, on génère par le chemin historique plutôt
    # que de bloquer la file (composition lente, API muette…).
    _BATCH_FINAL_TIMEOUT_MS = 90000

    def _await_final_then_generate(self, waited_ms: int = 0):
        from PyQt6.QtCore import QTimer
        if not self._is_batch_mode:
            return   # file annulée pendant l'attente
        # Une composition ÉCHOUÉE ne viendra plus : la file attendait alors les
        # 90 s du filet pour rien (le Live s'arrêtait déjà dessus) — 04/10/2026.
        # Aucune composition ne viendra (automatique décoché, prompt vide, saisie
        # manuelle) : on part tout de suite — l'envoi compose, comme à l'unité.
        if (getattr(self, "_prompt_is_final", False)
                or getattr(self, "_final_assembly_failed", False)
                or getattr(self, "_final_compose_skipped", False)
                or waited_ms >= self._BATCH_FINAL_TIMEOUT_MS):
            QTimer.singleShot(0, self.start_generation)
            return
        if waited_ms % 1050 == 0:
            self._show_batch_wait(waited_ms)
        QTimer.singleShot(150, lambda: self._await_final_then_generate(waited_ms + 150))

    def _show_batch_wait(self, waited_ms: int):
        """La file attend le prompt final du plan : la barre le DIT. Constat Matthieu
        (04/10/2026) : « je n'ai plus de barre de chargement » — elle n'apparaissait
        qu'au lancement de la génération, après jusqu'à 90 s de silence."""
        try:
            if waited_ms == 0:
                self.progress.reset()
                self.progress.setVisible(True)
            self.progress.update(
                0, translate("Plan") + f" {self._batch_idx}/{self._batch_total} — "
                + translate("préparation du prompt final…") + f" ({waited_ms // 1000} s)")
        except Exception:
            pass

    def _refresh_price_estimate(self, *args):
        """Estimation de PRIX (rouge) : nb de plans sélectionnés × durée × prix/s du
        moteur ET de la résolution. Repli 1 plan (durée courante) si aucune sélection.
        Toujours indicatif — voir fal.ai."""
        if not hasattr(self, "_price_lbl"):
            return
        try:
            from core import pricing
            engine_key = self.cb_model.currentData() or self.cb_model.currentText()
            # Durée FACTURÉE = celle que le moteur accepte : un plan de 30 s
            # envoyé à Seedance 2.0 part à 15 s — l'estimation comptait 30 s.
            try:
                from core.target_engine import shot_duration_max
                _cap = float(shot_duration_max(engine_key))
            except Exception:
                _cap = 0.0
            sel = []
            try:
                sel = self._storyboard.get_selected_shots() or []
            except Exception:
                sel = []
            if sel:
                n = len(sel)
                total = 0.0
                for s in sel:
                    try:
                        _d = float(s.get("duration") or 0) or 0.0
                        total += min(_d, _cap) if _cap else _d
                    except (TypeError, ValueError):
                        pass
                if total <= 0:
                    total = n * 5.0
            else:
                n = 1
                try:
                    total = float(self._get_duration() or 5.0)
                except Exception:
                    total = 5.0
            engine_lbl = self.cb_model.currentText()
            res = self.cb_res.currentData() or self.cb_res.currentText()
            _txt = pricing.format_estimate(engine_lbl, engine_key, res, total, n)
            self._price_lbl.setText(_txt)
            self.price_estimate_changed.emit(_txt)
        except Exception:
            pass

    def start_generation(self):
        if not self._is_batch_mode:
            selected = self._storyboard.get_selected_shots()
            if len(selected) > 1:
                self._start_batch_generation(selected)
                return
            # Clip unique — initialise le compteur uniquement au tout premier lancement
            if not hasattr(self, "_repeat_remaining") or self._repeat_remaining <= 0:
                self._repeat_remaining = (
                    self._spinbox_repeat.value()
                    if hasattr(self, "_spinbox_repeat") else 1
                )

        prompt = self.prompt_ta.toPlainText().strip()
        if not prompt:
            QMessageBox.warning(self, "Prompt vide", "Écris un prompt avant de générer !")
            return

        if self._import_cb and self._import_cb.isChecked():
            if not self._check_davinci_connection():
                return

        # WYSIWYG (demande Matthieu 2026-07-24) : quand l'encart contient le prompt
        # FINAL assemblé (sélection de plan → traduction EN + injections écrites),
        # il part TEL QUEL — aucune brique texte n'est réinjectée ici, et api/real
        # saute composition + traduction via params["prompt_is_final"].
        _final_mode = bool(getattr(self, "_prompt_is_final", False))
        from ui.seed_reprise import is_exact as _seed_reprise_exact

        # Retirer [🎵 SOUND DESIGN] AVANT l'assemblage : les suffixes ajoutés en
        # queue (« no subtitles »…) tombaient DANS la section son puis étaient
        # supprimés avec elle par api/real.strip_for_video (qui reste en filet).
        # Le texte son est CAPTURÉ avant le strip → il guide l'audio Seedance via
        # la composition en prose (api/video_prompt, params["sound_notes"]).
        from core.prompt_sections import strip_for_video as _strip_sound, sound_of as _sound_of
        _sound_notes = _sound_of(prompt) or (self._final_sound_notes if _final_mode else "")
        prompt = _strip_sound(prompt) or prompt

        context     = "" if _final_mode else self._casting.get_context()
        full_prompt = (context + prompt) if context else prompt

        # Framing (focale) + MOUVEMENT caméra du storyboard en tête — pour que
        # Seedance respecte le cadrage ET le mouvement (« Fixe » = plan fixe, sinon
        # le modèle dérive souvent en travelling/grue).
        if self._active_shot and not _final_mode:
            # Même vocabulaire complet qu'à l'assemblage (core.shot_terms) : les deux
            # chemins doivent produire les mêmes termes caméra.
            from core.shot_terms import camera_terms
            _cam_bits = camera_terms(self._active_shot)
            if _cam_bits:
                full_prompt = f"{', '.join(_cam_bits)} — {full_prompt}"

        import core.style as style_api
        _style_ref_active = bool(
            getattr(self, "_style_ref_path", "") and os.path.isfile(self._style_ref_path)
        )
        # video_suffix stays active even with a style ref image: text keywords + visual
        # reference are complementary — the image shows the look, the text names it.
        cam_suffix = self._camera_picker.get_suffix()
        # When Image & Son has a camera, use the no-cam variant of the style suffix
        # to avoid duplicate/conflicting camera body references in the prompt.
        video_suffix = (
            style_api.get_video_suffix_no_cam() if cam_suffix
            else style_api.get_video_suffix()
        )

        # Caméra dynamique (mode libre sans shot storyboard)
        if (not _final_mode and hasattr(self, "_dyn_cam_cb") and self._dyn_cam_cb.isChecked()
                and not self._active_shot):
            full_prompt = (
                f"{full_prompt}, change the camera angle every 2 seconds "
                "alternating between several types of shots"
            )
        elif cam_suffix and not _final_mode:
            full_prompt = f"{full_prompt}, {cam_suffix}"

        # Prise de vue réelle — ancrage filmique anti-CGI/3D
        # (ignoré si le style actif couvre déjà le registre live-action)
        _film_anchor_active = hasattr(self, "_film_anchor_cb") and self._film_anchor_cb.isChecked()
        _film_already_covered = style_api.get_style_key() in {"realistic"}
        if _film_anchor_active and not _film_already_covered and not _final_mode:
            full_prompt = (
                f"{full_prompt}, shot on ARRI Alexa 35mm film, photorealistic live action footage, "
                "real human actors, authentic film grain, natural skin texture and pores, "
                "no CGI, no 3D render, no computer animation, no digital art, "
                "organic depth of field, natural practical lighting"
            )

        continuity = self._continuity_bar.build_continuity_prefix()
        if continuity and not _final_mode:
            full_prompt = f"{continuity}\n{full_prompt}"

        audio_on = (
            self._audio_cb.isChecked()
            if (hasattr(self, "_audio_cb") and self._audio_cb)
            else True
        )

        music_on = (
            self._music_cb.isChecked()
            if (hasattr(self, "_music_cb") and self._music_cb)
            else False
        )
        # no_music_suffix is passed separately so it's appended after translate_to_english()
        # — stronger multi-phrase instruction resists Seedance's tendency to add music
        no_music_suffix = (
            "" if music_on
            else "no music, no background music, no soundtrack, no musical score, natural ambient sound only"
        )

        subtitle_on = (
            self._subtitle_cb.isChecked()
            if (hasattr(self, "_subtitle_cb") and self._subtitle_cb)
            else False
        )
        if not subtitle_on and not _final_mode:
            full_prompt = f"{full_prompt}, no subtitles"

        # Build composite reference mosaics — Seedance only
        _is_seedance = self._get_model() in _SEEDANCE_ENGINES
        _sends_refs = _is_seedance or self._get_model() in _REF_IMAGE_ENGINES
        from core.context import get_data_root as _get_data_root
        _ref_dir = os.path.join(_get_data_root(), "seedance_refs")
        _no_ref_global = getattr(self, "_no_ref_global_cb", None) and self._no_ref_global_cb.isChecked()
        # Distributeur qui ne peut recevoir AUCUNE image (sonde api/distrib_probe,
        # ex. PiAPI sans dépôt et sans relais fal) : l'onglet a grisé les cases,
        # le bandeau du distributeur le dit ; ceci couvre aussi le style et les
        # images d'inspiration, qui n'ont pas de case.
        _imgs_blocked = bool(getattr(self, "_distrib_images", None)
                             and self._distrib_images.get("ok") is False)
        if not _sends_refs or _no_ref_global or _imgs_blocked:
            ref_images, ref_image_roles = [], []
        else:
            ref_images, ref_image_roles = self._casting.get_ref_mosaics(output_dir=_ref_dir)
        if (_sends_refs and not _imgs_blocked and hasattr(self, "_style_ref_path")
                and self._style_ref_path and os.path.isfile(self._style_ref_path)):
            ref_images = ref_images + [self._style_ref_path]
            ref_image_roles = ref_image_roles + ["style"]
        # Se référer au mood — le mood validé du plan part comme image de référence
        # (rôle « mood ») pour une cohésion exacte. Seedance uniquement ; silencieux
        # si le plan n'a pas de mood. Chaque plan de la file batch utilise le sien.
        if (_sends_refs and getattr(self, "_mood_ref_cb", None)
                and self._mood_ref_cb.isChecked()
                and getattr(self, "_active_mood_path", "")
                and os.path.isfile(self._active_mood_path)):
            ref_images = ref_images + [self._active_mood_path]
            ref_image_roles = ref_image_roles + ["mood"]
        # Images de RÉFÉRENCE (inspiration) du plan → rôle « reference » : Seedance
        # s'en inspire (ambiance / composition / design) SANS les copier. Max 3,
        # Seedance uniquement ; silencieux si le plan n'en a pas.
        if _sends_refs and self._active_shot and not _imgs_blocked:
            for _rp in (self._active_shot.get("reference_images") or [])[:3]:
                if _rp and os.path.isfile(_rp):
                    ref_images = ref_images + [_rp]
                    ref_image_roles = ref_image_roles + ["reference"]

        # (suffixe qualité « 4K ultra HD, rich detail… » RETIRÉ : mots de qualité
        # génériques interdits par la doctrine des prompts — poussent vers un rendu
        # CGI plastique ; le style vidéo du projet et l'ancrage film suffisent.)
        # Heure du plan → suffixe d'éclairage en anglais, ajouté APRÈS traduction
        # pour que les mots-clés Seedance ne soient pas altérés par Claude Haiku.
        # ⚠ Table UNIQUE (core/prompt_sync.SHOT_TIME_EN) : ce chemin d'envoi en
        # portait une DEUXIÈME copie locale — trouvée par le test du pipeline à
        # l'endroit le 2026-08-09. Trois copies qui divergent = trois éclairages
        # différents pour la même heure selon l'écran qui compose.
        from core.prompt_sync import SHOT_TIME_EN as _SHOT_TIME_EN
        _shot_time = (self._active_shot.get("shot_time") if self._active_shot else "") or ""
        time_suffix = _SHOT_TIME_EN.get(_shot_time, "")

        # Cohérence personnage — uniquement quand des personnages avec image sont présents
        _has_char_ref = "character" in ref_image_roles
        char_consistency_suffix = (
            "exact same person as the reference image, "
            "identical face features, same skin tone, same hair color and style, "
            "same clothing, strict visual consistency"
            if _has_char_ref else ""
        )

        # Fiches d'apparence des personnages du plan (casting) — injectées dans la
        # composition du prompt vidéo en prose anglaise (api/video_prompt) : Seedance
        # ne connaît pas « Jésus » sans sa description physique. Jamais bloquant.
        try:
            from api.video_prompt import (character_notes_for_shot as _vp_notes,
                                          visual_context_for_shot as _vp_context)
            _character_notes = _vp_notes(self._active_shot or {})
            _visual_context = _vp_context(self._active_shot or {})
        except Exception:
            _character_notes = ""
            _visual_context = ""

        # ADN visuel
        seed = self._get_seed()

        # I2V continuité depuis la dernière frame du plan précédent
        i2v_frame = self._continuity_bar.get_i2v_frame()
        # Raccord automatique — force I2V avec la dernière frame du plan précédent
        if not i2v_frame and getattr(self, "_raccord_auto_cb", None) and self._raccord_auto_cb.isChecked():
            _prev = getattr(self._continuity_bar, "_prev_shot", None)
            if _prev:
                _prev_frame = _prev.get("last_frame_path", "")
                if _prev_frame and os.path.isfile(_prev_frame):
                    i2v_frame = _prev_frame

        # Enchaînement des moods (RENDU & AUDIO) — UNIQUEMENT moteurs « image de fin » :
        # plan i = mood i en image de début, mood i+1 (plan suivant de la file) en fin.
        # Le dernier plan n'a pas de suivant → image de début seule.
        mood_end_path = ""
        if getattr(self, "_mood_chain_cb", None) and self._mood_chain_cb.isChecked():
            from core.engine_caps import ENGINE_CAPS as _CAPS
            if _CAPS.get(self._get_model(), {}).get("end_frame"):
                _cur_mood = getattr(self, "_active_mood_path", "")
                if _cur_mood and os.path.isfile(_cur_mood):
                    i2v_frame = _cur_mood   # le mood du plan devient l'image de début
                if self._is_batch_mode and self._batch_queue:
                    _nm = self._mood_path_for_shot(self._batch_queue[0])
                    if _nm and os.path.isfile(_nm):
                        mood_end_path = _nm

        params = {
            "mode":                    "i2v" if i2v_frame else "t2v",
            "prompt":                  full_prompt,
            # Mode FINAL : les briques texte sont DÉJÀ écrites dans le prompt de
            # l'encart → suffixes neutralisés (sinon doublons) ; api/real saute
            # composition + traduction via le flag. La cohérence personnage et
            # l'analyse vision du template restent appliquées à l'envoi (listées
            # dans « Éléments injectés dans le prompt »).
            "prompt_is_final":         _final_mode,
            # Reprise d'un plan de l'Historique, prompt d'origine intact : il part
            # mot pour mot, sans aucun ajout (ui/seed_reprise, 05/10/2026).
            "prompt_exact":            _final_mode and _seed_reprise_exact(self),
            # Dialogues DÉJÀ traduits dans l'encart (mode final) → api/real ne doit
            # pas les retraduire : double passage inutile et texte affiché ≠ envoyé.
            "dialogues_translated":    _final_mode,
            "style_suffix":            "" if _final_mode else video_suffix,
            "no_music_suffix":         "" if _final_mode else no_music_suffix,
            "time_suffix":             "" if _final_mode else time_suffix,
            # Neutralisé en mode final AUSSI : api/real l'ajoute quand _composed est
            # faux (ce qui est le cas ici puisqu'on saute la composition) — il
            # apparaîtrait donc en plus de ce que l'écran montre. En repli
            # traduction, il est déjà écrit dans l'encart (_post_compose_injections).
            "char_consistency_suffix":  "" if _final_mode else char_consistency_suffix,
            "character_notes":          _character_notes,
            "visual_context":           _visual_context,
            "sound_notes":              _sound_notes,
            "creative_suffix":          "" if _final_mode else self._creative.get_creative_suffix(),
            "safety_tolerance_override": str(self._creative.get_safety_tolerance()),
            "model":          self._get_model(),
            "duration":       self._get_duration(),
            "resolution":     (self.cb_res.currentData() or self.cb_res.currentText()),
            "aspect_ratio":   self.cb_ratio.currentText().split(" ")[0],
            "shot_title":     self._active_shot_title,
            # Langue des dialogues du plan (colonne « Langues ») — traduits à
            # l'envoi vers Seedance ; défaut anglais (recommandé).
            "dialogue_lang":  (self._active_shot or {}).get("dialogue_lang", "en"),
            "audio":          audio_on,
            "ref_images":      ref_images,
            "ref_image_roles": ref_image_roles,
            "style_ref_path":  self._style_ref_path if _style_ref_active else "",
            "decor_ref_free":  self._casting.get_decor_ref_free(),
            # Ce que le moteur doit faire de l'image du décor (RENDU & AUDIO).
            # La case « Mode ancré » de la zone Décor reste maîtresse quand elle
            # est DÉCOCHÉE : elle dit déjà « inspiration seulement », et deux
            # réglages qui se contredisent laisseraient l'utilisateur sans
            # explication.
            "decor_ref_mode": ("inspiration"
                               if self._casting.get_decor_ref_free()
                               else self._decor_ref_mode()),
        }
        if seed is not None:
            params["seed"] = seed
        if i2v_frame:
            params["image_path"] = i2v_frame
        if mood_end_path:
            params["end_image_path"] = mood_end_path
        # Prévisualisation 3D du plan (RENDU & AUDIO) : api/real la joint en référence
        # vidéo — jamais en image→vidéo, l'image de départ décidant déjà du cadre.
        if getattr(self, "_previs_cb", None) is not None and self._previs_cb.isChecked():
            try:
                from core import scene3d as _s3d
                _pv = _s3d.previs_for((self._active_shot or {}).get("id", ""))
            except Exception:
                _pv = ""
            if _pv:
                params["previs_video"] = _pv

        self.btn_generate.setEnabled(False)
        self.btn_cancel.setVisible(True)
        self.progress.reset()
        self.progress.setVisible(True)

        _model_key = self._get_model()
        if _model_key == "comfy" or str(_model_key).startswith("comfy_gen:"):
            # Selon « Calcul » (ui/comfy_choice) : ComfyUI de ce PC lancé et attendu
            # s'il le faut (ui/external_autostart), ou AIODOS prêt (mes machines).
            from ui.comfy_choice import ensure_comfy_ready
            _comfy_ok, _comfy_why = ensure_comfy_ready(self)
            if not _comfy_ok:
                self.on_failed(_comfy_why)
                return
        elif str(_model_key).startswith("aiodos:"):
            from core import aiodos_native as _an
            _an_ok, _an_why = _an.ready()
            if not _an_ok:
                self.on_failed(_an_why)
                return
        elif _model_key == "minimax-h3-local":
            from core import h3_local as _h3l
            if not _h3l.ping(_h3l.get_url())[0]:
                from ui.external_autostart import ensure_ready
                if not ensure_ready("h3_local", self):
                    self.on_failed("Serveur MiniMax H3 local injoignable — Paramètres → Modules externes, puis relancez.")
                    return
        if _model_key in _SEEDANCE_ENGINES:
            self._worker = GenerationWorker(params)
            self._worker.finished.connect(self.on_finished)
        else:
            self._worker = _make_ext_worker(_model_key, params)
            if self._worker is None:
                self.on_failed(f"Moteur inconnu : {_model_key}")
                return
            _raw = params.get("prompt", "")
            self._worker.finished.connect(
                lambda r, p=_raw: self.on_finished(_norm_ext_result(r, p))
            )
        self._worker.progress.connect(self.on_progress)
        self._worker.failed.connect(self.on_failed)
        # Distributeur tenté : la fenêtre d'erreur proposera les AUTRES (05/10/2026).
        try:
            from core.media_provider import billing_provider as _bp
            _aud = bool(self._audio_cb.isChecked()) if getattr(self, "_audio_cb", None) else True
            self._attempt_provider = _bp(self._get_model(), self.cb_res.currentData() or "", _aud)
        except Exception:
            self._attempt_provider = ""
        self._worker.start()

    def cancel_generation(self):
        if self._worker:
            # Déconnecter les signaux en premier pour ignorer les émissions tardives
            for sig in ("finished", "failed", "progress"):
                try:
                    getattr(self._worker, sig).disconnect()
                except RuntimeError:
                    pass
            if hasattr(self._worker, "cancel"):
                self._worker.cancel()
            else:
                self._worker.quit()
                abandon_thread(self._worker)
            self._worker = None
        if self._is_batch_mode:
            self._batch_queue.clear()
            self._is_batch_mode = False
        self._repeat_remaining = 0
        self._reset_ui()
        self.progress.setVisible(False)

    def on_progress(self, pct: int, msg: str):
        repeat_total = (
            self._spinbox_repeat.value()
            if hasattr(self, "_spinbox_repeat") else 1
        )
        remaining = getattr(self, "_repeat_remaining", 0)
        if not self._is_batch_mode and repeat_total > 1:
            current = max(1, repeat_total - remaining + 1)
            self.progress.update(pct, f"[{current}/{repeat_total}] {msg}")
        else:
            self.progress.update(pct, msg)

    def _maybe_capture_decor_bg(self, video_path: str, shot: dict):
        """1er plan d'un (décor + axe) : extrait une frame, efface le personnage par
        IA et fige le fond pour les plans suivants du même axe. Sans effet si un fond
        existe déjà pour ce couple, ou si décor/axe manquent."""
        try:
            import core.decor_sync as ds
            decor = shot.get("decor_id") or shot.get("decor_name")
            axis  = shot.get("camera_axis")
            if not decor or not axis or ds.get_synced_bg(decor, axis):
                return
            from core.video_utils import extract_first_frame
            from core.context import get_data_root
            tmp_dir = os.path.join(get_data_root(), "decor_sync", "_frames")
            os.makedirs(tmp_dir, exist_ok=True)
            frame = os.path.join(tmp_dir, f"frame_{shot.get('id', 'x')}.png")
            if not extract_first_frame(video_path, frame):
                return
            from api.nano_banana import CleanBackgroundWorker
            w = CleanBackgroundWorker(frame)
            w.finished.connect(
                lambda path, d=decor, a=axis: ds.set_synced_bg(d, a, path) if path else None)
            w.failed.connect(lambda _e: None)
            if not hasattr(self, "_bg_sync_workers"):
                self._bg_sync_workers = []
            self._bg_sync_workers.append(w)
            w.start()
        except Exception:
            pass

    def on_finished(self, result: dict):
        self.progress.set_done()
        self.progress.update(100, "Vidéo prête !")
        self._reset_ui()
        self._davinci_bar._refresh()

        entry = {**result, "status": "done"}
        save_to_history(entry)
        self.generation_done.emit(entry)

        davinci_msg = ""
        local_path = ""
        _import_checked = bool(self._import_cb and self._import_cb.isChecked())

        # Toujours sauvegarder localement, que le pont soit connecté ou non.
        # L'import DaVinci part ENSUITE hors du thread de l'interface (audit
        # 04/10/2026) : il attendait ici la réponse de Resolve, sans jamais dire
        # pourquoi il échouait. Rangement par séquence + métadonnées du plan.
        self.progress.update(100, "Sauvegarde du clip…")
        shot_title = result.get("shot_title") or self._active_shot_title
        ir = import_result(result, get_output_dir(), shot_title=shot_title,
                           import_to_davinci=False)
        if ir["mock"]:
            if _import_checked:
                davinci_msg = "\n\n◈ Import DaVinci : simulé (mode mock)"
        elif ir["success"]:
            local_path = ir.get("local_path", "")
            # Le fichier rejoint l'entrée d'historique : la Vidéothèque peut
            # alors proposer « Reprendre » sur ce clip.
            try:
                from core.history import note_local_path
                note_local_path(entry, local_path)
            except Exception:
                pass
            # FilmCraft (27/10/2026) : import automatique s'il est ouvert et relié,
            # résultat dans la même barre que DaVinci.
            if local_path:
                try:
                    from ui.filmcraft_ui import send_clip
                    send_clip(local_path, dict(self._active_shot or {}),
                              lambda ok, text: self._davinci_bar.show_import_result(ok, text))
                except Exception:
                    pass
            if _import_checked and local_path:
                davinci_msg = f"\n\n◈ Vidéo sauvegardée — import DaVinci en cours :\n{local_path}"
                self._start_davinci_import(local_path, dict(self._active_shot or {}))
            else:
                davinci_msg = f"\n\n◈ Vidéo sauvegardée :\n{local_path}"
        else:
            davinci_msg = f"\n\n◈ Téléchargement échoué : {ir['error']}"

        # ADN visuel : mémorise le seed utilisé pour les prochaines générations
        seed_used = result.get("seed", 0)
        if seed_used and seed_used > 0:
            self._last_seed = seed_used

        # Alerte GCS si des images de référence n'ont pas pu être uploadées
        _attempted = result.get("ref_images_attempted", 0)
        _sent      = result.get("ref_images_sent", 0)
        _detail    = result.get("gcs_error_detail", "")
        if _attempted > 0 and _sent < _attempted:
            self._gcs_warning.show_warning(sent=_sent, attempted=_attempted, detail=_detail)

        # Extract frames for storyboard thumbnail (first) and raccord continuity (last)
        if local_path and os.path.isfile(local_path) and self._active_shot:
            shot_id = self._active_shot.get("id", "")
            if shot_id:
                try:
                    from core.video_utils import extract_first_frame, extract_last_frame
                    frames_dir = sb_api.frames_dir()
                    os.makedirs(frames_dir, exist_ok=True)

                    # First frame → storyboard thumbnail (image_path), always updated
                    first_path = os.path.join(frames_dir, f"{shot_id}_first_frame.png")
                    updated = dict(self._active_shot)
                    if extract_first_frame(local_path, first_path):
                        updated["image_path"] = first_path

                    # Last frame → raccord continuity
                    last_path = os.path.join(frames_dir, f"{shot_id}_last_frame.png")
                    if extract_last_frame(local_path, last_path):
                        updated["last_frame_path"] = last_path

                    sb_api.save_shot(updated)
                    self._active_shot = updated
                except Exception as _e_frames:
                    # JAMAIS silencieux (audit 2026-07-30) : le clip est payé
                    # et rendu, mais sans image_path/last_frame_path les
                    # raccords et les vignettes cassent au plan suivant —
                    # l'utilisateur doit le voir tout de suite. Le bloc reste
                    # protégé : un échec ici ne doit pas arrêter la file.
                    try:
                        self.progress.set_error(
                            translate("Clip généré, mais frames de raccord "
                                      "non enregistrées : ")
                            + str(_e_frames)[:120])
                    except Exception:
                        pass

        # Synchro décor (même axe) : fige le fond du 1er plan d'un (décor + axe)
        if (local_path and os.path.isfile(local_path) and self._active_shot
                and getattr(self, "_decor_sync_cb", None) and self._decor_sync_cb.isChecked()):
            self._maybe_capture_decor_bg(local_path, self._active_shot)

        # Synchronisation labiale (lip-sync) — post-traitement AVANT d'avancer la file.
        # Quand le toggle est actif et qu'on a une vraie URL fal (pas mock), on recale
        # les lèvres sur la voix (doublage/TTS auto ou audio attaché), puis on avance
        # depuis le callback. Sinon, on avance directement.
        if (local_path and os.path.isfile(local_path) and self._active_shot
                and getattr(self, "_lipsync_cb", None) and self._lipsync_cb.isChecked()):
            _vurl = result.get("video_url", "")
            if _vurl and _vurl.startswith("http") and "mock" not in _vurl:
                self._pending_advance = (result, davinci_msg)
                self._start_shot_lipsync(result, local_path)
                return
        self._advance_after_clip(result, davinci_msg)

    def _advance_after_clip(self, result, davinci_msg):
        """Avance la file batch / les répétitions / affiche le message de fin.
        Appelé directement, ou après l'étape lip-sync (callbacks dédiés)."""
        if self._batch_queue:
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(300, self._process_next_batch_shot)
        elif self._is_batch_mode:
            self._is_batch_mode = False
            self._multi_panel.setVisible(False)
            if hasattr(self, "_multi_seed_lbl"):
                self._multi_seed_lbl.setVisible(False)
            self._edit_zone.setVisible(True)
            self._camera_picker._cb_focal.setEnabled(True)
            self.cb_dur.blockSignals(True)
            if self.cb_dur.itemText(0) == "— s":
                self.cb_dur.removeItem(0)
            self.cb_dur.blockSignals(False)
            self.btn_generate.setText("▶▶  Lancer la file d'attente")
            QMessageBox.information(
                self, f"✓ {self._batch_total} clips générés",
                f"Génération en série terminée !\n\n{self._batch_total} clips générés avec succès."
            )
        elif getattr(self, "_repeat_remaining", 0) > 0:
            self._repeat_remaining -= 1
            repeat_total = (
                self._spinbox_repeat.value()
                if hasattr(self, "_spinbox_repeat") else 1
            )
            if self._repeat_remaining > 0:
                repeat_done = repeat_total - self._repeat_remaining + 1
                self.progress.update(0, f"Répétition {repeat_done}/{repeat_total}…")
                from PyQt6.QtCore import QTimer
                QTimer.singleShot(300, self.start_generation)
            else:
                self._repeat_remaining = 0
                QMessageBox.information(
                    self, "✓ Génération terminée",
                    f"{repeat_total} clip{'s' if repeat_total > 1 else ''} généré{'s' if repeat_total > 1 else ''} avec succès !\n\n"
                    f"Modèle : {result['model']}\n"
                    f"Durée : {result['duration']}s · {result['resolution']}\n"
                    f"Crédits : {result['credits_used']}"
                    + davinci_msg
                )
        else:
            self._repeat_remaining = 0
            QMessageBox.information(
                self, "✓ Génération terminée",
                f"Clip généré avec succès !\n\n"
                f"Modèle : {result['model']}\n"
                f"Durée : {result['duration']}s · {result['resolution']}\n"
                f"Crédits : {result['credits_used']}"
                + davinci_msg
            )

    def _start_shot_lipsync(self, result: dict, local_path: str):
        """Lance la resynchronisation labiale du plan courant (worker dédié).
        Audio = override manuel du plan, sinon TTS auto depuis le dialogue."""
        from api.shot_lipsync import ShotLipSyncWorker
        from core.worker import abandon_thread
        # Parquer un worker précédent (anti-segfault) avant de réassigner.
        _prev = getattr(self, "_shot_lipsync_worker", None)
        if _prev is not None:
            abandon_thread(_prev)
            self._shot_lipsync_worker = None
        engine = ""
        if getattr(self, "_lipsync_engine_combo", None):
            engine = self._lipsync_engine_combo.currentData() or ""
        self.progress.setVisible(True)
        self.progress.update(0, "Synchronisation labiale…")
        self._shot_lipsync_worker = ShotLipSyncWorker(
            shot=self._active_shot,
            video_url=result.get("video_url", ""),
            output_dir=get_output_dir(),
            engine=engine,
        )
        self._shot_lipsync_worker.progress.connect(
            lambda pct, msg: self.progress.update(pct, msg)
        )
        self._shot_lipsync_worker.done.connect(self._on_shot_lipsync_done)
        self._shot_lipsync_worker.failed.connect(self._on_shot_lipsync_failed)
        self._shot_lipsync_worker.start()

    def _on_shot_lipsync_done(self, shot_id: str, video_path: str, audio_path: str):
        """Clip lip-synced prêt (sauvé dans le dossier de sortie) → avance la file."""
        from core.worker import abandon_thread
        w = getattr(self, "_shot_lipsync_worker", None)
        if w is not None:
            abandon_thread(w)
            self._shot_lipsync_worker = None
        result, davinci_msg = getattr(self, "_pending_advance", (None, ""))
        if video_path and os.path.isfile(video_path):
            davinci_msg = f"{davinci_msg}\n\n👄 Lèvres synchronisées :\n{video_path}"
        if result is not None:
            self._advance_after_clip(result, davinci_msg)

    def _on_shot_lipsync_failed(self, shot_id: str, error: str):
        """Échec lip-sync : on garde le clip original et on avance quand même la file."""
        from core.worker import abandon_thread
        w = getattr(self, "_shot_lipsync_worker", None)
        if w is not None:
            abandon_thread(w)
            self._shot_lipsync_worker = None
        result, davinci_msg = getattr(self, "_pending_advance", (None, ""))
        if result is not None:
            self._advance_after_clip(result, f"{davinci_msg}\n\n⚠ Lip-sync échoué : {error}")

    def on_failed(self, error: str):
        self.progress.set_error(error)
        self._reset_ui()
        entry = {
            "mode":         "t2v",
            "prompt":       self.prompt_ta.toPlainText().strip(),
            "status":       "error",
            "error":        error,
            "generated_at": datetime.now().isoformat(),
        }
        save_to_history(entry)
        self.generation_done.emit(entry)
        retry_shots: list = []
        if self._is_batch_mode:
            done = self._batch_idx - 1
            remaining = len(self._batch_queue)
            # Le plan en échec PUIS ceux qui restaient : ce que « Réessayer avec »
            # relance si l'on choisit un autre distributeur.
            retry_shots = ([self._active_shot] if getattr(self, "_active_shot", None) else []) \
                + list(self._batch_queue)
            self._batch_queue.clear()
            self._is_batch_mode = False
            self._multi_panel.setVisible(False)
            if hasattr(self, "_multi_seed_lbl"):
                self._multi_seed_lbl.setVisible(False)
            self._edit_zone.setVisible(True)
            self._camera_picker._cb_focal.setEnabled(True)
            self.cb_dur.blockSignals(True)
            if self.cb_dur.itemText(0) == "— s":
                self.cb_dur.removeItem(0)
            self.cb_dur.blockSignals(False)
            self.btn_generate.setText("▶▶  Lancer la file d'attente")
            title = "Erreur — génération en série interrompue"
            text = (f"Erreur sur le plan {self._batch_idx}/{self._batch_total} :\n\n{error}\n\n"
                    f"{done} clip(s) généré(s) avant l'erreur. {remaining} plan(s) annulé(s).")
        else:
            title, text = "Erreur de génération", error
        pid = self._ask_retry(title, text)
        if pid:
            self._retry_with(pid, retry_shots)

    def _ask_retry(self, title: str, text: str) -> str:
        """Fenêtre d'erreur UNIQUE, avec un bouton par autre distributeur capable
        de faire le plan (demande Matthieu du 05/10/2026 : pas de bascule
        automatique, mais l'option dans le message). Rend l'id choisi ou ""."""
        try:
            from ui.generation_error_dialog import alternatives, show
            _aud = bool(self._audio_cb.isChecked()) if getattr(self, "_audio_cb", None) else True
            # Longueur du prompt RÉELLEMENT envoyé (suffixes compris), notée par
            # api/real.py ; à défaut, celle du champ.
            _sent = getattr(getattr(self, "_worker", None), "params", None) or {}
            _plen = int(_sent.get("_sent_prompt_len")
                        or len(self.prompt_ta.toPlainText().strip()))
            choices = alternatives(self._get_model(), self.cb_res.currentData() or "",
                                   float(self._get_duration() or 0), audio=_aud,
                                   exclude=getattr(self, "_attempt_provider", ""),
                                   prompt_len=_plen)
            return show(self, text, choices, title=title)
        except Exception:
            QMessageBox.critical(self, title, text)
            return ""

    def _retry_with(self, pid: str, retry_shots: list):
        """Met `pid` en tête de l'ordre (comme le menu Distributeur) et relance :
        la file à partir du plan en échec, ou le plan seul."""
        from PyQt6.QtCore import QTimer
        try:
            from core.config import load_config, save_config
            from core.media_provider import promote_in_config
            save_config(promote_in_config(load_config(), pid))
            self._on_distrib_changed()
        except Exception:
            pass
        if retry_shots:
            self._batch_queue = list(retry_shots)
            self._batch_total = len(retry_shots)
            self._batch_idx = 0
            self._is_batch_mode = True
            self._repeat_remaining = 0
            QTimer.singleShot(0, self._process_next_batch_shot)
        else:
            QTimer.singleShot(0, self.start_generation)

    def _on_enhance(self):
        prompt = self.prompt_ta.toPlainText().strip()
        if not prompt:
            QMessageBox.warning(self, "Prompt vide", "Écris un prompt à améliorer !")
            return
        self._btn_enhance.setEnabled(False)
        if hasattr(self._btn_enhance, "_loading"):
            self._btn_enhance._loading.setVisible(True)
        self._enhance_worker = EnhanceWorker(prompt)
        self._enhance_worker.finished.connect(self._on_enhance_done)
        self._enhance_worker.failed.connect(self._on_enhance_failed)
        self._enhance_worker.start()

    def _on_enhance_done(self, enhanced: str):
        self.prompt_ta.setPlainText(enhanced)
        self._btn_enhance.setEnabled(True)
        if hasattr(self._btn_enhance, "_loading"):
            self._btn_enhance._loading.setVisible(False)

    def _on_enhance_failed(self, error: str):
        self._btn_enhance.setEnabled(True)
        if hasattr(self._btn_enhance, "_loading"):
            self._btn_enhance._loading.setVisible(False)
        QMessageBox.warning(self, "Amélioration impossible", error)

    def _reset_ui(self):
        self.btn_generate.setEnabled(True)
        self.btn_generate.setText("▶▶  Lancer la file d'attente")
        self.btn_cancel.setVisible(False)

    def refresh(self):
        self._casting.refresh()
        self._storyboard.refresh()
        self._davinci_bar._refresh()
        self._camera_picker.refresh()
        self._refresh_style_badge()

    def _open_output_folder(self):
        from core.config import get_output_dir
        import subprocess as _sp
        folder = get_output_dir()
        os.makedirs(folder, exist_ok=True)
        _sp.Popen(["explorer", folder])

    def _open_manual_tarifs(self):
        from ui.dialog_user_manual import UserManualDialog
        UserManualDialog(self.window(), start_section=13).exec()

    def _refresh_style_badge(self):
        import core.style as style_api
        no_audio = style_api.is_no_audio()
        self._refresh_prompt_preview()
        if hasattr(self, "_audio_toggle_row") and self._audio_toggle_row:
            self._audio_toggle_row.setEnabled(not no_audio)
            if no_audio and self._audio_cb:
                self._audio_cb.setChecked(False)
        if hasattr(self, "_music_toggle_row") and self._music_toggle_row:
            self._music_toggle_row.setEnabled(not no_audio)
            if no_audio and self._music_cb:
                self._music_cb.setChecked(False)
        if hasattr(self, "_import_cb") and self._import_cb:
            self._import_cb.setEnabled(not no_audio)
            if no_audio:
                self._import_cb.setChecked(False)

    def _on_film_style_changed(self, idx: int):
        pass  # combo supprimé — plus utilisé

    def _set_style_ref_image(self, path: str):
        self._style_ref_path = path
        has = bool(path and os.path.isfile(path))
        if has:
            pix = QPixmap(path).scaled(
                152, 132,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self._style_ref_thumb.setPixmap(pix)
        else:
            self._style_ref_thumb.setPixmap(QPixmap())
        self._style_ref_clear_btn.setVisible(has)
        self._update_injection_banner()

    def _on_style_gallery(self):
        from ui.dialog_style_gallery import StyleGalleryDialog
        dlg = StyleGalleryDialog(self, current_style_key="", current_ref_image=self._style_ref_path)
        if dlg.exec() == StyleGalleryDialog.DialogCode.Accepted:
            chosen = dlg.result_path()
            self._set_style_ref_image(chosen)

    def _on_style_ref_clear(self):
        self._set_style_ref_image("")
