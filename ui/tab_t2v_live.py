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
# Live : téléchargement local du clip généré via le module NEUTRE core.download
# (jamais davinci.* ici — sinon tout le pont DaVinci entre dans le graphe
# d'import du Live ; le pont scène du Live est Resolume).
from core.download import download_result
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
    # Flux 3 (BFL, fal 2026-08-04) : audio natif, 5-20 s, pas d'images de
    # référence. Brouillon $0.06/s pour trier avant d'affiner.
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
    # Flux 3 : un seul worker pour les deux paliers — « draft » = brouillon
    # $0.06/s (720p), jeton d'affinage conservé dans le résultat.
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
        "veo-3.1":         Veo3Worker,
        "veo-3.1-fast":    Veo3Worker,
        "veo-3.1-lite":    Veo3Worker,
        "kling-v3-pro":    KlingWorker,
        "kling-o3-4k":     KlingO3Worker,
        "kling-o3-pro":    KlingO3ProWorker,
        "kling-o3-standard": KlingO3StandardWorker,
        "happy-horse-1.0": HappyHorseWorker,
        "pixverse-v6":     PixVerseV6Worker,
        "sora-2":          Sora2Worker,
        "sora-2-pro":      Sora2Worker,
        "wan-3.0":         Wan30Worker,
        "magi-2":          Magi2Worker,
        "ltx-2.3":         LTX23Worker,
        "gemini-omni-flash-1.1": GeminiOmniFlash11Worker,
        "grok-video-1.5":  GrokVideo15Worker,
        "flux-3":          Flux3Worker,
        "flux-3-draft":    Flux3Worker,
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


def _shot_frame_path(shot: dict, kind: str = "last") -> str:
    """Chemin d'une frame RENDUE d'un plan (kind = 'last' | 'first').

    Priorité au champ persisté (last_frame_path / image_path) ; à défaut, on
    retrouve le fichier par CONVENTION de nom {id}_{kind}_frame.png dans
    <data_root>/storyboard/frames/. Auto-réparation : si une édition/re-découpage
    a effacé le champ du plan, la frame sur disque reste la source fiable — la
    vignette et le raccord la retrouvent quand même. Renvoie "" si rien."""
    field = "last_frame_path" if kind == "last" else "image_path"
    p = shot.get(field, "") or ""
    if p and os.path.isfile(p):
        return p
    try:
        import core.storyboard as _sbf
        c = os.path.join(_sbf.frames_dir(),
                         f"{shot.get('id', '')}_{kind}_frame.png")
        return c if os.path.isfile(c) else ""
    except Exception:
        return ""


import core.decors as dec_api
import core.camera_prefs as cam_prefs
from core.camera_data import build_camera_prompt_suffix


# ── Thumb card ────────────────────────────────────────────────────────────────

class _ThumbCard(QFrame):
    toggled = pyqtSignal(bool)

    _SZ  = 80
    _IMG = 56

    def __init__(self, item_id: str, name: str, image_path: str = "", badge: str = "?",
                 overlay_text: str = "", last_frame_path: str = "", on_clear_frame=None):
        super().__init__()
        self._id       = item_id
        self._selected = False
        self.setFixedSize(self._SZ, self._SZ + 22)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(3)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Vignette : la DERNIÈRE frame rendue (raccord) prime sur la 1re frame /
        # décor quand elle existe → on voit dans le Conducteur le résultat réel du
        # plan exporté (et on peut repérer un plan qui a dérivé pour l'effacer).
        _has_last = bool(last_frame_path and os.path.isfile(last_frame_path))
        _img_src  = last_frame_path if _has_last else image_path

        self._img = QLabel()
        self._img.setFixedSize(self._IMG, self._IMG)
        self._img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if _img_src and os.path.isfile(_img_src):
            pix = QPixmap(_img_src).scaled(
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

        # Croix (rectangle rouge, haut-droite) : n'apparaît que si le plan a une
        # dernière frame rendue. Cliquer = effacer cette frame → le plan suivant
        # repart de son mood à la régénération (casse la dérive du raccord). Le
        # QPushButton capte le clic → ne déclenche PAS la sélection de la carte.
        if _has_last and callable(on_clear_frame):
            self._clear_btn = QPushButton("✕", self)
            self._clear_btn.setFixedSize(16, 16)
            self._clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self._clear_btn.setToolTip(translate(
                "Supprimer la dernière frame de ce plan "
                "(repart du mood à la régénération)"))
            self._clear_btn.setStyleSheet(
                "QPushButton{background:rgba(255,79,106,0.88);color:#fff;border:none;"
                "border-radius:4px;font-size:10px;font-weight:900;padding:0;}"
                f"QPushButton:hover{{background:{C['red']};}}")
            self._clear_btn.clicked.connect(lambda: on_clear_frame(self._id))
            self._clear_btn.move(self._SZ - 19, 3)
            self._clear_btn.raise_()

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

        # Live : pas de section « Décors » ici (widgets conservés mais masqués pour
        # ne pas casser les références internes ; les décors n'ont pas de sens en Live).
        self._decor_toggle.setVisible(False)
        self._no_decor_ref_cb.setVisible(False)
        decor_content.setVisible(False)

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
        # Séquence que CETTE bande représente. core.storyboard.set_namespace est un
        # état GLOBAL de module : le Sound Design Live l'écrit avec SON mode à lui
        # (ui/tab_sound_design_live.py) et ne le restaure pas. La bande lisait donc
        # parfois une autre séquence que celle affichée — d'où des plans qui
        # disparaissent, et un raccord qui remonte au mauvais plan précédent.
        # Bug rapporté par Matthieu le 2026-07-27, avec son propre contournement
        # comme preuve : changer d'onglet et revenir rappelle showEvent, qui
        # repose le namespace et fait réapparaître les plans.
        # On ADOPTE la séquence active à la construction plutôt que d'en imposer
        # une : le propriétaire la précise juste après, et une bande construite
        # dans un autre contexte continue de lire ce qu'elle doit lire.
        try:
            self._ns = sb_api.get_namespace() or "live_seq_live"
        except Exception:
            self._ns = "live_seq_live"

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        lay.addWidget(section_label("Conducteur"))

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

    def set_namespace(self, ns: str):
        """Fixe la séquence que cette bande représente (« live_seq_live/mapping »)."""
        self._ns = ns or "live_seq_live"

    def _pin_ns(self):
        """Réaffirme le namespace de CETTE bande avant tout accès au storyboard.

        Défensif et volontairement répété : n'importe quel autre onglet peut
        l'avoir déplacé entre deux actions, sans prévenir et sans le restaurer.
        """
        try:
            sb_api.set_namespace(self._ns)
        except Exception:
            pass

    def _load_shots(self):
        self._pin_ns()
        while self._hbox.count():
            it = self._hbox.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
        self._shot_cards.clear()
        self._shots_meta.clear()

        shots = sb_api.list_shots()
        if not shots:
            lbl = QLabel(translate("Aucun plan — génère le découpage depuis le Conducteur."))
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

            # Vignette : 1re frame rendue (champ OU convention) → décor en repli.
            # Dernière frame rendue (champ OU convention) → prime dans _ThumbCard.
            img_path = (_shot_frame_path(shot, "first")
                        or decor_imgs.get(shot.get("decor_id", ""), ""))
            last_fp  = _shot_frame_path(shot, "last")

            overlay = f"Plan {num}\n{i + 1} sur {total}"

            card = _ThumbCard(shot["id"], title or badge, img_path, badge,
                              overlay_text=overlay,
                              last_frame_path=last_fp,
                              on_clear_frame=self._clear_last_frame)
            card.toggled.connect(
                lambda sel, sid=shot["id"]: self._on_shot_toggled(sid, sel)
            )
            self._shot_cards[shot["id"]] = card
            self._shots_meta[shot["id"]] = shot
            self._hbox.addWidget(card)
        self._hbox.addStretch()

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

    def _clear_last_frame(self, shot_id: str):
        """Croix rouge sur la vignette : VIDE les frames rendues du plan (dernière ET
        première) → la vignette repasse au badge « plus d'image » et le raccord ne
        réutilise plus RIEN (le plan suivant repart de son mood à la régénération,
        ce qui casse la dérive cumulative). Retire les références du plan ET supprime
        les fichiers de frames — sinon la récupération par convention les rappellerait
        aussitôt. Les frames sont réécrites à la prochaine génération du plan."""
        # Sans ce pin, get_shot/save_shot travailleraient sur la séquence d'un AUTRE
        # onglet : la vignette semblait effacée mais l'écriture partait ailleurs, et
        # la bande se rechargeait sur la mauvaise liste.
        self._pin_ns()
        shot = sb_api.get_shot(shot_id) or self._shots_meta.get(shot_id)
        # Peut exister par convention même si les champs sont vides → on tente quand même.
        if shot:
            shot = dict(shot)
            shot["last_frame_path"] = ""
            shot["image_path"]      = ""
            sb_api.save_shot(shot)
            self._shots_meta[shot_id] = shot
        # Suppression des fichiers de frames (convention) — la seule vraie source.
        try:
            _fd = sb_api.frames_dir()
            for _k in ("last", "first"):
                _p = os.path.join(_fd, f"{shot_id}_{_k}_frame.png")
                if os.path.isfile(_p):
                    os.remove(_p)
        except OSError:
            pass
        self.refresh()   # la vignette repasse au badge #N, la croix disparaît


# (Live : pas de barre DaVinci — le pont scène du Live est Resolume, pas DaVinci.)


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
        self._title_lbl = QLabel("Plan précédent")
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
        # Doublon avec « Raccord automatique » (RENDU & AUDIO) → masqué. La barre
        # reste purement informative (« Raccord depuis : Plan X » + aperçu).
        self._cb.setVisible(False)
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
        # Facteur d'étirement RETIRÉ (2026-07-27) : la case est masquée en
        # permanence (doublon de « Raccord automatique » dans RENDU & AUDIO), mais
        # son item de layout gardait le stretch et écartait l'icône de la vignette
        # — mesuré à 456 px et 910 px dans une barre de 1400. D'où deux widgets
        # flottant au milieu du vide, sans rien pour les expliquer.
        i2v_inner.addWidget(self._i2v_cb)
        self._i2v_cb.setVisible(False)

        self._i2v_thumb = QLabel()
        self._i2v_thumb.setFixedSize(36, 20)
        self._i2v_thumb.setScaledContents(True)
        self._i2v_thumb.setStyleSheet(
            f"border:1px solid rgba(124,107,255,0.4);border-radius:3px;background:transparent;"
        )
        self._i2v_thumb.setVisible(False)
        i2v_inner.addWidget(self._i2v_thumb)

        # La vignette seule ne disait pas ce qu'elle montrait.
        self._i2v_caption = QLabel(translate("dernière frame du plan précédent"))
        self._i2v_caption.setStyleSheet(
            f"color:{C['text_dim']};font-size:10px;background:transparent;border:none;"
        )
        i2v_inner.addWidget(self._i2v_caption)
        i2v_inner.addStretch(1)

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

        self.setVisible(True)

    def build_continuity_prefix(self) -> str:
        """Returns an English raccord context prefix for the Seedance prompt, or ''."""
        if not self._cb.isChecked() or not self._prev_shot:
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


class _LiveFinalPromptWorker(QThread):
    """Compose le prompt final Live, avec repli déterministe garanti.

    `done` et jamais `finished` : `finished` masquerait le signal natif de QThread.

    Le repli n'est pas une option de secours mais la moitié du contrat : si l'IA
    est indisponible, refusée par le contrôle de barre, ou sans clé, le plan doit
    quand même partir — sur l'assemblage déterministe, exactement comme avant ce
    chantier. Une seule chose est interdite : ne rien émettre. Une branche muette
    laisserait la barre de chargement affichée pour toujours.
    """

    done = pyqtSignal(str, bool, str)   # (prompt_final, composé, raison_si_repli)

    def __init__(self, prompt: str, ctx: dict):
        super().__init__()
        self._prompt = prompt or ""
        # Copie : le contexte de l'UI peut changer pendant que le thread tourne.
        self._ctx = dict(ctx or {})

    def _repli(self, why: str):
        """Traduction + assemblage déterministe — le chemin d'avant le chantier."""
        try:
            from core.lang import translate_to_english
            body = translate_to_english(self._prompt) or self._prompt
        except Exception:
            body = self._prompt
        try:
            from core.live_prompt import assemble
            out, _ = assemble(body, engine_key=self._ctx.get("engine", ""),
                              mode=self._ctx.get("mode", "live"))
        except Exception:
            out = body
        self.done.emit(out or body, False, why)

    def run(self):
        try:
            from core import ai_provider
            _ke = ai_provider.key_error(task="video_prompt")
            if _ke:
                # Pas de clé : inutile de payer un aller-retour pour l'apprendre.
                self._repli(_ke)
                return
        except Exception:
            pass
        try:
            import api.live_video_prompt as _lvp
            out = _lvp.compose(
                self._prompt,
                engine=self._ctx.get("engine", ""),
                mode=self._ctx.get("mode", "live"),
                style_suffix=self._ctx.get("style_suffix", ""),
                surface=self._ctx.get("surface_text", ""),
                bpm=self._ctx.get("bpm", 0.0),
                beats=self._ctx.get("beats", 8),
                duration=self._ctx.get("duration", ""),
                extras=self._ctx.get("extras_text", []),
            )
            if out:
                self.done.emit(out, True, "")
                return
            # LAST_COMPOSE_ERROR est un global de module : le lire IMMÉDIATEMENT
            # après le retour, avant qu'une autre composition ne l'écrase.
            self._repli(_lvp.LAST_COMPOSE_ERROR
                        or "le moteur a renvoyé une prose refusée par le contrôle "
                           "de barre")
        except Exception as exc:
            self._repli(str(exc)[:200])


# ── Tab T2V ───────────────────────────────────────────────────────────────────

class TabT2V(QScrollArea):
    generation_done = pyqtSignal(dict)
    # Texte d'estimation de prix (sélection × durée × grille du distributeur) —
    # relayé par LiveStudioWidget dans le bandeau fixe SOUS les onglets, toujours
    # visible sans scroller (demande Matthieu 2026-07-16, parité Cinéma).
    price_estimate_changed = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._worker = None
        self._enhance_worker = None
        self._active_shot_title: str = ""
        self._active_shot: dict | None = None
        self._batch_queue:   list[dict] = []
        self._batch_total:   int        = 0
        self._batch_idx:     int        = 0
        self._is_batch_mode: bool       = False
        self._last_seed:     int | None = None

        container = QWidget()
        self.setWidget(container)
        lay = QVBoxLayout(container)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(16)

        lay.addWidget(HelpBlock("Générer depuis Séquences — loops & mapping", [
            "▸ Séquence : choisissez Séquences Live ou Séquences Mapping, puis cliquez un plan pour pré-remplir prompt et durée.",
            "▸ File d'attente : Ctrl+clic pour cocher plusieurs plans et les générer à la suite.",
            "▸ Mapping : la façade du bâtiment part en référence ; rendu de nuit, noirs purs, caméra verrouillée — automatiques.",
            "▸ Raccords : générez d'abord les Moods de tous les plans — chaque clip va du mood du plan au mood du plan suivant.",
            "▸ Références : template de style + façade dans « Choisir les références » ; performers dans « Éléments récurrents ».",
            "▸ ADN visuel : verrouillez le seed pour garder la même identité visuelle sur toute la séquence.",
            "▸ Sortie : les clips arrivent dans la Vidéothèque et dans le dossier vidéos du projet.",
            "▸ Mode mock : sans clé fal.ai, la génération est simulée localement (aucun crédit consommé).",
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

        # (Le titre est porté par l'en-tête repliable — voir _btn_style_toggle.)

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

        # Bouton "Template de style" — RETIRÉ de l'affichage côté Live le 2026-07-26
        # (demande Matthieu) : la seule référence d'ambiance qui a du sens ici est la
        # FAÇADE du bâtiment. Widget vivant et caché, son état reste lu à l'envoi.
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
        self._btn_style_gallery.setParent(self)
        self._btn_style_gallery.hide()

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

        # ── Façade du bâtiment (mapping) — sous le template de style ──────────
        _bref_sep = QFrame()
        _bref_sep.setFixedHeight(1)
        _bref_sep.setStyleSheet(f"background:{C['border']};")
        _fs_outer.addWidget(_bref_sep)
        _bref_title = QLabel("Façade du bâtiment (mapping)")
        _bref_title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        _bref_title.setStyleSheet(
            f"color:{C['accent']};font-size:11px;font-weight:700;"
            f"background:transparent;border:none;")
        _fs_outer.addWidget(_bref_title)
        self._bref_row = QHBoxLayout()
        self._bref_row.setSpacing(8)
        self._bref_row.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        _fs_outer.addLayout(self._bref_row)
        self._refresh_bref()
        # Verrouillage au masque de façade : garantie 100 % (multiplication
        # ffmpeg par le masque BiRefNet) — option, car le noir hors silhouette
        # est alors BRÛLÉ dans le fichier (plus de recadrage libre dans Resolume)
        self._facade_lock_cb = QCheckBox(
            "▦  Verrouiller les clips au masque de façade (noir hors silhouette)")
        self._facade_lock_cb.setToolTip(
            "Après chaque génération Mapping : tout ce qui dépasse la silhouette "
            "du bâtiment est rendu noir pur dans le clip final (garanti à 100 %). "
            "Nécessite une façade isolée sur fond noir (BiRefNet).")
        self._facade_lock_cb.setStyleSheet(
            f"QCheckBox{{color:{C['text_dim']};font-size:10px;background:transparent;spacing:5px;}}"
            f"QCheckBox:hover{{color:{C['text_secondary']};}}"
            f"QCheckBox::indicator{{width:13px;height:13px;border:1px solid {C['border']};"
            f"border-radius:3px;background:{C['bg1']};}}"
            f"QCheckBox::indicator:checked{{background:{C['accent']};border-color:{C['accent']};}}")
        _lock_row = QHBoxLayout()
        _lock_row.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        _lock_row.addWidget(self._facade_lock_cb)
        _fs_outer.addLayout(_lock_row)
        # Confinement des keyframes : mood masqué (noir hors silhouette) AVANT
        # l'envoi. Historiquement TOUJOURS appliqué — mais l'audit du
        # 2026-07-30 a montré qu'il ne faisait en réalité RIEN (façade RGBA à
        # fond transparent refusée sans un mot) : les bons rendus récents
        # étaient DE FAIT sans masque. Le masque réparé, on ne le rallume pas
        # dans le dos de l'utilisateur : case DÉCOCHÉE par défaut
        # (= comportement récent), en attendant la décision de Matthieu sur le
        # défaut. Si elle tombe, changer AUSSI l'assertion du harnais
        # (confinement_facade_debrayable_et_annonce).
        self._facade_mask_cb = QCheckBox(
            "▦  Confiner les keyframes au masque de façade (noir hors silhouette)")
        self._facade_mask_cb.setToolTip(
            "Avant chaque envoi Mapping : le Mood servant d'image-clé est "
            "masqué à la silhouette du bâtiment (copie en cache, le Mood "
            "reste intact à l'écran). Nécessite une façade isolée sur fond "
            "noir ou transparent (BiRefNet).")
        self._facade_mask_cb.setStyleSheet(self._facade_lock_cb.styleSheet())
        _mask_row = QHBoxLayout()
        _mask_row.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        _mask_row.addWidget(self._facade_mask_cb)
        _fs_outer.addLayout(_mask_row)
        # L'encart d'envoi annonce l'état du confinement → le tenir à jour.
        self._facade_mask_cb.stateChanged.connect(self._refresh_prompt_preview)
        self._facade_lock_cb.stateChanged.connect(self._refresh_prompt_preview)

        # ── En-tête repliable (replié par défaut : gagne de la place si inutilisé) ──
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
        lay.addWidget(self._btn_style_toggle)
        lay.addWidget(self._film_style_frame)

        # ── État de l'assemblage du prompt final (parité Cinéma, 2026-07-26) ──
        # `_prompt_is_final` dit si l'encart contient le prompt RÉELLEMENT envoyé
        # (anglais, composé, injections écrites) ou le prompt de travail français.
        # `_assembly_source` est la photo du texte au moment où l'assemblage a été
        # programmé : si l'utilisateur tape entre-temps, sa saisie prime et on
        # n'écrase rien. `_suppress_prompt_signal` évite qu'écrire dans l'encart
        # ne relance un cycle de composition — sans lui, la boucle est infinie ET
        # facturée.
        self._prompt_is_final = False
        self._assembly_source: str | None = None
        self._suppress_prompt_signal = False
        self._final_compose_worker = None
        self._final_engine = ""
        self._final_mode_at_assembly = ""
        self._final_why = ""
        self._final_was_composed = False
        self._final_assembly_failed = False
        self._final_ip_removed: list = []
        # Cache de SESSION : resélectionner un plan ne recompose pas, donc ne
        # refacture pas. Vidé à la fermeture — rien n'est écrit sur disque.
        self._final_cache: dict = {}
        self._final_cache_key_pending = ""
        self._final_from_cache = False

        # ── Sélecteur de séquence : Live / Mapping ────────────────────────────
        self._seq_mode = "live"
        _seq_row = QHBoxLayout()
        _seq_row.setSpacing(8)
        _seq_lbl = QLabel("Générer depuis :")
        _seq_lbl.setStyleSheet(
            f"color:{C['text_dim']};font-size:11px;font-weight:600;background:transparent;")
        _seq_row.addWidget(_seq_lbl)
        self._btn_seq_live    = self._make_seq_btn("Séquences Live", "live")
        self._btn_seq_mapping = self._make_seq_btn("Séquences Mapping", "mapping")
        _seq_row.addWidget(self._btn_seq_live)
        _seq_row.addWidget(self._btn_seq_mapping)
        _seq_row.addStretch()
        lay.addLayout(_seq_row)

        # ── Storyboard selector (lit la séquence Live/Mapping sélectionnée) ───
        import core.storyboard as _sb_init
        _sb_init.set_namespace("live_seq_live")
        self._storyboard = StoryboardSelector()
        self._storyboard.set_namespace("live_seq_live")
        self._storyboard.shot_selected.connect(self._on_shot_selected)
        self._storyboard.shots_selected.connect(self._on_shots_selected)
        lay.addWidget(self._storyboard)
        self._apply_seq_style()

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
        # (2026-07-26, parité Cinéma) — le widget reste VIVANT, son état est lu à
        # l'envoi ; seul le contrôle disparaît de l'écran.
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
        # 3, 6 et 7 s ajoutées le 2026-07-26 : une barre de 8 temps tombe souvent
        # sur ces valeurs (3,4 s à 140 BPM · 6,0 s à 80 BPM · 6,9 s à 70 BPM) et
        # l'arrondi vers l'option la plus proche coûtait jusqu'à une seconde
        # entière — soit deux temps de décalage sur la grille.
        self.cb_dur = combo(["3 s", "4 s", "5 s", "6 s", "7 s", "8 s",
                             "10 s", "12 s", "15 s"])
        self.cb_dur.setFixedWidth(100)
        _dur_outer.addWidget(self.cb_dur)
        self._dur_lock_lbl = QLabel("")
        self._dur_lock_lbl.setStyleSheet(
            f"color:{C['red']};font-size:9px;font-family:'Consolas',monospace;"
            f"background:transparent;border:none;"
        )
        _dur_outer.addWidget(self._dur_lock_lbl)

        _dur_outer.addStretch()
        # Choix de durée RETIRÉ de l'affichage (2026-07-26, parité Cinéma) : la durée
        # vient du storyboard. Widgets VIVANTS et cachés — cb_dur est lu à l'envoi.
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
        # (parité Cinéma, 2026-07-26) — inséré plus bas dans _raccords_lay.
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

        # ── Continuity / Raccord bar ──────────────────────────────────────────
        self._continuity_bar = _ContinuityBar()
        _ez_lay.addWidget(self._continuity_bar)

        # ── Éléments récurrents (casting · accessoires · véhicules) — repliable ──
        self._casting = CastingSelector()
        self._casting.context_changed.connect(self._on_context_changed)
        self._casting.setVisible(False)   # replié par défaut (gagne de la place)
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
        # Héritage Cinéma retiré (validé) : la focale vient de « Image & Son »,
        # page qui n'existe pas dans le Live (cadrage = façade/keyframes).
        self._camera_picker = _CameraOpticsPicker()
        self._camera_picker._cb_focal.currentIndexChanged.connect(self._update_injection_banner)
        self._camera_picker.setVisible(False)
        _ez_lay.addWidget(self._camera_picker)

        # ── Prompt ────────────────────────────────────────────────────────────
        _ez_lay.addWidget(section_label("Prompt"))

        # Recomposer à la demande + case « automatique » MÉMORISÉE (parité
        # Cinéma, demande Matthieu 2026-10-04). Décoché : un final déjà composé
        # (en cache) s'affiche quand même, sans nouvel appel IA.
        from ui.compose_controls import ComposeControls
        self._compose_ctl = ComposeControls("studio_auto_compose")
        self._compose_ctl.recompose_requested.connect(self._recompose_now)
        self._compose_ctl.auto_changed.connect(self._on_auto_compose_changed)
        _ez_lay.addWidget(self._compose_ctl)

        # ── Ref mode badge (teal) — visible quand Seedance passera en mode Référence ──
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
        # NB : ajouté à la mise en page principale (hors _edit_zone) plus bas, afin de
        # rester visible aussi en sélection multiple (où _edit_zone est masqué).

        # ── Barre d'activité IA (au-dessus de l'encart) ───────────────────────
        # La composition du prompt final prend plusieurs secondes pendant lesquelles
        # rien ne bougeait à l'écran côté Live (portage de la parité Cinéma,
        # demande Matthieu 2026-07-26).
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

        # ── Thumbnail strip ───────────────────────────────────────────────────
        self._thumb_strip = _ThumbnailStrip()
        self._thumb_strip.setVisible(False)
        # Les vignettes NE sont PAS ajoutées ici (2026-07-26) : elles vivaient dans
        # _edit_zone, très au-dessus du bandeau « MODE RÉFÉRENCE ACTIF », si bien
        # que l'annonce « N image(s) envoyée(s) » et les images se lisaient à deux
        # endroits éloignés. Elles sont insérées JUSTE SOUS le bandeau, plus bas.

        # ── Prompt preview (prompt exact envoyé à Seedance) ───────────────────
        self._prompt_preview = self._build_prompt_preview()
        _ez_lay.addWidget(self._prompt_preview)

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

        _raccords_header = QWidget()
        _raccords_header.setStyleSheet("background:transparent;border:none;")
        _raccords_header_lay = QHBoxLayout(_raccords_header)
        _raccords_header_lay.setContentsMargins(14, 8, 14, 6)
        _raccords_title = QLabel("RENDU & AUDIO")
        _raccords_title.setStyleSheet(
            f"color:{C['accent']};font-size:9px;letter-spacing:2px;"
            f"font-family:'Consolas',monospace;font-weight:700;"
            f"background:transparent;border:none;"
        )
        _raccords_header_lay.addWidget(_raccords_title)
        _raccords_header_lay.addStretch()
        _raccords_lay.addWidget(_raccords_header)
        # ADN visuel en PREMIÈRE position de RENDU & AUDIO (parité Cinéma 2026-07-26) —
        # il vivait sur la ligne « Durée », qui vient d'être retirée de l'affichage.
        _raccords_lay.addLayout(self._t2v_adn_row)
        _raccords_lay.addWidget(self._seed_status_lbl)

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

        # « Sous-titres » RETIRÉ de l'UI Live (demande Matthieu 2026-07-05) : sans la
        # case, les gardes hasattr(_subtitle_cb) du prompt retombent sur « no
        # subtitles » injecté (comportement Live voulu).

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

        # Utiliser les images du Mood comme images-clés (mapping) — coché par défaut.
        # Décoché → Seedance génère depuis la SEULE façade (envoyée en référence) avec
        # une consigne de RESPECT STRICT (ni zoom, ni déplacement, mêmes proportions).
        self._use_mood_toggle_row, _use_mood_cb_inner = _raccord_toggle(
            "Utiliser les images du Mood",
            "Coché → le Mood du plan (et du suivant) sert d'images-clés · Décoché → "
            "génération depuis la seule façade (respect strict : ni zoom ni déplacement)",
            True,
        )
        self._use_mood_cb = _use_mood_cb_inner
        _raccords_lay.addWidget(self._use_mood_toggle_row)

        # ── Mode de génération MAPPING (spec Matthieu 2026-07-30) ────────────
        # UN champ persisté par projet (core/live_chain.live_gen_mode), partagé
        # avec la page Séquence — jamais d'état dupliqué. « Frame vidéo » =
        # comportement historique ; « Chaîne d'images » = le plan N part du
        # Mood du plan N-1 (aucune frame extraite d'un clip ne rentre dans la
        # chaîne → le rognage moteur ne peut plus s'accumuler).
        from core import live_chain as _lc_mode
        self._gen_mode_row = QFrame()
        self._gen_mode_row.setStyleSheet(
            f"QFrame{{background:transparent;border:none;"
            f"border-top:1px solid {C['border']};border-radius:0px;padding:4px;}}")
        _gm_lay = QHBoxLayout(self._gen_mode_row)
        _gm_lay.setContentsMargins(14, 8, 14, 8)
        _gm_col = QVBoxLayout()
        _gm_col.setSpacing(2)
        _gm_t = QLabel(translate("Génération mapping"))
        _gm_t.setStyleSheet(
            f"color:{C['text_secondary']};font-size:12px;font-weight:600;border:none;")
        _gm_col.addWidget(_gm_t)
        _gm_s = QLabel(translate(
            "Frame vidéo → le plan part de la dernière image du clip précédent · "
            "Chaîne d'images → il part du Mood du plan précédent (aucune frame "
            "vidéo réinjectée : la dérive ne s'accumule plus)"))
        _gm_s.setWordWrap(True)
        _gm_s.setStyleSheet(
            f"color:{C['text_dim']};font-size:10px;"
            f"font-family:'Consolas',monospace;border:none;")
        _gm_col.addWidget(_gm_s)
        self._gen_mode_combo = QComboBox()
        self._gen_mode_combo.addItem(translate("Raccord par frame vidéo"),
                                     _lc_mode.MODE_FRAMES)
        self._gen_mode_combo.addItem(translate("Chaîne d'images (I2V)"),
                                     _lc_mode.MODE_CHAIN)
        _gm_i = self._gen_mode_combo.findData(_lc_mode.get_gen_mode())
        self._gen_mode_combo.setCurrentIndex(_gm_i if _gm_i >= 0 else 0)
        self._gen_mode_combo.setFixedHeight(26)
        self._gen_mode_combo.setStyleSheet(
            f"QComboBox{{background:{C['bg3']};border:1px solid {C['border_bright']};"
            f"border-radius:6px;color:{C['text_primary']};font-size:11px;padding:0 8px;}}"
            f"QComboBox::drop-down{{border:none;width:20px;}}"
            f"QComboBox QAbstractItemView{{background:{C['bg3']};"
            f"border:1px solid {C['border_bright']};color:{C['text_primary']};}}")
        # `activated` = geste utilisateur uniquement : un setCurrentIndex de
        # chargement ne doit JAMAIS écrire le champ du projet (piège du combo
        # de style, 2026-07-28 : currentIndexChanged effaçait le style au load).
        self._gen_mode_combo.activated.connect(self._on_gen_mode_changed)
        _gm_lay.addLayout(_gm_col, 1)
        _gm_lay.addWidget(self._gen_mode_combo)
        _raccords_lay.addWidget(self._gen_mode_row)

        self._sfx_auto_toggle_row, _sfx_auto_cb_inner = _raccord_toggle(
            "Sound design auto",
            "À la fin de chaque clip, génère aussi l'ambiance SFX du plan (prompt son, "
            "Mirelo ~$0.01/s) — exportée dans data/live_sound_design",
            False,
        )
        self._sfx_auto_cb = _sfx_auto_cb_inner
        _raccords_lay.addWidget(self._sfx_auto_toggle_row)
        self._sfx_workers: list = []   # refs anti-GC des workers SFX en cours

        # Recalage de durée ffmpeg — DÉBRAYABLE (demande Matthieu 2026-07-28) :
        # jusqu'ici le conform était appliqué sans condition après chaque
        # export. Coché par défaut = le comportement historique est préservé.
        self._conform_toggle_row, _conform_cb_inner = _raccord_toggle(
            "Recalage de durée (ffmpeg)",
            "Retime léger après l'export : le clip dure EXACTEMENT la durée du "
            "plan (calage musical) · Décoché → le clip est livré brut",
            True,
        )
        self._conform_cb = _conform_cb_inner
        _raccords_lay.addWidget(self._conform_toggle_row)

        # (Pas de case « Stabilisation façade » : essayée puis RETIRÉE le
        # 2026-07-29 — sur un vrai clip mapping, les points d'accroche suivent
        # le CONTENU projeté, qui bouge par principe, au lieu de la pierre :
        # la « correction » aggravait la dérive. core/live_stabilize reste
        # débranché, avec la leçon ; une v2 devrait s'ancrer sur la SILHOUETTE.)

        # « Caméra dynamique » et « Synchroniser le décor » RETIRÉS de l'UI Live
        # (demande Matthieu 2026-07-05). Les cases ne sont plus créées : tous leurs
        # usages (aperçu, prompt, affichage conditionnel) sont gardés par
        # hasattr(_dyn_cam_cb)/getattr(_decor_sync_cb, None) → comportement neutre
        # (pas de mouvement caméra ajouté, pas de synchro décor).

        lay.addWidget(self._edit_zone)
        # Encart « contexte injecté » : hors _edit_zone → visible aussi en multi-sélection.
        lay.addWidget(self._ref_mode_banner)
        # Vignettes JUSTE SOUS le bandeau : « N image(s) envoyée(s) » et les images
        # correspondantes se lisent ensemble (parité Cinéma, 2026-07-26).
        lay.addWidget(self._thumb_strip)

        # ── Rendu & Audio (toujours visible, y compris multi-sélection) ───────
        lay.addWidget(self._options_container)

        # ── Contrôles créatifs ────────────────────────────────────────────────
        self._creative = _CreativeControlPanel()
        lay.addWidget(self._creative)

        # ── Paramètres de génération (toujours visibles, y compris en multi-sélection) ──
        grid = QGridLayout()
        grid.setSpacing(12)
        # Moteurs ouverts à TOUS ceux compatibles avec le workflow séquences
        # (i2v / keyframes / réfs) — les t2v purs (Veo, Sora) sont écartés.
        from core.engine_caps import sequence_engines
        # Le DISTRIBUTEUR choisit les moteurs proposés (demande Matthieu
        # 30/11/2026, core/studio_distribution) : PiAPI ne montre que ce que
        # PiAPI vend, AIODOS ses propres modèles, ComfyUI les gabarits de ce PC.
        from core import studio_distribution as _sd
        self._engine_dist = _sd.current()
        self.cb_model = combo(self._engines_for_dist(self._engine_dist) or sequence_engines(_ENGINES))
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
        # Distributeur — au même endroit que le moteur (parité Cinéma, 2026-10-04).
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

        # ── Ouvrir le dossier (toujours actif) — style uniforme « ghost » ─────
        from ui.tab_video_engines_live import _btn_ghost_style as _bgs
        self._btn_open_folder = QPushButton(translate("Ouvrir le dossier"))
        self._btn_open_folder.setFixedHeight(30)
        self._btn_open_folder.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_open_folder.setToolTip(translate("Ouvre le dossier de destination des clips."))
        self._btn_open_folder.setStyleSheet(_bgs())
        self._btn_open_folder.clicked.connect(self._open_output_folder)
        lay.addWidget(self._btn_open_folder)

        # ── Encart ESTIMATION DE PRIX (rouge) — remplace l'ancien message tarifs ──
        # Calcule un ordre de grandeur AVANT génération : nb de plans × durée × prix/s
        # du moteur ET de la résolution choisis. Rappel : prix indicatif (voir fal.ai).
        # Bandeau d'estimation NON affiché dans l'onglet (doublon retiré 2026-07-20) :
        # seul le footer fixe de LiveStudioWidget l'affiche, via price_estimate_changed.
        # `_price_lbl` conservé (référencé, non ajouté au layout) = porteur du texte.
        price_frame = QFrame()
        price_h = QHBoxLayout(price_frame)
        price_h.setContentsMargins(0, 0, 0, 0)
        self._price_lbl = QLabel("")
        self._price_lbl.setWordWrap(True)
        price_h.addWidget(self._price_lbl, 1)
        self._price_frame = price_frame   # anti-GC (parent de _price_lbl) — NON affiché
        # Mise à jour vive : changement de moteur, de résolution ou de sélection de plans.
        for _sig in (
            getattr(self, "cb_model", None), getattr(self, "cb_res", None),
            getattr(self, "cb_dur", None),
        ):
            try:
                if _sig is not None:
                    _sig.currentIndexChanged.connect(self._refresh_price_estimate)
            except Exception:
                pass
        try:
            self._storyboard.shots_selected.connect(lambda *_: self._refresh_price_estimate())
            self._storyboard.shot_selected.connect(lambda *_: self._refresh_price_estimate())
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
                # Jamais de caméra dynamique en Mapping (façade fixe, caméra verrouillée)
                self._dyn_cam_toggle_row.setVisible(getattr(self, "_seq_mode", "live") != "mapping")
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

        # Update raccord bar with all shots in the current storyboard.
        # Namespace réaffirmé avant lecture (2026-07-27) : sur une liste tronquée
        # par un namespace déplacé, le « plan précédent » du plan 4 devenait le
        # plan 1 — et le raccord repartait de la frame du plan 1. Symptôme exact
        # rapporté par Matthieu ; même cause que les plans qui disparaissent.
        try:
            sb_api.set_namespace(f"live_seq_{getattr(self, '_seq_mode', 'live')}")
        except Exception:
            pass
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
        self._active_shot_apercus = [
            p for p in _apercu_data.get("paths", []) if os.path.isfile(p)
        ]

        # Auto-select entities from shot
        self._casting.set_active_shot(shot)

        # Fill prompt
        if shot.get("seedance_prompt"):
            self.prompt_ta.setPlainText(shot["seedance_prompt"])
            self._update_injection_banner()
            # Assemblage programmé AVANT ce return : c'est le chemin de la
            # MAJORITÉ des plans (ceux qui ont déjà un prompt de découpage), et
            # il sort sans jamais rafraîchir l'aperçu. Accrocher l'assemblage
            # seulement en fin de méthode ne l'aurait déclenché que pour les
            # plans vides.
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

        # L'encart « contexte injecté » s'applique aussi au lot → on le garde à jour.
        self._update_injection_banner()

    def _all_reference_images(self) -> list:
        """TOUTES les images qui partent réellement avec le plan.

        Le Live n'affichait qu'UNE source sur quatre (correctif 2026-07-26) :
        les entités du casting. Manquaient le template visuel, le mood du plan, ses
        images d'inspiration et — le plus visible en mapping — la FAÇADE, pourtant
        comptée dans le bandeau « N image(s) envoyée(s) ». Le compteur et la bande
        de vignettes lisent désormais la MÊME liste.

        ⚠ Source = get_ref_images() et non get_selected_images(), qui omet le décor.
        """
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
        # Façade du bâtiment : image de référence à part entière en mapping.
        if getattr(self, "_seq_mode", "live") == "mapping":
            try:
                from core.live_building import get_building_ref
                _add(get_building_ref())
            except Exception:
                pass
        # Le MOOD du plan. Il était lu ici via « _mood_ref_cb » et
        # « _active_mood_path » — deux attributs qui n'existent NULLE PART dans le
        # fichier : la condition valait toujours faux et le mood n'apparaissait
        # jamais dans la bande, alors qu'il part bel et bien comme image de départ.
        # Constat de Matthieu le 2026-07-27 : « je vois la façade et les trois
        # images de référence, mais pas l'image du mood ». Corrigé en lisant la
        # VRAIE option (« Utiliser les images du Mood ») et le VRAI mood actif.
        if (getattr(self, "_seq_mode", "live") == "mapping"
                and ((not hasattr(self, "_use_mood_cb"))
                     or self._use_mood_cb.isChecked())
                and self._active_shot):
            try:
                _kf, _ = self._get_mapping_keyframes(self._active_shot)
                _add(_kf)
            except Exception:
                pass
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
        self._preview_translate_timer.setInterval(1600)
        self._preview_translate_timer.timeout.connect(self._start_preview_translate)
        self._preview_translate_worker = None
        self._preview_translated_text: str | None = None
        self._preview_expanded = False  # collapsed by default

        # Timer DISTINCT pour l'assemblage du prompt final — 500 ms, et surtout
        # branché sur la SÉLECTION D'UN PLAN, jamais sur la frappe. Le timer de
        # traduction ci-dessus part à chaque salve de frappe : y accrocher une
        # composition IA facturerait un appel à chaque pause de saisie, bloc
        # replié, à l'insu de l'utilisateur.
        self._final_assembly_timer = _QTimer(self)
        self._final_assembly_timer.setSingleShot(True)
        self._final_assembly_timer.setInterval(500)
        self._final_assembly_timer.timeout.connect(self._start_final_assembly)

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
        _h_lbl = QLabel("◈  PANDORA — Prompt envoyé à Seedance")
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
        _note = QLabel("traduit auto · sans upload images")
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
        # Écriture PROGRAMMATIQUE de l'encart (installation du prompt final) : on
        # sort tout de suite. Sans ce garde, poser le prompt final relance le
        # cycle qui vient de le produire — une boucle infinie, et facturée.
        # Bandeau de reprise : le prompt part-il encore à l'identique ?
        from ui.seed_reprise import on_prompt_edited
        if getattr(self, "_suppress_prompt_signal", False):
            on_prompt_edited(self)
            return
        # Une saisie MANUELLE annule l'assemblage en cours : le texte affiché
        # n'est plus celui qui a été photographié, l'utilisateur reprend la main.
        self._prompt_is_final = False
        self._assembly_source = None
        self._preview_translated_text = None
        on_prompt_edited(self)
        self._refresh_prompt_preview()
        self._preview_translate_timer.start()

    # ── Assemblage du prompt final (composition IA + cache) ───────────────────

    def _hide_ai_busy(self):
        """Masque les indicateurs d'activité IA. Appelé sur TOUS les chemins de
        sortie, y compris l'abandon : un worker parqué a ses signaux bloqués, donc
        personne ne masquerait la barre et elle resterait à l'écran pour toujours."""
        try:
            if hasattr(self, "_ai_busy_bar"):
                self._ai_busy_bar.setVisible(False)
                self._ai_busy_lbl.setVisible(False)
            if hasattr(self, "_preview_spinner"):
                self._preview_spinner.setVisible(False)
        except Exception:
            pass

    def _recompose_now(self):
        """Bouton « Recomposer le prompt » (parité Cinéma, 04/10/2026) : recharge
        le prompt du plan et le fait réécrire par l'IA — composition FRAÎCHE,
        même si l'automatique est décoché."""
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
        """Programme l'assemblage du prompt final pour le plan courant.

        Photographie le texte de l'encart : c'est cette photo qui servira de garde
        anti-écrasement au démarrage ET à la réception."""
        try:
            self._assembly_source = self.prompt_ta.toPlainText().strip()
            self._final_why = ""
            self._final_assembly_failed = False
            self._final_from_cache = False
            # Aucune composition ne viendra sans texte : la file ne l'attend pas.
            self._final_compose_skipped = not self._assembly_source
            if self._assembly_source:
                self._final_assembly_timer.start()
        except Exception:
            pass

    def _live_compose_inputs(self) -> tuple:
        """(texte pré-composition, contexte) — les DEUX entrées de la clé de cache.

        Extrait dans sa propre méthode pour que l'appel et l'empreinte voient
        exactement les mêmes données : sinon on resservirait une prose périmée.
        """
        from core.prompt_sections import flatten as _flatten
        import core.live_compose_ctx as _ctxmod

        _mode = getattr(self, "_seq_mode", "live")
        body = _flatten(self.prompt_ta.toPlainText().strip()) or \
            self.prompt_ta.toPlainText().strip()
        _ctx_cast = self._casting.get_context()
        if _ctx_cast:
            body = _ctx_cast + body

        # Réglages du plan : hors mapping seulement (le cadre y est verrouillé).
        if self._active_shot and _mode != "mapping":
            try:
                from core.shot_terms import camera_terms
                _bits = camera_terms(self._active_shot)
                if _bits:
                    body = f"{body} — {', '.join(_bits)}"
            except Exception:
                pass

        # Surface de projection : en mapping, changer de bâtiment change TOUT.
        _surface = ""
        if _mode == "mapping":
            try:
                from core.live_building import describe_facade
                _surface = describe_facade() or ""
            except Exception:
                _surface = ""

        # Tempo du morceau assigné → durée de barre demandée au composeur. Le plan
        # porte son BPM depuis le découpage ; la recherche par nom de morceau reste
        # le repli pour les plans écrits avant ce contrat.
        _bpm = 0.0
        try:
            _bpm = float((self._active_shot or {}).get("bpm") or 0.0)
        except (TypeError, ValueError):
            _bpm = 0.0
        if _bpm <= 0:
            try:
                import core.scenario as _sc
                _tracks = []
                for _s in _sc.list_scenarios():
                    if _s.get("music_tracks"):
                        _tracks = _s["music_tracks"]
                        if _s.get("id") == (self._active_shot or {}).get("scenario_id"):
                            break
                _bpm = _ctxmod.bpm_for_shot(self._active_shot or {}, _tracks)
            except Exception:
                _bpm = 0.0

        # ── Les blocs de barre priment sur la prose ──────────────────────────
        # Quand le découpage a produit les sept blocs, ils SONT le plan : les
        # donner au composeur sous leur forme structurée lui dit explicitement où
        # sont l'état initial, la transformation et l'état d'arrivée. Une prose
        # aplatie les lui ferait redeviner — et c'est précisément là que les beats
        # se dissolvent. Repli sur le corps aplati pour tout plan écrit avant ce
        # contrat, ou réécrit à la main : on ne casse jamais un plan existant.
        try:
            from core.live_bar import format_blocks
            _blocs = (self._active_shot or {}).get("live_bar") or {}
            if isinstance(_blocs, dict) and _blocs:
                _rendu = format_blocks(_blocs)
                if _rendu:
                    body = (_ctx_cast + _rendu) if _ctx_cast else _rendu
        except Exception:
            pass

        _dur = self._get_duration()
        try:
            import core.style as _sa
            _style = _sa.get_video_suffix()
        except Exception:
            _style = ""

        # Le nombre de temps vient du plan quand le découpage l'a écrit — c'est lui
        # qui connaît la barre. Sinon on le déduit de la durée et du tempo.
        try:
            _beats = int((self._active_shot or {}).get("beats") or 0)
        except (TypeError, ValueError):
            _beats = 0
        ctx = _ctxmod.compose_context(
            engine=self._get_model(), mode=_mode, style_suffix=_style,
            surface=_surface, bpm=_bpm,
            beats=_beats or _ctxmod.beats_for(_dur, _bpm), duration=_dur, extras=[])
        # Champs NON hachés, pour l'appel : la clé ne transporte que l'empreinte
        # de la surface, le composeur a besoin du texte entier.
        ctx["surface_text"] = _surface
        ctx["extras_text"] = []
        return body, ctx

    def _start_final_assembly(self):
        """Compose le prompt final du plan courant — cache d'abord, IA ensuite.

        La composition vit ICI et jamais dans l'envoi : c'est ce qui permet de
        n'ouvrir aucun fichier partagé, `api/real.py` sachant déjà respecter un
        prompt déclaré final.
        """
        try:
            src = getattr(self, "_assembly_source", None)
            if not src or self.prompt_ta.toPlainText().strip() != src:
                # l'utilisateur a tapé pendant le débounce : sa saisie prime ; et la
                # file d'attente ne doit pas attendre une composition qui ne vient pas.
                self._final_compose_skipped = True
                return
            body, ctx = self._live_compose_inputs()
            if not body.strip():
                self._final_compose_skipped = True
                return

            import core.live_compose_ctx as _ctxmod
            key = _ctxmod.cache_key(body, {k: v for k, v in ctx.items()
                                           if k not in ("surface_text", "extras_text")})
            # « Recomposer le prompt » : composition FRAÎCHE, le cache ne la
            # remplace pas (parité Cinéma, 04/10/2026). Consommé ici.
            _force = bool(getattr(self, "_force_compose", False))
            self._force_compose = False
            if hasattr(self, "_compose_ctl"):
                self._compose_ctl.set_note("")
            hit = None if _force else self._final_cache.get(key)
            if hit is not None:
                # Déjà composé à l'identique : aucun thread, aucun réseau, aucun
                # crédit. C'est tout l'intérêt du cache.
                self._final_cache_key_pending = ""
                self._final_from_cache = True
                self._on_final_composed(*hit)
                return
            # Recomposition automatique DÉCOCHÉE : pas d'appel IA à la sélection.
            if not _force and hasattr(self, "_compose_ctl") and not self._compose_ctl.is_auto():
                self._final_cache_key_pending = ""
                self._compose_ctl.set_note(translate(
                    "prompt du plan — non recomposé (automatique désactivé)"))
                # La file part AUSSITÔT (parité Cinéma, 04/10/2026) : elle attendait
                # ici un prompt final qui ne viendrait jamais — 90 s par plan.
                self._final_compose_skipped = True
                return

            self._final_cache_key_pending = key
            self._final_from_cache = False
            # Parquer le worker précédent AVANT de réassigner : un QThread qui
            # surcharge run() n'a pas de boucle d'événements, quit() est inopérant,
            # et le laisser au ramasse-miettes pendant qu'il tourne fait planter
            # l'app — typiquement en balayant les plans coup sur coup.
            if self._final_compose_worker is not None:
                from core.worker import abandon_thread
                abandon_thread(self._final_compose_worker)
                self._final_compose_worker = None

            try:
                from core.ai_provider import ai_name_for_task as _ant
                _who = _ant("video_prompt")
            except Exception:
                _who = translate("l'IA")
            if hasattr(self, "_ai_busy_bar"):
                self._ai_busy_lbl.setText(
                    translate("⟳  Composition du prompt final par") + f" {_who}…")
                self._ai_busy_lbl.setVisible(True)
                self._ai_busy_bar.setVisible(True)
            if hasattr(self, "_preview_spinner"):
                self._preview_spinner.setText(
                    translate("⟳  composition du prompt final…"))
                self._preview_spinner.setVisible(True)

            self._final_compose_worker = _LiveFinalPromptWorker(body, ctx)
            self._final_compose_worker.done.connect(self._on_final_composed)
            self._final_compose_worker.start()
        except Exception:
            # Une exception non gérée ici laisserait la barre affichée.
            self._hide_ai_busy()

    def _remember_final(self, final: str, composed: bool, why: str):
        """Range le résultat sous sa clé d'entrée.

        Deux natures d'échec, deux traitements — les confondre coûtait cher :

          · TRANSITOIRE (crédits, quota, réseau, clé absente) → PAS mémorisé, il
            doit être retenté au passage suivant, sinon un creux de réseau
            condamnerait le plan au repli jusqu'à la fermeture de l'application.
          · DÉTERMINISTE (refus du contrôle de barre) → mémorisé comme un
            succès. Le verdict ne dépend que des entrées, qui n'ont pas bougé :
            retenter, c'est repayer un aller-retour IA pour réapprendre
            exactement la même chose. C'est ce qui faisait recomposer un plan à
            CHAQUE resélection alors que rien n'avait changé.

        L'échappatoire reste entière : modifier le plan change la clé, et le
        cache ne survit pas à la fermeture de l'application.
        """
        key = getattr(self, "_final_cache_key_pending", "")
        if not key:
            return
        self._final_cache_key_pending = ""
        if why:
            try:
                from api.live_video_prompt import is_deterministic_refusal
            except Exception:
                return
            if not is_deterministic_refusal(why):
                return
        self._final_cache[key] = (final, composed, why)
        import core.live_compose_ctx as _ctxmod
        _ctxmod.purge(self._final_cache)

    def _on_final_composed(self, final: str, composed: bool = False, why: str = ""):
        """Installe le prompt final dans l'encart. WYSIWYG : ce qu'on lit part."""
        try:
            self._hide_ai_busy()      # EN TÊTE : avant toute sortie anticipée
            self._remember_final(final, composed, why)
            self._final_why = why or ""

            # Alerte VISIBLE même bloc replié : un compte à zéro bloque toute la
            # chaîne et le prompt repart en français. Enfoui, l'avertissement
            # passe pour un bug de l'application.
            _low = (why or "").lower()
            if any(w in _low for w in ("crédit", "credit", "quota")):
                self._preview_spinner.setText(
                    translate("⚠  Crédits IA épuisés — rechargez le compte"))
                self._preview_spinner.setStyleSheet(
                    f"color:{C['red']};font-size:9px;font-weight:700;"
                    f"background:transparent;border:none;")
                self._preview_spinner.setToolTip(why)
                self._preview_spinner.setVisible(True)
            else:
                self._preview_spinner.setStyleSheet(
                    f"color:{C['text_dim']};font-size:9px;font-style:italic;"
                    f"background:transparent;border:none;")

            # Garde anti-écrasement, DEUXIÈME occurrence : l'utilisateur a pu
            # taper pendant que le thread tournait — sa saisie prime toujours.
            src = getattr(self, "_assembly_source", None)
            if not src or self.prompt_ta.toPlainText().strip() != src:
                return
            if not (final or "").strip():
                return

            # Noms de franchises retirés du payload — via la grammaire LIVE, pas
            # celle du Cinéma (le harnais vérifie qu'aucun module Live n'importe
            # engine_grammar en direct).
            try:
                from core.live_grammar import strip_names
                final, self._final_ip_removed = strip_names(final)
            except Exception:
                self._final_ip_removed = []

            # Garde métier : un prompt FINAL ne contient jamais d'étiquette de
            # section. S'il en reste, composition ET traduction ont échoué — on
            # LAISSE le prompt de travail plutôt que d'installer un texte
            # mi-français mi-anglais que l'envoi expédierait tel quel.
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

            self._final_assembly_failed = False
            self._final_was_composed = bool(composed)
            self._final_engine = self._get_model()
            self._final_mode_at_assembly = getattr(self, "_seq_mode", "live")
            self._suppress_prompt_signal = True
            try:
                self.prompt_ta.setPlainText(final)
            finally:
                self._suppress_prompt_signal = False
            self._prompt_is_final = True
            self._assembly_source = None
            self._refresh_prompt_preview()
        except Exception:
            # Une exception non gérée dans un slot PyQt6 fait ABORT toute l'app.
            self._hide_ai_busy()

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
        # …et le moteur suit un moteur visé choisi entre-temps au Conducteur.
        self._apply_target_engine()
        # Distributeur changé entre-temps dans les Paramètres : résolutions,
        # prix et options regrisées relus.
        try:
            from core.media_provider import get_video_provider
            if get_video_provider() != getattr(self, "_distrib_seen", None):
                self._on_distrib_changed()
        except Exception:
            pass
        # Charge/rafraîchit la bande Conducteur à CHAQUE affichage (ouverture du
        # projet, retour sur la page) → les vignettes (dernière frame rendue + croix)
        # apparaissent sans action manuelle. On recale le namespace sur la séquence
        # courante avant lecture, sinon _load_shots lirait la mauvaise séquence.
        try:
            import core.storyboard as _sb
            _sb.set_namespace(f"live_seq_{getattr(self, '_seq_mode', 'live')}")
            self._storyboard.set_namespace(
                f"live_seq_{getattr(self, '_seq_mode', 'live')}")
            self._storyboard.refresh()
        except Exception:
            pass

    def _refresh_prompt_preview(self, *_):
        if not hasattr(self, "_preview_body") or not self._preview_expanded:
            return
        text = self._build_full_preview_text(self._preview_translated_text)
        self._preview_body.setText(text)

    def _start_preview_translate(self):
        prompt_fr = self.prompt_ta.toPlainText().strip()
        if not prompt_fr:
            return
        # Anti-crash : un QThread basé sur run() n'a pas de boucle d'événements, donc
        # quit() est INOPÉRANT. Réassigner self._preview_translate_worker laissait
        # l'ancien thread être collecté par le GC PENDANT qu'il tournait encore
        # → « QThread: Destroyed while thread is still running » → plantage de l'app
        # (typiquement en sélectionnant plusieurs plans coup sur coup).
        # abandon_thread() le garde référencé + bloque ses signaux jusqu'à sa fin.
        if self._preview_translate_worker is not None:
            from core.worker import abandon_thread
            abandon_thread(self._preview_translate_worker)
            self._preview_translate_worker = None
        self._preview_spinner.setText("⟳  traduction…")
        self._preview_spinner.setVisible(True)
        self._preview_translate_worker = _PreviewTranslateWorker(prompt_fr)
        self._preview_translate_worker.done.connect(self._on_preview_translated)
        self._preview_translate_worker.start()

    def _on_preview_translated(self, translated: str):
        self._preview_spinner.setVisible(False)
        self._preview_translated_text = translated
        self._refresh_prompt_preview()

    def _build_full_preview_text(self, translated_user: str | None = None) -> str:
        """Builds the complete preview text shown in the ◈ PANDORA block."""
        lines = []

        # ── PROMPT ────────────────────────────────────────────────────────────
        user_text = translated_user if translated_user is not None else self.prompt_ta.toPlainText().strip()
        if not user_text:
            import core.style as _sa_e
            _cam_e = self._camera_picker.get_suffix() if hasattr(self, "_camera_picker") else ""
            _vs_e = _sa_e.get_video_suffix_no_cam() if _cam_e else _sa_e.get_video_suffix()
            if not _vs_e and not _cam_e:
                return "(prompt vide — aucun style ni caméra configurés)"
            _hint = ["(prompt vide — éléments qui seront ajoutés à votre texte :)"]
            if _cam_e:
                _hint.append(f"+ Caméra : {_cam_e}")
            if _vs_e:
                _hint.append(f"+ Style : {_vs_e}")
            return "\n".join(_hint)

        # Le SON ne part JAMAIS au moteur vidéo — il va au Sound Design. L'aperçu
        # l'affichait pourtant sous « Prompt envoyé à Seedance » : il annonçait donc
        # un texte différent du payload (correctif 2026-07-26). Même aplatissement
        # qu'à l'envoi : toutes les sections sauf le son, sans étiquettes.
        from core.prompt_sections import flatten as _flatten_prev
        user_text = _flatten_prev(user_text) or user_text

        context = self._casting.get_context()
        fp = (context + user_text) if context else user_text

        if self._active_shot:
            _focal = self._active_shot.get("focal", "")
            if _focal:
                from core.camera_data import focal_to_framing_prefix
                _fr = focal_to_framing_prefix(_focal)
                if _fr:
                    fp = f"{_fr} — {fp}"
            # Mêmes réglages de plan qu'à l'envoi (valeur, axe, mouvement,
            # distance, hauteur, vitesse, profondeur de champ).
            try:
                from core.shot_terms import camera_terms as _ct_prev
                _bits = [b for b in _ct_prev(self._active_shot)
                         if not (_focal and _focal.lower() in b.lower())]
                if _bits:
                    fp = f"{fp} — {', '.join(_bits)}"
            except Exception:
                pass

        if (hasattr(self, "_dyn_cam_cb") and self._dyn_cam_cb
                and self._dyn_cam_cb.isChecked() and not self._active_shot):
            fp = (f"{fp}, change the camera angle every 2 seconds "
                  "alternating between several types of shots")
        else:
            cam = self._camera_picker.get_suffix()
            if cam:
                fp = f"{fp}, {cam}"

        import core.style as _style_api_prev
        _film_anchor_active_prev = hasattr(self, "_film_anchor_cb") and self._film_anchor_cb and self._film_anchor_cb.isChecked()
        _film_covered_prev = _style_api_prev.get_style_key() in {"realistic"}
        if _film_anchor_active_prev and not _film_covered_prev:
            fp = (f"{fp}, shot on ARRI Alexa 35mm film, photorealistic live action footage, "
                  "real human actors, authentic film grain, natural skin texture and pores, "
                  "no CGI, no 3D render, no computer animation, no digital art, "
                  "organic depth of field, natural practical lighting")

        cont = self._continuity_bar.build_continuity_prefix()
        if cont:
            fp = f"{cont}\n{fp}"

        if not (hasattr(self, "_subtitle_cb") and self._subtitle_cb
                and self._subtitle_cb.isChecked()):
            fp = f"{fp}, no subtitles"

        # (suffixe qualité « 4K ultra HD… » RETIRÉ — mots de qualité génériques
        # interdits par la doctrine des prompts : ils poussent vers un rendu CGI.)

        _SHOT_TIME_EN = {
            "Jour":            "strict daylight, natural midday sun, bright neutral light, no golden hour, no sunset",
            "Nuit":            "nighttime scene, dark environment, night lighting, no daylight, moonlight or artificial light",
            "Lever du soleil": "sunrise, warm golden morning light, sun just above the horizon, soft pink-orange sky",
            "Coucher du soleil": "sunset, golden hour, warm amber-orange light, sun low on the horizon",
        }
        _st = (self._active_shot.get("shot_time") if self._active_shot else "") or ""
        ts = _SHOT_TIME_EN.get(_st, "")
        if ts:
            fp = f"{ts}, {fp}"

        import core.style as _sa
        _prev_cam = self._camera_picker.get_suffix() if hasattr(self, "_camera_picker") else ""
        vs = _sa.get_video_suffix_no_cam() if _prev_cam else _sa.get_video_suffix()
        if vs:
            fp = f"{fp}, {vs}"

        music_on = (hasattr(self, "_music_cb") and self._music_cb
                    and self._music_cb.isChecked())
        if not music_on:
            fp = (f"{fp}, no music, no background music, no soundtrack, "
                  "no musical score, natural ambient sound only")

        cs = self._creative.get_creative_suffix()
        if cs:
            fp = f"{fp}, {cs}"

        # Grammaire du moteur + retrait des noms d'IP : EXACTEMENT la dernière
        # étape de start_generation, pour que l'aperçu soit le payload et non une
        # approximation. Déterministe, aucun appel IA.
        try:
            from core.live_prompt import assemble as _assemble_prev
            fp, self._last_ip_removed = _assemble_prev(
                fp, engine_key=self._get_model(),
                mode=getattr(self, "_seq_mode", "live"))
        except Exception:
            pass

        # L'encart contient DÉJÀ le prompt envoyé (composé, anglais, injections
        # écrites) : le reconstruire donnerait un texte DIFFÉRENT de celui que
        # l'utilisateur lit et modifie — un aperçu qui ment. On l'affiche tel quel.
        _is_final = bool(getattr(self, "_prompt_is_final", False))
        if _is_final:
            fp = self.prompt_ta.toPlainText().strip()

        _pfx = ("━━━ PROMPT FINAL ENVOYÉ "
                + ("(anglais) " if (_is_final or translated_user is not None)
                   else "(traduction…) ")
                + "━━━")
        lines.append(_pfx)
        lines.append(fp)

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
            img_lines.append(f"Template visuel : [{os.path.basename(_sref)}] → analysé par Claude Vision")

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
            _shot_focal = (self._active_shot or {}).get("focal", "")
            if _shot_focal:
                from core.camera_data import focal_to_framing_prefix
                _framing = focal_to_framing_prefix(_shot_focal)
                _fstr = f" → « {_framing} »" if _framing else ""
                param_lines.append(f"Focale : {_shot_focal}{_fstr}  ← storyboard")

            # TOUS les champs du plan, et leur traduction MOT POUR MOT telle
            # qu'elle part au moteur (2026-07-26, parité Cinéma). Le Live n'en
            # affichait qu'un sur dix : impossible de vérifier ce qui est envoyé,
            # donc impossible de corriger une erreur.
            _sh = self._active_shot or {}
            _plan_bits = []
            for _lbl, _k in (("Valeur", "shot_size"), ("Axe", "camera_axis"),
                             ("Mouvement", "camera_movement"), ("Focale", "focal"),
                             ("P. de champ", "depth_of_field"),
                             ("Distance", "camera_distance"),
                             ("Hauteur", "camera_height"), ("Vitesse", "speed")):
                _v = str(_sh.get(_k, "") or "").strip()
                if _v:
                    _plan_bits.append(f"{_lbl} {_v}")
            if _plan_bits:
                param_lines.append("Plan ← storyboard : " + "  ·  ".join(_plan_bits))
            try:
                from core.shot_terms import camera_terms as _ct
                _terms = _ct(_sh)
                if _terms:
                    # JAMAIS tronquée : c'est précisément ce qu'elle sert à vérifier.
                    param_lines.append(
                        "  → Traduction des paramètres du storyboard : « "
                        + ", ".join(_terms) + " »")
            except Exception:
                pass
            # Grammaire réellement appliquée au texte envoyé.
            try:
                from core.live_prompt import describe as _grammar_of
                param_lines.append(
                    f"⌥ Grammaire du moteur : {_grammar_of(self._get_model())}")
            except Exception:
                pass
            _ips = getattr(self, "_last_ip_removed", None)
            if _ips:
                param_lines.append(
                    "⚠ Noms retirés du prompt (le moteur les refuse ou les imite "
                    "mal) : " + ", ".join(_ips))

        # ── Ce qui ANCRE réellement le plan ───────────────────────────────────
        # Deux options peuvent fournir l'image de départ, et une seule gagne.
        # Tant que ce n'était pas écrit, « Utiliser les images du Mood » pouvait
        # rester cochée sans rien faire, et le rendu ne ressemblait pas au Mood
        # sans qu'on sache pourquoi.
        if getattr(self, "_seq_mode", "live") == "mapping" and self._active_shot:
            _mood_on = ((not hasattr(self, "_use_mood_cb"))
                        or self._use_mood_cb.isChecked())
            _raccord_on = bool(getattr(self, "_raccord_auto_cb", None)
                               and self._raccord_auto_cb.isChecked())
            # La frame de départ éventuelle vient du plan PRÉCÉDENT.
            _prev_f = ""
            try:
                _p = getattr(self._continuity_bar, "_prev_shot", None)
                if _raccord_on and _p:
                    _prev_f = _shot_frame_path(_p, "last")
            except Exception:
                _prev_f = ""
            try:
                _kf, _ = (self._get_mapping_keyframes(self._active_shot)
                          if _mood_on else ("", ""))
            except Exception:
                _kf = ""

            # ── Chaîne d'images (spec 2026-07-30) : l'ancrage est résolu par
            # la CHAÎNE, jamais par une frame vidéo — l'annoncer tel quel.
            from core import live_chain as _lc
            _chain_on = _mood_on and _lc.get_gen_mode() == _lc.MODE_CHAIN
            if _chain_on:
                try:
                    _ks, _ke = self._chain_keyframes(self._active_shot)
                except Exception:
                    _ks, _ke = "", ""
                if _ks and _ke:
                    _premier = _lc.previous_shot(self._active_shot) is None
                    param_lines.append(translate(
                        "⚓ Chaîne d'images — Départ : image de départ (état 0)"
                        "  →  Arrivée : Mood de ce plan") if _premier else
                        translate(
                        "⚓ Chaîne d'images — Départ : Mood du plan précédent"
                        "  →  Arrivée : Mood de ce plan"))
                    param_lines.append(f"   {os.path.basename(_ks)}  →  "
                                       f"{os.path.basename(_ke)}")
                elif _ke:
                    param_lines.append(
                        translate("⚓ Chaîne d'images — Départ : le Mood de ce plan")
                        + f" — {os.path.basename(_ke)}"
                        + translate("  (image de départ du plan 1 à générer "
                                    "via « Générer les Moods »)"))
                else:
                    param_lines.append(translate(
                        "⚠ « Utiliser les images du Mood » est coché mais ce plan "
                        "n'a aucun Mood — génère-le d'abord"))
            elif _prev_f and _kf:
                param_lines.append(translate(
                    "⚓ Départ : dernière frame du plan précédent  →  Arrivée : "
                    "Mood de ce plan"))
                param_lines.append(f"   {os.path.basename(_prev_f)}  →  "
                                   f"{os.path.basename(_kf)}")
            elif _kf:
                param_lines.append(
                    translate("⚓ Départ : le Mood de ce plan")
                    + f" — {os.path.basename(_kf)}"
                    + translate("  (aucune frame rendue au plan précédent)"))
            elif _prev_f:
                param_lines.append(
                    translate("⚓ Départ : la dernière frame du plan précédent")
                    + f" — {os.path.basename(_prev_f)}")
            elif _mood_on:
                param_lines.append(translate(
                    "⚠ « Utiliser les images du Mood » est coché mais ce plan "
                    "n'a aucun Mood — génère-le d'abord"))

            # ── Confinement façade : son état se LIT ici (audit 2026-07-30 :
            # la façade RGBA à fond transparent était refusée sans un mot —
            # masquage et verrouillage dégradaient en silence pendant des
            # semaines). La chaîne d'images n'applique AUCUN masque, par
            # décision — l'annonce ne concerne que le mode frames.
            _mask_on = bool(getattr(self, "_facade_mask_cb", None)
                            and self._facade_mask_cb.isChecked()
                            and not _chain_on)
            _lock_on = bool(getattr(self, "_facade_lock_cb", None)
                            and self._facade_lock_cb.isChecked())
            if _mask_on or _lock_on:
                try:
                    from core.live_building import get_building_ref as _gbr
                    _bref_ui = _gbr()
                except Exception:
                    _bref_ui = ""
                if not _bref_ui:
                    param_lines.append(translate(
                        "⚠ Confinement façade demandé mais aucune façade de "
                        "bâtiment n'est choisie"))
                else:
                    _mpath, _cov = self._facade_mask_status()
                    if not _mpath:
                        _diag = (f" ({_cov * 100:.0f} % "
                                 + translate("du cadre éclairé") + ")"
                                 if _cov >= 0 else "")
                        param_lines.append(translate(
                            "⚠ Masque de façade indisponible — keyframes et "
                            "clips partent SANS confinement : isole la façade "
                            "sur fond noir ou transparent") + _diag)
                    elif _mask_on:
                        param_lines.append(translate(
                            "▦ Confinement façade : keyframes masquées avant "
                            "l'envoi (noir pur hors silhouette)"))

        # ── Le verrou géométrique, ajouté à l'envoi ────────────────────────────
        # Il n'est PAS dans l'encart : ce n'est pas du texte d'auteur mais une
        # contrainte du mode, au même titre que « aucun son » en mapping. Il doit
        # donc s'annoncer ici — sinon il peut disparaître du payload sans que rien
        # ne le signale, ce qui est exactement ce qui s'est produit.
        if getattr(self, "_seq_mode", "live") == "mapping":
            param_lines.append(translate(
                "🔒 Verrou façade ajouté à l'envoi : appareil figé, aucun zoom, "
                "proportions du bâtiment identiques à chaque image"))

        # ── Verdict de la composition ─────────────────────────────────────────
        # Ce qui a été fait au prompt doit se lire ici, sinon un repli silencieux
        # passe pour un bug de l'application.
        if getattr(self, "_prompt_is_final", False):
            if getattr(self, "_final_was_composed", False):
                param_lines.append(translate(
                    "✓ Prose composée et vérifiée (structure de barre conservée)"))
            else:
                param_lines.append(
                    translate("⚠ Composition refusée") + " : "
                    + (getattr(self, "_final_why", "") or translate("raison inconnue"))
                    + " — " + translate("repli sur l'assemblage déterministe"))
            if getattr(self, "_final_from_cache", False):
                param_lines.append(translate(
                    "♻ Déjà composé pour ce plan — aucun crédit consommé"))
            if (getattr(self, "_final_engine", "") != self._get_model()
                    or getattr(self, "_final_mode_at_assembly", "")
                    != getattr(self, "_seq_mode", "live")):
                param_lines.append(translate(
                    "⚠ Le moteur ou le mode a changé depuis l'assemblage"))
        elif getattr(self, "_final_assembly_failed", False):
            param_lines.append(translate(
                "⚠ Prompt final indisponible — l'encart garde le prompt de travail"))

        # Son
        audio_on = (hasattr(self, "_audio_cb") and self._audio_cb and self._audio_cb.isChecked())
        subtitle_on = (hasattr(self, "_subtitle_cb") and self._subtitle_cb and self._subtitle_cb.isChecked())
        snd = []
        snd.append(f"Audio natif : {'✓' if audio_on else '✗'}")
        snd.append(f"Musique : {'✓' if music_on else '✗ → no background music injecté'}")
        snd.append(f"Sous-titres : {'✓' if subtitle_on else '✗ → no subtitles injecté'}")
        param_lines.append("Son : " + "  ·  ".join(snd))

        # Template / style vidéo
        if vs:
            _sname = (_sa.get_style() or {}).get("label", "Style")
            _vshort = vs[:80] + ("…" if len(vs) > 80 else "")
            param_lines.append(f"Template : {_sname} → « {_vshort} »")

        # ADN visuel
        seed = self._get_seed()
        if seed is not None:
            param_lines.append(f"ADN visuel : {seed} 🔒")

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
        # Les VIGNETTES se rafraîchissent avec le bandeau (2026-07-26). Elles
        # n'avaient qu'un seul point d'appel — un changement de casting — et
        # restaient donc figées quand on changeait de plan, de mood ou de mode.
        # En les branchant ici, le compteur « N image(s) envoyée(s) » et la bande
        # affichée ne peuvent plus diverger : ils bougent ensemble.
        self._refresh_ref_thumbs()

        ref_imgs = self._casting.get_ref_images()
        chars_missing = self._casting.get_chars_without_images()
        style_ref_path = getattr(self, "_style_ref_path", "")
        style_ref_active = bool(style_ref_path and os.path.isfile(style_ref_path))

        # Façade du bâtiment → image de référence en mode Mapping.
        facade_path = ""
        if getattr(self, "_seq_mode", "live") == "mapping":
            from core.live_building import get_building_ref
            facade_path = get_building_ref()
        facade_active = bool(facade_path and os.path.isfile(facade_path))

        lines = []
        if ref_imgs or style_ref_active or facade_active:
            # Compteur = longueur EXACTE de la liste affichée en vignettes
            # (2026-07-26). Il était recalculé à part et pouvait donc annoncer un
            # nombre que la bande ne montrait pas — mood et images d'inspiration
            # n'y étaient même pas comptés.
            total = len(self._all_reference_images())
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
            if facade_active:
                slots.append(f"Façade : {os.path.basename(facade_path)}")
            txt = f"◈ MODE RÉFÉRENCE ACTIF — {total} image(s) envoyée(s) à Seedance"
            if slots:
                txt += "\n   " + "  ·  ".join(slots)
            lines.append(txt)

        if facade_active:
            lines.append(
                "🌙 Mapping imposé : nuit + façade éclairée par la projection + "
                "fond NOIR PUR (#000000) — rendu projetable en réel.")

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

    _DUR_OPTIONS = [3, 4, 5, 6, 7, 8, 10, 12, 15]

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
        """Options de durée = fenêtre du moteur sélectionné (2026-08-09, parité
        Cinéma). Seedance 2.5 monte à 30 s — le plan-séquence long est le vrai
        gain pour le mapping ; le combo était figé à 15 s pour tous."""
        try:
            from core.target_engine import shot_duration_max
            hi = shot_duration_max(self._get_model())
        except Exception:
            hi = 15
        opts = [d for d in (3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30) if d <= hi]
        if opts == list(self._DUR_OPTIONS):
            return
        cur = self._get_duration()
        self._DUR_OPTIONS = opts           # attribut d'instance (masque la classe)
        if not hasattr(self, "cb_dur"):
            return
        locked = not self.cb_dur.isEnabled()   # verrou « durée de la séquence »
        # Multi-sélection : le repère « — s » reste en tête (chaque plan garde
        # sa durée) — il disparaissait au changement de moteur.
        multi = self.cb_dur.count() > 0 and self.cb_dur.itemText(0) == "— s"
        # Verrou de la séquence : on RELIT la durée du plan. Repartir de la valeur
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
        self.cb_ratio.setEnabled(key not in _FIXED_RATIO_ENGINES)
        self._rebuild_res_options(key)
        if hasattr(self, "_ref_compat_banner"):
            self._ref_compat_banner.setVisible(key in _TEXT_FALLBACK_ENGINES
                                               or str(key).startswith("aiodos:")
                                               or self._gen_is_text_only(key))
        self._refresh_distrib()
        # « Éléments injectés » relit la durée et la résolution du NOUVEAU
        # moteur (parité Cinéma, 2026-10-03).
        self._refresh_prompt_preview()

    def _rebuild_res_options(self, key: str):
        """Options du menu Résolution pour ce moteur — et pour le DISTRIBUTEUR
        qui le sert : seules ses résolutions, à son prix (parité Cinéma,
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

    # ── Distributeur (menu à côté du moteur, parité Cinéma 2026-10-04) ────────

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
            return native + sequence_engines(plain) + gen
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
        # 04/10/2026, parité Cinéma).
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
        la raison au survol ; rétablit l'état d'avant dès que c'est possible
        (parité Cinéma). Côté Live : « Utiliser les images du Mood » (images-clés
        du mapping) exige des images ET l'image de début / fin."""
        imgs_ok = bool(av.get("ref"))
        i2v_ok = bool(av.get("i2v"))
        mute_ok = bool(av.get("mute"))
        why_imgs = translate("Aucun distributeur activé ne peut recevoir d'images : "
                             "{why}").format(why=av.get("why_ref", ""))
        why_i2v = translate("Aucun distributeur activé ne propose l'image de début / fin "
                            "sur ce moteur : {why}").format(why=av.get("why_i2v", ""))
        rules = [
            # (case, rangée, autorisé, valeur imposée si interdit, raison)
            (getattr(self, "_use_mood_cb", None), getattr(self, "_use_mood_toggle_row", None),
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
        """Moteur de l'onglet = moteur VISÉ par le projet (parité Cinéma,
        2026-10-03). Appliqué quand ce moteur visé CHANGE — jamais par-dessus un
        choix fait ici à la main pour le même moteur visé."""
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
            return       # moteur visé absent du workflow séquences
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

    def _start_batch_generation(self, shots: list):
        count = len(shots)
        dlg = QMessageBox(self)
        dlg.setWindowTitle(translate("Génération en série"))
        # Qui facture : le distributeur RÉEL du moteur choisi (parité Cinéma,
        # 04/10/2026 — « fal.ai » était écrit en dur).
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
        self._await_final_then_generate()

    # Au-delà, on génère sans attendre plutôt que de bloquer la file.
    _LIVE_BATCH_FINAL_TIMEOUT_MS = 90000

    def _await_final_then_generate(self, waited_ms: int = 0):
        """Attend que le prompt final du plan soit prêt, puis génère.

        Sans cette attente, la file lançait la génération 120 ms après avoir
        sélectionné le plan — jamais assez pour un assemblage. Le MÊME plan aurait
        donc donné deux prompts différents selon qu'il part à l'unité ou en série.
        """
        from PyQt6.QtCore import QTimer
        try:
            _pret = (getattr(self, "_prompt_is_final", False)
                     or getattr(self, "_final_assembly_failed", False)
                     or getattr(self, "_final_compose_skipped", False)
                     or waited_ms >= self._LIVE_BATCH_FINAL_TIMEOUT_MS)
        except Exception:
            _pret = True
        if _pret:
            QTimer.singleShot(120, self.start_generation)
            return
        if waited_ms % 1050 == 0:
            self._show_batch_wait(waited_ms)
        QTimer.singleShot(150, lambda: self._await_final_then_generate(waited_ms + 150))

    def _show_batch_wait(self, waited_ms: int):
        """La file attend le prompt final du plan : la barre le DIT (parité Cinéma,
        04/10/2026 — elle n'apparaissait qu'au lancement de la génération)."""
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
        """Met à jour l'estimation de PRIX (rouge) : nb de plans sélectionnés × durée
        × prix/s du moteur ET de la résolution. Repli 1 plan (durée courante) si aucune
        sélection. Toujours indicatif — voir fal.ai."""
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

        # Toute la chaîne d'envoi lit des plans, des frames et des moods, tous rangés
        # SOUS le dossier de la séquence. Un autre onglet peut avoir déplacé le
        # namespace global entre-temps : on le repose avant de rien lire.
        try:
            sb_api.set_namespace(f"live_seq_{getattr(self, '_seq_mode', 'live')}")
        except Exception:
            pass

        prompt = self.prompt_ta.toPlainText().strip()
        if not prompt:
            QMessageBox.warning(self, "Prompt vide", "Écris un prompt avant de générer !")
            return

        # MODE FINAL : l'encart contient déjà le texte anglais assemblé en amont
        # (à la sélection du plan) et validé à l'écran. On ne le reconstruit pas —
        # tout ce qui suit ne s'applique qu'au prompt de travail français. Le
        # drapeau `prompt_is_final` posé dans params dit à l'envoi de ne pas le
        # retraduire : c'est ce qui rend l'encart WYSIWYG.
        _final_mode = bool(getattr(self, "_prompt_is_final", False))
        from ui.seed_reprise import is_exact as _seed_reprise_exact

        # UN seul prompt à sections → texte continu pour le moteur vidéo.
        # flatten() et NON video_of() (correctif 2026-07-26) : video_of ne gardait
        # QUE la section [🎬 ACTION] et jetait tout le reste — dont [🎨 STYLE VISUEL],
        # écrit depuis la note de réalisation, et [🖼️ TECHNIQUE]. Le style n'arrivait
        # donc jamais au moteur. flatten conserve toutes les sections, EXCLUT le son
        # (qui part au Sound Design) et retire les étiquettes « [🎬 ACTION] » — un
        # prompt final n'en contient jamais. Purement DÉTERMINISTE : la section
        # action passe mot pour mot, les beats début/milieu/fin sont intacts.
        from core.prompt_sections import flatten as _flatten
        prompt = _flatten(prompt) or prompt

        context     = self._casting.get_context()
        full_prompt = (context + prompt) if context else prompt

        # Framing prefix from shot focal — must come first so Seedance obeys the frame type.
        # En MAPPING : aucun préfixe de cadrage (cadre verrouillé, pas de valeur de plan).
        if self._active_shot and getattr(self, "_seq_mode", "live") != "mapping":
            _focal = self._active_shot.get("focal", "")
            if _focal:
                from core.camera_data import focal_to_framing_prefix
                _framing = focal_to_framing_prefix(_focal)
                if _framing:
                    full_prompt = f"{_framing} — {full_prompt}"

            # TOUS les réglages du plan, et pas seulement la focale (correctif
            # 2026-07-26, parité Cinéma) : core.shot_terms.camera_terms traduit
            # valeur, axe, mouvement, focale, distance, hauteur, vitesse et
            # profondeur de champ. Le Live n'en envoyait qu'UN sur huit — les
            # colonnes du tableau Séquences étaient saisissables mais mortes.
            # Déterministe : simple concaténation, aucun appel IA.
            # En MAPPING on ne touche à rien : la caméra y est verrouillée.
            try:
                from core.shot_terms import camera_terms
                _cam_bits = camera_terms(self._active_shot)
                # La focale est déjà rendue par le préfixe de cadrage ci-dessus.
                _cam_bits = [b for b in _cam_bits
                             if not (_focal and _focal.lower() in b.lower())]
                if _cam_bits:
                    full_prompt = f"{full_prompt} — {', '.join(_cam_bits)}"
            except Exception:
                pass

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
        if (hasattr(self, "_dyn_cam_cb") and self._dyn_cam_cb.isChecked()
                and not self._active_shot):
            full_prompt = (
                f"{full_prompt}, change the camera angle every 2 seconds "
                "alternating between several types of shots"
            )
        elif cam_suffix:
            full_prompt = f"{full_prompt}, {cam_suffix}"

        # Prise de vue réelle — ancrage filmique anti-CGI/3D
        # (ignoré si le style actif couvre déjà le registre live-action)
        _film_anchor_active = hasattr(self, "_film_anchor_cb") and self._film_anchor_cb.isChecked()
        _film_already_covered = style_api.get_style_key() in {"realistic"}
        if _film_anchor_active and not _film_already_covered:
            full_prompt = (
                f"{full_prompt}, shot on ARRI Alexa 35mm film, photorealistic live action footage, "
                "real human actors, authentic film grain, natural skin texture and pores, "
                "no CGI, no 3D render, no computer animation, no digital art, "
                "organic depth of field, natural practical lighting"
            )

        continuity = self._continuity_bar.build_continuity_prefix()
        if continuity:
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
        if not subtitle_on:
            full_prompt = f"{full_prompt}, no subtitles"

        # ── GRAMMAIRE DU MOTEUR + retrait des noms d'IP (2026-07-26) ─────────
        # Jusqu'ici, changer de moteur côté Live ne modifiait pas une virgule du
        # texte envoyé, et « façon Arcane » ou « style Ghibli » partaient tels
        # quels — un moteur les refuse ou les imite mal ; seuls les descripteurs
        # de style produisent le rendu.
        # core.live_prompt est DÉTERMINISTE : il réordonne selon la grammaire
        # attendue (champs Seedance, phrase continue Veo, directive Kling, prose)
        # et retire les noms de franchises. Aucun appel IA, aucune réécriture —
        # le corps du plan passe mot pour mot, les beats sont intacts.
        try:
            from core.live_prompt import assemble as _assemble
            full_prompt, self._last_ip_removed = _assemble(
                full_prompt, engine_key=self._get_model(),
                mode=getattr(self, "_seq_mode", "live"))
        except Exception:
            self._last_ip_removed = []

        # MODE FINAL — tout ce qui précède est écarté : l'encart contient déjà le
        # texte assemblé en amont, en anglais, injections écrites, et l'utilisateur
        # a pu le corriger à la main. Le reconstruire enverrait autre chose que ce
        # qu'il a relu. Les briques ci-dessus restent en place pour le prompt de
        # travail français, qui reste le chemin par défaut.
        if _final_mode:
            full_prompt = self.prompt_ta.toPlainText().strip()

        # Build composite reference mosaics — Seedance only
        _is_seedance = self._get_model() in _SEEDANCE_ENGINES
        _sends_refs = _is_seedance or self._get_model() in _REF_IMAGE_ENGINES
        from core.context import get_data_root as _get_data_root
        _ref_dir = os.path.join(_get_data_root(), "seedance_refs")
        _no_ref_global = getattr(self, "_no_ref_global_cb", None) and self._no_ref_global_cb.isChecked()
        # Distributeur qui ne peut recevoir AUCUNE image (sonde api/distrib_probe) :
        # cases grisées par l'onglet ; ceci couvre aussi le style et les images
        # d'inspiration, qui n'ont pas de case. La façade du mapping, elle, part
        # quand même : sans elle le plan n'a pas de sens, et l'envoi s'arrêtera
        # avant de payer en disant pourquoi (parité Cinéma, 2026-10-04).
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
        # Mode Mapping : la façade du bâtiment devient une image de référence
        # → Seedance génère la vidéo SUR la façade (comme les moods).
        if _is_seedance and getattr(self, "_seq_mode", "live") == "mapping":
            from core.live_building import get_building_ref
            _facade = get_building_ref()
            if _facade and os.path.isfile(_facade):
                ref_images = ref_images + [_facade]
                ref_image_roles = ref_image_roles + ["facade"]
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
        # pour que les mots-clés Seedance ne soient pas altérés par Claude Haiku
        _SHOT_TIME_EN = {
            "Jour":             "strict daylight, natural midday sun, bright neutral light, no golden hour, no sunset",
            "Nuit":             "nighttime scene, dark environment, night lighting, no daylight, moonlight or artificial light",
            "Lever du soleil":  "sunrise, warm golden morning light, sun just above the horizon, soft pink-orange sky",
            "Coucher du soleil":"sunset, golden hour, warm amber-orange light, sun low on the horizon",
        }
        _shot_time = (self._active_shot.get("shot_time") if self._active_shot else "") or ""
        time_suffix = _SHOT_TIME_EN.get(_shot_time, "")

        # ── Mode Mapping : recette des moods (nuit + noirs purs + façade verrouillée) ──
        # Le mapping se projette de nuit ; pour être projetable en vrai, les noirs
        # doivent être de VRAIS noirs (#000000). Consigne ajoutée APRÈS traduction.
        #
        # `_mapping_lock` isole la part TECHNIQUE de ce suffixe (appareil figé,
        # bâtiment jamais redimensionné) de sa part de STYLE (l'heure du jour).
        # Seule la part technique survit au mode final — cf. la clé "time_suffix"
        # du payload plus bas, et le pourquoi de cette séparation.
        _mapping_lock = ""
        if getattr(self, "_seq_mode", "live") == "mapping":
            _mapping_dna = (
                "night-time projection mapping: deep night, pitch-black sky, NO daylight; "
                "STATIC LOCKED CAMERA — absolutely no zoom, no push-in, no pull-out, "
                "no camera movement; framing, scale and position stay identical in every "
                "shot (fixed wide shot); the building's architecture itself NEVER rescales "
                "or slides — whenever the facade or its windows, doors and edges are "
                "visible, they stay at their exact reference position and scale, perfectly "
                "registered with the real building (the facade as a whole never shrinks, "
                "grows, zooms, stretches or changes proportions); the facade keeps the "
                "EXACT same width-to-height ratio, aspect and proportions in every single "
                "frame — no anamorphic stretch, no squash, no perspective breathing, its "
                "outline stays pixel-locked to its reference position; the building is a "
                "projection CANVAS, not a subject: "
                "the projected content may fully cover, hide, dissolve or transform the "
                "facade — it may appear, vanish into total darkness, or be completely "
                "replaced by the projected world, exactly as the shot describes; bold "
                "high-contrast luminous visuals on a PURE BLACK #000000 background, true "
                "deep blacks, unlit areas stay completely black; ALL luminous content "
                "stays STRICTLY INSIDE the building's silhouette — nothing crosses its "
                "outline, the sky and surroundings remain pure untouched black — ready "
                "to be projection-mapped onto the real building"
            )
            _mapping_lock = _mapping_dna
            time_suffix = (time_suffix + ", " + _mapping_dna) if time_suffix else _mapping_dna

        # Cohérence personnage — uniquement quand des personnages avec image sont présents
        _has_char_ref = "character" in ref_image_roles
        char_consistency_suffix = (
            "exact same person as the reference image, "
            "identical face features, same skin tone, same hair color and style, "
            "same clothing, strict visual consistency"
            if _has_char_ref else ""
        )

        # ADN visuel
        seed = self._get_seed()

        # I2V continuité depuis la dernière frame du plan précédent
        i2v_frame = self._continuity_bar.get_i2v_frame()
        # Raccord automatique — force I2V avec la dernière frame du plan précédent
        if not i2v_frame and getattr(self, "_raccord_auto_cb", None) and self._raccord_auto_cb.isChecked():
            _prev = getattr(self._continuity_bar, "_prev_shot", None)
            if _prev:
                _prev_frame = _shot_frame_path(_prev, "last")  # champ OU convention
                if _prev_frame:
                    i2v_frame = _prev_frame

        # Mapping : raccord par KEYFRAMES — les moods Kontext (fiables sur la façade)
        # servent d'images-clés. Début = mood du plan courant, fin = mood du plan
        # SUIVANT : le clip N se termine exactement sur l'image où le clip N+1
        # commence (raccord exact par construction), et chaque keyframe est générée
        # depuis la MÊME façade d'origine (aucune dérive cumulative).
        # Option « Utiliser les images du Mood » (RENDU & AUDIO, cochée par défaut).
        # Décochée → on N'UTILISE PAS les moods comme images-clés : Seedance génère
        # depuis la seule façade (envoyée en référence, rôle « facade ») avec une
        # consigne de RESPECT STRICT (façade reproduite à l'identique, ni zoom, ni
        # déplacement, mêmes proportions, éléments au même endroit — visibles ou non).
        _use_mood = (not hasattr(self, "_use_mood_cb")) or self._use_mood_cb.isChecked()
        if (getattr(self, "_seq_mode", "live") == "mapping" and not _use_mood):
            _facade_strict = (
                ", the REFERENCE FACADE IMAGE is the exact canvas: reproduce that building "
                "facade IDENTICALLY — same position, same framing, same scale and "
                "proportions, every architectural element (windows, doors, metal structure, "
                "stage) at the EXACT same place as in the reference; NO zoom, NO crop, NO "
                "shift, NO reframing of the facade; only the projected light/content changes "
                "— facade elements may be lit or unlit but are NEVER moved, resized or "
                "repositioned"
            )
            _mapping_lock = ((_mapping_lock + _facade_strict) if _mapping_lock
                             else _facade_strict.lstrip(", "))
            time_suffix = (time_suffix + _facade_strict) if time_suffix else _facade_strict.lstrip(", ")

        # ── MÉTHODE DEUX PLAQUES (demande Matthieu 2026-07-27) ────────────────
        # Le plan PART de la dernière frame rendue du plan précédent et ARRIVE sur
        # le Mood du plan courant. Le clip suivant repart de SA dernière frame, et
        # ainsi de suite : la continuité d'un plan à l'autre est conservée ET
        # chaque plan atterrit sur l'image validée à l'écran.
        #
        # Les deux réglages précédents étaient EXCLUSIFS et se volaient l'image de
        # départ : le raccord seul perdait le Mood (« le rendu ne ressemble pas au
        # Mood »), le Mood seul perdait la continuité (« je n'ai plus de raccords »).
        # Aucun des deux ne décrivait ce qui est voulu.
        #
        # ⚠ Deux notes du dépôt se contredisent sur end_image_url : un commentaire
        # du 2026-07-09 affirme que Seedance 2.0 i2v ne l'exploite pas (feature
        # 1.5 Pro), tandis que la doctrine de core/live_bar en fait ce qui verrouille
        # l'image d'arrivée. La plomberie existe des deux côtés (api/real.py
        # l'envoie déjà) ; c'est le rendu réel qui tranchera. Rien n'est perdu si le
        # moteur l'ignore : le départ reste le raccord, comme avant.
        end_frame = ""
        self._anchor_kind = "raccord" if i2v_frame else ""
        if (getattr(self, "_seq_mode", "live") == "mapping" and self._active_shot
                and _use_mood):
            from core import live_chain as _lc
            if _lc.get_gen_mode() == _lc.MODE_CHAIN:
                # ── CHAÎNE D'IMAGES (spec Matthieu 2026-07-30) : départ = mood
                # du plan précédent (image de départ état 0 pour le plan 1),
                # arrivée = mood du plan. La frame vidéo extraite est IGNORÉE —
                # c'est elle qui transportait le rognage Seedance de plan en
                # plan. Sans mood du tout, on retombe sur le comportement
                # d'aujourd'hui (raccord/t2v), rien n'est perdu.
                _ks, _ke = self._chain_keyframes(self._active_shot)
                if _ke:
                    if _ks:
                        i2v_frame, end_frame = _ks, _ke
                        self._anchor_kind = "chaine"
                    else:
                        # Premier plan sans image de départ : le mood est le
                        # seul point d'ancrage — comme aujourd'hui.
                        i2v_frame = _ke
                        self._anchor_kind = "mood"
            else:
                kf_start, _ = self._get_mapping_keyframes(self._active_shot)
                if kf_start:
                    # Confinement façade : mood masqué (noir pur hors
                    # silhouette) avant l'envoi — copie en cache, le mood reste
                    # intact à l'écran. DÉBRAYABLE depuis le 2026-07-30 :
                    # l'audit a montré que le masque ne s'appliquait en fait
                    # JAMAIS (façade RGBA refusée en silence) — réparé, il
                    # RÉACTIVERAIT un confinement que les bons rendus récents
                    # n'ont jamais subi. Il ne s'applique que case cochée.
                    if (getattr(self, "_facade_mask_cb", None)
                            and self._facade_mask_cb.isChecked()):
                        from core.live_mapping import masked_keyframe
                        from core.live_building import get_building_ref
                        from core.context import get_data_root
                        _bref = get_building_ref()
                        if _bref:
                            kf_start = masked_keyframe(kf_start, _bref,
                                                       get_data_root())
                    if i2v_frame:
                        # Une frame précédente existe → elle reste le DÉPART, le
                        # Mood devient l'ARRIVÉE. Cas courant à partir du plan 2.
                        end_frame = kf_start
                        self._anchor_kind = "raccord+mood"
                    else:
                        # Aucun plan précédent rendu (premier plan, ou frame
                        # effacée) : le Mood est le seul point d'ancrage.
                        i2v_frame = kf_start
                        self._anchor_kind = "mood"

        params = {
            "mode":                    "i2v" if i2v_frame else "t2v",
            "prompt":                  full_prompt,
            # En mode final les suffixes sont NEUTRALISÉS : ils sont déjà écrits
            # dans le texte relu à l'écran. Les laisser les ferait recoller une
            # seconde fois à l'envoi — doublons dans le payload.
            "style_suffix":            "" if _final_mode else video_suffix,
            "no_music_suffix":         "" if _final_mode else no_music_suffix,
            # EXCEPTION — en mapping, ce suffixe n'est pas du style : il porte le
            # VERROU GÉOMÉTRIQUE (appareil figé, façade jamais redimensionnée ni
            # déplacée, proportions identiques à chaque image). Le neutraliser
            # comme les autres l'a fait disparaître du payload dès que l'encart
            # passait en mode final — c'est-à-dire toujours, la file attendant ce
            # drapeau pour lancer. Le bâtiment dérivait alors sans que rien, dans
            # le texte envoyé, ne le lui interdise. Seule la part technique repart
            # ici : l'heure du jour, elle, est déjà écrite dans le texte relu.
            "time_suffix":             (_mapping_lock if _final_mode else time_suffix),
            "char_consistency_suffix": "" if _final_mode else char_consistency_suffix,
            "creative_suffix":         ("" if _final_mode
                                        else self._creative.get_creative_suffix()),
            # Sans ce drapeau, l'envoi repasserait le texte anglais déjà validé à
            # la traduction : ce qui part ne serait plus ce qui a été relu.
            "prompt_is_final":         _final_mode,
            # Reprise d'un plan de l'Historique, prompt d'origine intact : il part
            # mot pour mot, sans aucun ajout — le verrou du mapping y est DÉJÀ
            # écrit, puisque c'est le texte réellement envoyé la première fois.
            "prompt_exact":            _final_mode and _seed_reprise_exact(self),
            "safety_tolerance_override": str(self._creative.get_safety_tolerance()),
            "model":          self._get_model(),
            "duration":       self._get_duration(),
            "resolution":     (self.cb_res.currentData() or self.cb_res.currentText()),
            "aspect_ratio":   self.cb_ratio.currentText().split(" ")[0],
            "shot_title":     self._active_shot_title,
            # En mapping le son n'est JAMAIS généré — le son, c'est le set. La case
            # à cocher ne doit pas pouvoir le rallumer par inadvertance.
            "audio":          (False if getattr(self, "_seq_mode", "live") == "mapping"
                               else audio_on),
            "ref_images":      ref_images,
            "ref_image_roles": ref_image_roles,
            "style_ref_path":  self._style_ref_path if _style_ref_active else "",
            "decor_ref_free":  self._casting.get_decor_ref_free(),
        }
        if seed is not None:
            params["seed"] = seed
        if i2v_frame and end_frame:
            # Deux keyframes de résolutions différentes laissent le moteur
            # unifier LUI-MÊME — recadrages internes = dérive de façade
            # garantie par construction (constat Matthieu 2026-07-29 :
            # frame de raccord extraite à la résolution du clip, 1280×720 en
            # 720p, contre un mood 1920×1080). La frame de raccord est
            # conformée aux dimensions du Mood, qui porte la géométrie de la
            # plaque.
            from core.video_utils import match_image_size
            i2v_frame = match_image_size(i2v_frame, end_frame)
        if i2v_frame:
            params["image_path"] = i2v_frame
        if end_frame:
            params["end_image_path"] = end_frame   # keyframe d'arrivée (mood du plan suivant)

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
        # L'assemblage du prompt final aussi : sans ça, un worker de composition
        # continue de tourner après l'annulation et sa barre reste à l'écran.
        if getattr(self, "_final_compose_worker", None) is not None:
            abandon_thread(self._final_compose_worker)
            self._final_compose_worker = None
        self._hide_ai_busy()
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

        entry = {**result, "status": "done"}
        save_to_history(entry)
        self.generation_done.emit(entry)

        davinci_msg = ""
        local_path = ""

        # Live : sauvegarde locale uniquement (le clip part ensuite vers Resolume
        # via la Vidéothèque) — jamais d'import DaVinci.
        self.progress.update(100, "Sauvegarde du clip…")
        shot_title = result.get("shot_title") or self._active_shot_title
        ir = download_result(result, get_output_dir(), shot_title=shot_title)
        if ir["mock"]:
            pass
        elif ir["success"]:
            local_path = ir.get("local_path", "")
            # Le fichier rejoint l'entrée d'historique : la Vidéothèque peut
            # alors proposer « Reprendre » sur ce clip.
            try:
                from core.history import note_local_path
                note_local_path(entry, local_path)
            except Exception:
                pass
            davinci_msg = f"\n\n◈ Vidéo sauvegardée :\n{local_path}"
            # FilmCraft (27/10/2026, parité Cinéma) : import automatique s'il est
            # ouvert et relié — chutier PANDORA/SQnn.
            try:
                from ui.filmcraft_ui import send_clip
                send_clip(local_path, dict(getattr(self, "_active_shot", None) or {}))
            except Exception:
                pass
        else:
            davinci_msg = f"\n\n◈ Téléchargement échoué : {ir['error']}"

        # ── Conformation à la durée musicale exacte ───────────────────────────
        # Seedance ne génère qu'en secondes ENTIÈRES ; le calage musical produit
        # des durées en mesures (5.625 s…). Retime léger ffmpeg → le clip dure
        # EXACTEMENT la durée du plan : plus de dérive cumulée en timeline
        # (DaVinci) et les cuts restent sur les drops. Première/dernière frame
        # préservées → raccords par keyframes intacts.
        # La cible est la durée EXACTE de la barre quand le plan la porte
        # (`duration_exact`, écrit par le découpage qui connaît BPM et nombre de
        # temps). Correctif 2026-07-26 : jusqu'ici on passait `duration`, que
        # core.music_align.conform_durations_to_set a déjà arrondi à l'entier —
        # le retime recevait donc la valeur arrondie et ne pouvait pas corriger
        # l'arrondi. Il rattrapait seulement l'imprécision du moteur, jamais le
        # décalage musical pour lequel il a été écrit. Repli sur l'entier tant
        # qu'un plan ne porte pas encore sa durée exacte.
        # Débrayable depuis RENDU & AUDIO (demande Matthieu 2026-07-28) — la
        # garde getattr suit le motif des autres cases : sans la case, le
        # comportement historique (recalage appliqué) est conservé.
        if (local_path and self._active_shot
                and (not getattr(self, "_conform_cb", None)
                     or self._conform_cb.isChecked())):
            try:
                _target = float(self._active_shot.get("duration_exact", 0) or 0)
            except (TypeError, ValueError):
                _target = 0.0
            if _target <= 0:
                try:
                    _target = float(self._active_shot.get("duration", 0) or 0)
                except (TypeError, ValueError):
                    _target = 0.0
            if _target > 0:
                try:
                    from core.video_conform import conform_clip
                    _cf = conform_clip(local_path, _target)
                    if _cf["conformed"]:
                        davinci_msg += (f"\n♫ Conformé : {_cf['actual']:.2f}s → "
                                        f"{_cf['target']:.3f}s (calage musical)")
                except Exception:
                    pass

        # ── Verrouillage façade (option) : noir pur garanti hors silhouette ───
        if (local_path and getattr(self, "_seq_mode", "live") == "mapping"
                and getattr(self, "_facade_lock_cb", None)
                and self._facade_lock_cb.isChecked()):
            try:
                from core.live_mapping import lock_video_to_facade
                from core.live_building import get_building_ref
                from core.context import get_data_root
                if lock_video_to_facade(local_path, get_building_ref(),
                                        get_data_root()):
                    davinci_msg += "\n▦ Verrouillé au masque de façade"
            except Exception:
                pass

        # ── Sound design auto : génère l'ambiance SFX du plan en parallèle ────
        if (getattr(self, "_sfx_auto_cb", None) and self._sfx_auto_cb.isChecked()
                and self._active_shot):
            from core.prompt_sections import sound_of as _sound_of
            _sp = (_sound_of(self._active_shot.get("seedance_prompt", "") or "")
                   or (self._active_shot.get("sound_prompt", "") or "")).strip()
            if _sp:
                try:
                    from api.tts import SFX1Worker
                    from core.context import get_data_root
                    _dur = float(self._active_shot.get("duration", 5.0) or 5.0)
                    _lbl = (shot_title or f"plan_{self._active_shot.get('number', '')}") + "_sfx"
                    _w = SFX1Worker(_sp, max(1.0, min(60.0, _dur)), label=_lbl,
                                    out_dir=os.path.join(get_data_root(), "live_sound_design"))
                    self._sfx_workers.append(_w)
                    _w.finished.connect(
                        lambda _p, w=_w: self._sfx_workers.remove(w)
                        if w in self._sfx_workers else None)
                    _w.failed.connect(
                        lambda _e, w=_w: self._sfx_workers.remove(w)
                        if w in self._sfx_workers else None)
                    _w.start()
                except Exception:
                    pass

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
                    # et rendu, mais sans image_path/last_frame_path la CHAÎNE
                    # D'IMAGES et les raccords cassent au plan suivant —
                    # l'utilisateur doit le voir tout de suite. Le bloc reste
                    # protégé : un échec ici ne doit pas arrêter la file.
                    try:
                        self.progress.set_error(
                            translate("Clip généré, mais frames de raccord "
                                      "non enregistrées : ")
                            + str(_e_frames)[:120])
                    except Exception:
                        pass

        # Rafraîchit la bande Conducteur → la DERNIÈRE frame rendue (et sa croix
        # d'effacement) apparaît dès la fin de l'export. Sans ça, les vignettes
        # restaient sur les badges #N tant qu'on ne rechargeait pas la page.
        try:
            self._storyboard.refresh()
        except Exception:
            pass

        # Synchro décor (même axe) : fige le fond du 1er plan d'un (décor + axe)
        if (local_path and os.path.isfile(local_path) and self._active_shot
                and getattr(self, "_decor_sync_cb", None) and self._decor_sync_cb.isChecked()):
            self._maybe_capture_decor_bg(local_path, self._active_shot)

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

    # ── Sélecteur de séquence Live / Mapping ──────────────────────────────────

    def _make_seq_btn(self, label: str, mode: str) -> QPushButton:
        b = QPushButton(label)
        b.setCheckable(True)
        b.setFixedHeight(30)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        b.clicked.connect(lambda checked=False, m=mode: self._set_seq_mode(m))
        return b

    def _apply_seq_style(self):
        _acc = C.get("accent", "#7c6bff")
        for b, m in ((self._btn_seq_live, "live"), (self._btn_seq_mapping, "mapping")):
            active = (self._seq_mode == m)
            b.setChecked(active)
            b.setStyleSheet(
                f"QPushButton{{background:{'rgba(78,205,196,0.16)' if active else 'transparent'};"
                f"color:{_acc if active else C['text_secondary']};"
                f"border:1px solid {_acc if active else C['border']};border-radius:7px;"
                f"font-size:11px;font-weight:700;padding:0 14px;}}"
                f"QPushButton:hover{{border-color:{_acc};}}")

    def _set_seq_mode(self, mode: str):
        self._seq_mode = mode if mode in ("live", "mapping") else "live"
        import core.storyboard as _sb
        _sb.set_namespace(f"live_seq_{self._seq_mode}")
        self._apply_seq_style()
        if hasattr(self, "_storyboard"):
            self._storyboard.set_namespace(f"live_seq_{self._seq_mode}")
            self._storyboard.refresh()
        if hasattr(self, "_ref_mode_banner"):
            self._update_injection_banner()
        # Mapping = séquence continue → on active le raccord automatique par défaut
        # (la dernière frame d'un plan devient la 1re du suivant). Décochable pour
        # des loops indépendants.
        if self._seq_mode == "mapping" and getattr(self, "_raccord_auto_cb", None):
            self._raccord_auto_cb.setChecked(True)
        # Mapping = caméra fixe → on retire l'option « Caméra dynamique ».
        if getattr(self, "_dyn_cam_toggle_row", None):
            self._dyn_cam_toggle_row.setVisible(self._seq_mode != "mapping")
            if self._seq_mode == "mapping" and getattr(self, "_dyn_cam_cb", None):
                self._dyn_cam_cb.setChecked(False)
        # Le mode de génération (frame vidéo / chaîne d'images) n'a de sens
        # qu'en mapping — la ligne se retire du RENDU & AUDIO en séquence Live.
        if getattr(self, "_gen_mode_row", None):
            self._gen_mode_row.setVisible(self._seq_mode == "mapping")
            self._refresh_gen_mode_combo()

    def _on_gen_mode_changed(self, *args):
        """Choix utilisateur du mode de génération mapping → écrit le champ
        UNIQUE partagé (core/live_chain) que la page Séquence lit aussi."""
        from core import live_chain as _lc
        try:
            _lc.set_gen_mode(self._gen_mode_combo.currentData()
                             or _lc.MODE_FRAMES)
        except Exception:
            pass
        try:
            self._refresh_prompt_preview()
        except Exception:
            pass

    def _refresh_gen_mode_combo(self):
        """Recale le combo sur le champ persisté — jamais l'inverse : un
        chargement ne doit pas écrire (le combo n'écrit que sur `activated`)."""
        from core import live_chain as _lc
        try:
            _i = self._gen_mode_combo.findData(_lc.get_gen_mode())
            if _i >= 0 and _i != self._gen_mode_combo.currentIndex():
                self._gen_mode_combo.setCurrentIndex(_i)
        except Exception:
            pass

    # ── Référence bâtiment (façade) ──────────────────────────────────────────

    def _facade_mask_status(self) -> tuple:
        """(chemin_masque, couverture) pour la façade courante — memoizé par
        (chemin, mtime) : l'encart d'envoi se rafraîchit à chaque frappe, on
        ne refait pas l'analyse PIL à chaque fois.

        chemin_masque = "" si le masque est indisponible ; la couverture
        (part du cadre éclairée, -1 si illisible) n'est mesurée que dans ce
        cas — c'est la matière du diagnostic affiché. L'audit du 2026-07-30 a
        montré des semaines de dégradation muette : ce statut existe pour que
        l'encart puisse DIRE quand le confinement ne s'appliquera pas."""
        try:
            from core.live_building import get_building_ref
            from core.context import get_data_root
            ref = get_building_ref()
            if not ref or not os.path.isfile(ref):
                return "", -1.0
            key = (ref, os.path.getmtime(ref))
            memo = getattr(self, "_facade_mask_memo", None)
            if memo and memo[0] == key:
                return memo[1]
            from core.live_mapping import ensure_facade_mask, facade_mask_coverage
            mask = ensure_facade_mask(ref, get_data_root())
            cov = -1.0 if mask else facade_mask_coverage(ref)
            self._facade_mask_memo = (key, (mask, cov))
            return mask, cov
        except Exception:
            return "", -1.0

    def _refresh_bref(self):
        while self._bref_row.count():
            it = self._bref_row.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
        from core.live_building import get_building_ref
        path = get_building_ref()
        if path and os.path.isfile(path):
            thumb = QLabel()
            thumb.setFixedSize(64, 40)
            thumb.setStyleSheet("border-radius:4px;")
            pix = QPixmap(path)
            if not pix.isNull():
                thumb.setPixmap(pix.scaled(64, 40, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                           Qt.TransformationMode.SmoothTransformation))
            self._bref_row.addWidget(thumb)
            _btn_chg = QPushButton("Remplacer")
            _btn_rm  = QPushButton("✕")
            for _b in (_btn_chg, _btn_rm):
                _b.setFixedHeight(26)
                _b.setCursor(Qt.CursorShape.PointingHandCursor)
            _btn_chg.setStyleSheet(
                f"QPushButton{{background:transparent;color:{C['text_secondary']};"
                f"border:1px solid {C['border']};border-radius:6px;font-size:10px;"
                f"font-weight:600;padding:0 10px;}}"
                f"QPushButton:hover{{color:{C['text_primary']};border-color:{C['border_bright']};}}")
            _btn_rm.setFixedWidth(26)
            _btn_rm.setStyleSheet(
                f"QPushButton{{background:transparent;color:{C['text_dim']};"
                f"border:1px solid {C['border']};border-radius:6px;font-size:10px;font-weight:700;}}"
                f"QPushButton:hover{{color:#fff;background:{C['red']};border-color:{C['red']};}}")
            _btn_chg.clicked.connect(self._on_pick_bref)
            _btn_rm.clicked.connect(self._on_clear_bref)
            self._bref_row.addWidget(_btn_chg)
            self._bref_row.addWidget(_btn_rm)
        else:
            _btn_add = QPushButton("▦  Choisir la façade")
            _btn_add.setFixedHeight(28)
            _btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
            _btn_add.setStyleSheet(
                f"QPushButton{{background:transparent;color:{C['text_dim']};"
                f"border:1px dashed {C['border_bright']};border-radius:6px;"
                f"font-size:10px;font-weight:600;padding:0 12px;}}"
                f"QPushButton:hover{{color:{C['accent']};border-color:{C['accent']};}}")
            _btn_add.clicked.connect(self._on_pick_bref)
            self._bref_row.addWidget(_btn_add)
        self._bref_row.addStretch()

    def _on_pick_bref(self):
        from PyQt6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getOpenFileName(
            self, "Choisir la façade du bâtiment", "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp);;Tous les fichiers (*)")
        if path:
            from core.live_building import set_building_ref
            set_building_ref(path)
            self._refresh_bref()
            if hasattr(self, "_ref_mode_banner"):
                self._update_injection_banner()

    def _on_clear_bref(self):
        from core.live_building import clear_building_ref
        clear_building_ref()
        self._refresh_bref()
        if hasattr(self, "_ref_mode_banner"):
            self._update_injection_banner()

    def _get_mapping_keyframes(self, shot: dict) -> tuple[str, str]:
        """Raccord par images-clés (Mapping) : mood actif du plan = image de DÉBUT,
        mood actif du plan SUIVANT = image de FIN. Renvoie ("", "") si pas de mood.

        Le namespace est réaffirmé (2026-07-27) : les moods sont rangés SOUS le
        dossier de la séquence (core.storyboard.get_apercu_dir → _sb_dir →
        _NAMESPACE). Un namespace déplacé par un autre onglet faisait chercher les
        moods du Mapping dans le dossier du Live — aucun trouvé, donc aucune
        image-clé, donc un envoi en t2v où le Mood n'atteignait jamais le moteur.
        C'est ce que Matthieu a constaté : façade + références envoyées, Mood absent.
        """
        try:
            sb_api.set_namespace(f"live_seq_{getattr(self, '_seq_mode', 'live')}")
        except Exception:
            pass

        def _active_mood(s: dict) -> str:
            try:
                ap = sb_api.load_apercus(s.get("id", ""))
                paths = [p for p in ap.get("paths", []) if os.path.isfile(p)]
                if not paths:
                    return ""
                idx = min(ap.get("active_idx", 0), len(paths) - 1)
                return paths[idx]
            except Exception:
                return ""

        start = _active_mood(shot)
        if not start:
            return "", ""
        end = ""
        try:
            def _num(s):
                try:
                    return int(s.get("number") or 0)
                except (TypeError, ValueError):
                    return 0
            cur = _num(shot)
            nxt = None
            for s in sorted(sb_api.list_shots(), key=_num):
                if _num(s) > cur:
                    nxt = s
                    break
            if nxt:
                end = _active_mood(nxt)
        except Exception:
            pass
        return start, end

    def _chain_keyframes(self, shot: dict) -> tuple:
        """Keyframes du mode CHAÎNE D'IMAGES (spec Matthieu 2026-07-30) :
        départ = mood ACTIF du plan précédent (image de départ dédiée — état 0
        — pour le premier plan), arrivée = mood ACTIF du plan courant. Renvoie
        ("", "") sans mood ; ("", mood) pour un premier plan sans image de
        départ.

        Toujours des IMAGES générées, jamais une frame extraite d'un clip : la
        chaîne ne ré-ingère aucun pixel produit par Seedance, le rognage moteur
        ne peut donc plus s'accumuler de plan en plan. Le départ du plan N EST
        le fichier d'arrivée du plan N-1 → raccord exact par identité.

        AUCUN masquage ici — décision Matthieu (crainte de parasitage,
        2026-07-30) : les images partent telles que validées à l'écran. Le
        masque façade a depuis été RÉPARÉ (alpha composé sur noir + sortie
        binaire idempotente, même jour) — ne PAS le brancher sur la chaîne
        sans décision explicite de Matthieu ; en mode frames il est désormais
        débrayable (case « Confiner les keyframes au masque de façade »)."""
        try:
            sb_api.set_namespace(f"live_seq_{getattr(self, '_seq_mode', 'live')}")
        except Exception:
            pass
        from core import live_chain as _lc
        end = _lc.active_mood(shot)
        if not end:
            return "", ""
        return _lc.chain_start_for(shot), end

    def refresh(self):
        # Recale le namespace sur la séquence sélectionnée (Live/Mapping) avant lecture.
        import core.storyboard as _sb
        _sb.set_namespace(f"live_seq_{getattr(self, '_seq_mode', 'live')}")
        self._casting.refresh()
        self._storyboard.set_namespace(
            f"live_seq_{getattr(self, '_seq_mode', 'live')}")
        self._storyboard.refresh()
        self._camera_picker.refresh()
        self._refresh_style_badge()
        # Le mode de génération est PAR PROJET : le recaler à chaque refresh
        # (changement de projet ou modification depuis la page Séquence).
        if hasattr(self, "_gen_mode_combo"):
            self._refresh_gen_mode_combo()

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
