# -*- mode: python ; coding: utf-8 -*-
#
# pandora.spec — PyInstaller build spec for PANDORA v1.3.0 (Cinéma + Live)
#
# Multi-plateforme : Windows (build.ps1) et macOS (.app via BUNDLE, compilé sur
# un runner GitHub Actions — PyInstaller ne cross-compile pas).
#
# Prérequis :
#   python tools/make_ico.py     # Windows : génère assets/pandora_badge.ico
#   python tools/make_icns.py    # macOS   : génère assets/pandora_badge.icns
#   pip install pyinstaller
#   pyinstaller pandora.spec     # produit dist/PANDORA/ (+ dist/PANDORA.app sur mac)

import os
import sys

block_cipher = None


def _app_version() -> str:
    """Version LUE dans core/version.py — jamais recopiée à la main.

    Le .app macOS annonçait encore 1.3.5 alors que l'application était en 2.0.0
    (constat Matthieu 2026-07-25) : un numéro recopié finit toujours par diverger.
    Lecture par expression régulière plutôt qu'import : le .spec est exécuté par
    PyInstaller dans un contexte où le paquet `core` n'est pas forcément importable.
    """
    import re as _re
    try:
        with open(os.path.join("core", "version.py"), encoding="utf-8") as _f:
            _m = _re.search(r'VERSION\s*=\s*["\']([^"\']+)["\']', _f.read())
        if _m:
            return _m.group(1)
    except Exception:
        pass
    return "0.0.0"


_VERSION = _app_version()

_IS_MAC = sys.platform == "darwin"
_ICO  = os.path.join("assets", "pandora_badge.ico")
_ICNS = os.path.join("assets", "pandora_badge.icns")

# Binaires ffmpeg — inclus s'ils sont présents dans le dossier racine du projet.
# build.ps1 (Windows) / le workflow GitHub Actions (mac) les téléchargent avant
# de lancer PyInstaller. Sur mac les binaires n'ont pas d'extension .exe.
_FFMPEG_NAMES = ("ffmpeg", "ffprobe") if _IS_MAC else ("ffmpeg.exe", "ffprobe.exe")
_FFMPEG_BINS = [
    (exe, ".")
    for exe in _FFMPEG_NAMES
    if os.path.isfile(exe)
]

# ── Dictée vocale d'ORAKLE (27/10/2026) : Whisper local (faster-whisper +
# CTranslate2, détecteur de voix Silero en .onnx) et micro (sounddevice +
# PortAudio). collect_all embarque leurs DLL et leurs fichiers de données ; les
# modèles Whisper NE sont PAS embarqués (téléchargés au premier usage, dans le
# cache partagé avec ORAKLE). Même choix que orakle.spec dans le dépôt d'ORAKLE.
from PyInstaller.utils.hooks import collect_all

_DICTATION_DATAS, _DICTATION_BINS, _DICTATION_HIDDEN = [], [], []
for _pkg in ("faster_whisper", "ctranslate2"):
    try:
        _d, _b, _h = collect_all(_pkg)
    except Exception:
        continue
    _DICTATION_DATAS += _d
    _DICTATION_BINS += _b
    _DICTATION_HIDDEN += _h

a = Analysis(
    ["main.py"],
    # studio_images/ contient l'app « Image IA » importée à plat (import config,
    # window, …) → on l'ajoute au chemin d'analyse pour résoudre ses modules.
    pathex=[".", "studio_images"],
    binaries=_FFMPEG_BINS + _DICTATION_BINS,
    datas=[
        # Tout le dossier assets (icônes, badges, style_refs, svg)
        ("assets", "assets"),
        # Chartes d'utilisation FR + EN (lues par dialog_eula.py via sys._MEIPASS)
        ("EULA.txt", "."),
        ("EULA_EN.txt", "."),
        # Scripts DaVinci — copiés dans Fusion/Scripts/Utility par PANDORA
        ("davinci/bridge_server.py", "davinci"),
        ("davinci/pandora_send.py",  "davinci"),
        # Licence et notice du moteur d'ORAKLE copié dans orakle_engine/ (GPL-3.0 ;
        # PANDORA lui-même est sous Apache 2.0 depuis la 2.7.0, voir NOTICE)
        ("orakle_engine/LICENSE", "orakle_engine"),
        ("orakle_engine/NOTICE", "orakle_engine"),
        # Onglet « 3D » (29/10/2026) : vue d'ARKLIGHT reprise à l'identique (three.js,
        # modules partagés) et couche web de PANDORA, servies par le schéma pandora3d:
        ("arklight_engine", "arklight_engine"),
        ("scene3d_web", "scene3d_web"),
    ] + _DICTATION_DATAS,
    hiddenimports=[
        # Pillow
        "PIL",
        "PIL._imaging",
        "PIL.Image",
        "PIL.PngImagePlugin",
        "PIL.JpegImagePlugin",
        # ── Écoute des voix dans la page Doublage (ui/audio_preview.py) ───────
        # QtMultimedia est importé PARESSEUSEMENT et dans un try : l'analyse
        # statique de PyInstaller ne le voit donc pas. Sans ces deux lignes, le
        # bouton « Écouter » marcherait en développement et retomberait
        # silencieusement sur le lecteur système dans l'installeur.
        "PyQt6.QtMultimedia",
        "PyQt6.QtMultimediaWidgets",
        # ── Analyse musicale (Scénario → « Musiques du set ») ──────────────────
        # Moteur librosa PARTAGÉ avec PANDORA | Live, désormais embarqué dans le
        # build Cinéma pour le travail en clip (BPM + drops → découpage calé).
        # +~250 Mo assumés. numpy/scipy sont donc retirés des excludes ci-dessous.
        # NB : numba peut nécessiter un ajustement au build (hook PyInstaller).
        "numpy",
        "scipy",
        "scipy.signal",
        "librosa",
        "soundfile",
        "audioread",
        "lazy_loader",
        "pooch",
        "numba",
        # Réseau (anthropic / fal-client)
        "httpx",
        "httpcore",
        "httpcore._async",
        "httpcore._sync",
        "anyio",
        "anyio._backends._asyncio",
        "sniffio",
        "h11",
        "certifi",
        "charset_normalizer",
        "urllib3",
        "idna",
        # fal_client
        "websockets",
        "aiofiles",
        # Anthropic
        "anthropic",
        "anthropic._streaming",
        # PyQt6
        "PyQt6.sip",
        # ── Modules importés LAZY (dans des fonctions) → invisibles à l'analyse
        #    statique de PyInstaller. À déclarer pour le build Cinéma (aucun n'importe
        #    de module Live). ──────────────────────────────────────────────────────
        "api.lipsync", "api.shot_lipsync", "core.dialogue",   # lip-sync Studio IA + DaVinci
        "api.face_swap",     # « Changer un visage / le décor » → Pixverse Swap
        "ui.file_dialogs",   # dialogues fichiers non-natifs + vignettes d'images
        # Arborescence + chaîne d'images (2026-07-30) : importés uniquement
        # dans des corps de fonction — déclarés par prudence (doctrine du spec).
        "core.project_layout", "core.live_chain",
        # Modules externes + images ComfyUI + IA locales (2026-09-24) : registre,
        # fenêtre, bandeau, section, catalogue, contrat, appel unique, panneau —
        # tous importés dans des corps de fonction (même doctrine).
        "core.externals", "api.external_install", "ui.dialog_external",
        "ui.external_banner", "ui.externals_section", "ui.dialog_comfy_install",
        "core.comfy", "core.comfy_workflow", "core.comfy_catalog", "core.comfy_image",
        "core.image_call", "core.local_llm", "ui.local_ai_panel", "core.markers",
        "core.comfy_video", "ui.external_autostart", "api.comfy_edit",
        # « Changer le décor · acteurs intacts » (2026-09-28) : worker et panneau
        # importés dans des corps de fonction des deux onglets « Modifier des clips ».
        "core.decor_swap", "api.decor_swap", "ui.decor_swap_options",
        # ── Studio Images (onglet « Image IA ») ───────────────────────────────
        # Modules importés à plat au runtime via sys.path.insert dans
        # ui/tab_image.py → invisibles à l'analyse statique de PyInstaller.
        # On les déclare explicitement (résolus via pathex="studio_images").
        # NB : config.json / refs / prompts.json NE sont PAS embarqués — ils
        # contiennent des clés API et des données de dev ; le code est
        # frozen-aware et les recrée dans %LOCALAPPDATA%\PANDORA\studio_images\.
        "window", "styles", "config", "engines", "imagegen",
        "prompts", "projects", "chat", "style_refs",
        # ── Dictée vocale d'ORAKLE (27/10/2026) : installée par main.py dans un
        # try, moteur importé au premier clic → invisibles à l'analyse statique.
        "ui.dictation", "ui.dictation_panel", "core.dictation",
        # FilmCraft (27/10/2026) : importés dans des corps de fonction.
        "core.filmcraft", "ui.filmcraft_ui", "ui.language_row", "ui.paste_clean", "ui.dialog_center",
        # Onglet « 3D » (29/10/2026) : page construite à la demande (ui/lazy_pages),
        # QtWebEngine importé seulement au premier affichage de la vue.
        "ui.page_3d", "ui.scene3d_web", "core.scene3d", "core.scene3d_prompt",
        # frise, prévisualisation et Claude chorégraphe (29-30/10/2026)
        "ui.timeline_bar", "ui.previs_render", "ui.choreo_dialog", "api.choreo_worker", "core.choreo",
        "PyQt6.QtWebEngineCore", "PyQt6.QtWebEngineWidgets", "PyQt6.QtWebChannel", "PyQt6.QtQuickWidgets", "PyQt6.QtSvg",
        "orakle_engine", "orakle_engine.recorder", "orakle_engine.transcriber",
        "sounddevice", "_cffi_backend", "faster_whisper", "ctranslate2",
    ] + _DICTATION_HIDDEN,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "tkinter",
        "matplotlib",
        # numpy / scipy NE SONT PLUS exclus : requis par librosa pour l'analyse
        # musicale du Scénario (« Musiques du set »), feature partagée avec le Live.
        "pandas",
        "IPython",
        "jupyter",
        "pytest",
        "setuptools",
        # ── PANDORA | Live : INCLUS depuis la v1.3.0 (décision Matthieu
        #    2026-07-02 — « on enlève la séparation, le Live est prêt »).
        #    main.py détecte la présence de live_window (core.edition) et
        #    affiche le sélecteur Cinéma | Live au démarrage. Les modules Live
        #    sont atteints par imports littéraux depuis main.py → analyse
        #    statique PyInstaller suffisante, pas de hiddenimports requis. ──
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PANDORA",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=(_ICNS if (_IS_MAC and os.path.isfile(_ICNS))
          else (_ICO if os.path.isfile(_ICO) else None)),
    version_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    # Les DLL de Whisper (CTranslate2, onnxruntime, PyAV) ne supportent pas UPX.
    upx_exclude=["vcruntime*.dll", "api-ms-*.dll", "ctranslate2*", "onnxruntime*",
                 "libiomp5md.dll", "av*.dll", "libportaudio*"],
    name="PANDORA",
)

# macOS : paquet applicatif .app (le workflow GitHub Actions le met en DMG).
if _IS_MAC:
    app = BUNDLE(
        coll,
        name="PANDORA.app",
        icon=_ICNS if os.path.isfile(_ICNS) else None,
        bundle_identifier="com.arkane22eme.pandora",
        info_plist={
            "CFBundleShortVersionString": _VERSION,
            "CFBundleVersion": _VERSION,
            "NSHighResolutionCapable": True,
            # Dictée vocale d'ORAKLE : sans cette phrase, macOS refuse le micro.
            "NSMicrophoneUsageDescription":
                "PANDORA utilise le micro pour la dictée vocale (ORAKLE), "
                "transcrite sur cet ordinateur.",
            "LSMinimumSystemVersion": "12.0",
        },
    )
