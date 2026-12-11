"""Internationalisation — traductions de l'interface utilisateur de PANDORA."""
import json
import os

from core.paths import APP_ROOT as _ROOT
_CFG  = os.path.join(_ROOT, "data", "config.json")

_LANG: str = "fr"

LANGUAGES: dict[str, str] = {
    "fr": "🇫🇷  FR — Français",
    "en": "🇬🇧  EN — English",
}

# ── Table de traduction (clés nommées) ────────────────────────────────────────

_T: dict[str, dict[str, str]] = {
    # ── Navigation latérale
    "nav.projects":    {"fr": "Projets",         "en": "Projects"},
    "nav.scenario":    {"fr": "Scénario",         "en": "Screenplay"},
    "nav.storyboard":  {"fr": "Storyboard",       "en": "Storyboard"},
    "nav.mise_en_scene": {"fr": "Mise en scène",  "en": "Staging"},
    "nav.castings":    {"fr": "Castings",          "en": "Cast"},
    "nav.decors":      {"fr": "Décors",            "en": "Locations"},
    "nav.accessories": {"fr": "Accessoires",       "en": "Props"},
    "nav.hmc":         {"fr": "HMC",               "en": "HMC"},
    "nav.vehicles":    {"fr": "Véhicules",         "en": "Vehicles"},
    "nav.camera":      {"fr": "Image & Son",       "en": "Camera & Sound"},
    # La page est en 3D depuis le 29/10/2026 ; brièvement nommée « 3D », elle reprend
    # « Plan de feu » le soir même (Matthieu : « pour le moment ça ne sert qu'à ça »).
    "nav.plan_de_feu": {"fr": "3D",                "en": "3D"},
    "nav.doublage":    {"fr": "Doublage",          "en": "Dubbing"},
    "nav.image_ia":    {"fr": "Image IA",           "en": "AI Image"},
    # Renommages 2026-07-22 : le groupe devient « Génération IA » et la
    # destination vidéo reprend le nom « Studio IA ».
    "nav.video_ia":    {"fr": "Studio IA",          "en": "AI Studio"},
    "nav.group_studio_ia": {"fr": "GÉNÉRATION IA",    "en": "AI GENERATION"},
    # Alias historique conservé pour les anciens appels internes.
    "nav.seedance":    {"fr": "Studio IA",          "en": "AI Studio"},
    "nav.cost":        {"fr": "Coût du projet",    "en": "Project cost"},
    "nav.settings":    {"fr": "Paramètres",        "en": "Settings"},

    # ── Topbar globale
    "btn.save":        {"fr": "Sauvegarder",       "en": "Save"},
    "btn.saved":       {"fr": "✓ Sauvegardé",      "en": "✓ Saved"},
    "btn.manual":      {"fr": "Manuel",             "en": "Manual"},
    "btn.contact":     {"fr": "Nous contacter",    "en": "Contact us"},
    "btn.support":     {"fr": "✦  Soutenir",       "en": "✦  Support"},

    # ── Dialogue de fermeture
    "quit.title":      {"fr": "Quitter PANDORA",   "en": "Quit PANDORA"},
    "quit.question":   {"fr": "Voulez-vous vraiment quitter le programme ?",
                        "en": "Are you sure you want to quit?"},
    "quit.sub":        {"fr": "Les données du storyboard et des fiches sont sauvegardées automatiquement.",
                        "en": "Storyboard and card data are saved automatically."},
    "quit.cancel":     {"fr": "Annuler",            "en": "Cancel"},
    "quit.nosave":     {"fr": "Quitter sans sauvegarder", "en": "Quit without saving"},
    "quit.savequit":   {"fr": "Sauvegarder et quitter",  "en": "Save and quit"},

    # ── Changement de langue
    "lang.title":      {"fr": "Langue changée",    "en": "Language changed"},
    "lang.restart":    {"fr": "Redémarrez PANDORA pour appliquer la nouvelle langue.",
                        "en": "Restart PANDORA to apply the new language."},
}


# ── Table de traduction directe FR → EN ───────────────────────────────────────
# Utilisée par retranslate_widget() pour tradure les strings hardcodées.

_FR_TO_EN: dict[str, str] = {

    # ── Interface V2 — navigation et Plan de feu ────────────────────────────
    "ÉCRITURE":                              "WRITING",
    "PRÉPARATION VISUELLE":                  "VISUAL PREPARATION",
    "TECHNIQUE":                             "TECHNICAL",
    "IA":                                    "AI",
    "PLANS DU STORYBOARD":                   "STORYBOARD SHOTS",
    "Toutes les séquences":                  "All sequences",
    "Sans séquence":                         "No sequence",
    "Rechercher un plan…":                   "Search for a shot…",
    "Plan du storyboard":                    "Storyboard shot",
    "Plan du décor":                         "Set floor plan",
    "plan(s)":                               "shot(s)",
    "RÉGLAGES DES PROJECTEURS":              "LIGHT SETTINGS",
    "Aucun projecteur sur ce plan.\nUtilisez ＋ dans la barre d'outils pour en ajouter un.":
        "No light on this shot.\nUse + in the toolbar to add one.",
    "Les modifications sont enregistrées et synchronisées automatiquement.":
        "Changes are saved and synchronized automatically.",
    "Ouvrir ou fermer les réglages":          "Open or close settings",
    "Retour à l'accueil":                     "Back to home",
    "Sélectionner et déplacer":               "Select and move",
    "Déplacer le plan":                       "Pan floor plan",
    "Orienter un projecteur":                 "Aim a light",
    "Ajouter un projecteur":                  "Add a light",
    "Afficher ou masquer la grille":          "Show or hide grid",
    "Adapter le plan à la fenêtre":           "Fit floor plan to window",
    "Zoom avant":                             "Zoom in",
    "Zoom arrière":                           "Zoom out",
    "Allumer ou éteindre le projecteur":      "Turn light on or off",
    "Angle de faisceau":                      "Beam angle",
    "Louver / nid d'abeille":                 "Louver / honeycomb grid",
    "Notes d'éclairage…":                     "Lighting notes…",
    "Réglages avancés":                       "Advanced settings",
    "Scénario modifié selon les suggestions ✓":
        "Screenplay updated according to the suggestions ✓",
    "Scénario modifié et intentions ajoutées à la note ✓":
        "Screenplay updated and directing intentions added to the note ✓",
    "Scénario réécrit et appliqué ✓":
        "Rewritten screenplay applied ✓",
    "Scénario appliqué et intentions ajoutées à la note ✓":
        "Screenplay applied and directing intentions added to the note ✓",
    "Analyse terminée":                      "Analysis complete",
    "Analyse terminée ✓":                    "Analysis complete ✓",
    "Durée estimée":                         "Estimated duration",
    " · intentions ajoutées à la note":      " · intentions added to the note",
    "Analyse terminée et intentions ajoutées à la note ✓":
        "Analysis complete and directing intentions added to the note ✓",

    # ── Analyse des références visuelles — « Nouvelle analyse » ────────────────
    "✚  Nouvelle analyse":                    "✚  New analysis",
    "Nouvelle analyse":                       "New analysis",
    "Vide les images ET l'analyse pour repartir de zéro.":
        "Clears the images AND the analysis to start fresh.",
    "Vider les images et l'analyse pour repartir de zéro ?":
        "Clear the images and the analysis to start fresh?",

    # ── Colonne « Référence » (images d'inspiration par plan) ──────────────────
    "Référence":                              "Reference",
    "Images de référence (inspiration)":      "Reference images (inspiration)",
    "Image de référence (inspiration)":       "Reference image (inspiration)",
    "Ajouter des images de référence (inspiration)": "Add reference images (inspiration)",
    "Images de référence — inspiration du plan": "Reference images — shot inspiration",
    "Jusqu'à 3 images. Seedance s'en INSPIRE (ambiance, composition) pour ce plan — ce n'est PAS un rendu à l'identique. Ex. : une photo d'escalier infini pour guider l'esprit du plan.":
        "Up to 3 images. Seedance draws INSPIRATION from them (atmosphere, composition) for this shot — it is NOT a like-for-like render. E.g. a photo of an infinite staircase to guide the shot's spirit.",
    "Aucune image de référence.":             "No reference image.",
    "Choisir des images de référence":        "Choose reference images",
    "＋ Fichier…":                            "＋ File…",
    "＋ Bibliothèque":                        "＋ Library",
    "＋ Réf":                                 "＋ Ref",
    "✕ Retirer":                              "✕ Remove",

    # ── Historique / Vidéothèque → « Reprendre » (même prompt, même seed) ────
    # (05/10/2026 : c'était « ↑ HD », qui ne reprenait que le prompt de travail)
    "↻ Reprendre": "↻ Reuse",
    "Reprendre ce plan : même prompt, mêmes réglages, même seed ({seed}). Le rendu sera proche, pas identique — ByteDance ne garantit pas la reproduction, et retoucher le prompt change le résultat.":
        "Reuse this shot: same prompt, same settings, same seed ({seed}). The result will be close, not identical — ByteDance does not guarantee reproduction, and editing the prompt changes the result.",
    "Plan repris — prompt d'origine exact (envoyé tel quel), seed {seed} et réglages remis. Rendu proche, pas identique : ByteDance ne garantit pas la reproduction, même à seed égale.":
        "Shot reloaded — exact original prompt (sent as is), seed {seed} and settings restored. Close result, not identical: ByteDance does not guarantee reproduction, even with the same seed.",
    "Plan repris, prompt retouché : il part tel qu'il est écrit, avec la seed {seed}. Le rendu s'éloignera de l'original.":
        "Shot reloaded, prompt edited: it is sent as written, with seed {seed}. The result will drift from the original.",
    "Plan repris, prompt retouché : il sera retraduit et complété à l'envoi, avec la seed {seed}. Le rendu s'éloignera de l'original.":
        "Shot reloaded, prompt edited: it will be translated again and completed when sent, with seed {seed}. The result will drift from the original.",
    "Plan repris — seed {seed} verrouillée. Le prompt exactement envoyé n'était pas encore enregistré pour ce plan (avant le 05/10/2026) : il sera retraduit, le rendu peut s'éloigner.":
        "Shot reloaded — seed {seed} locked. The exact prompt sent was not yet recorded for this shot (before 2026-10-05): it will be translated again, the result may drift.",
    "🔒 Seed {seed} transmise par {who}.": "🔒 Seed {seed} passed on by {who}.",
    "⚠ Seed {seed} non transmise par {who} pour ce moteur dans ce mode : le rendu sera différent. En Seedance 2.5, BytePlus la transmet ; fal seulement en mode référence.":
        "⚠ Seed {seed} not passed on by {who} for this engine in this mode: the result will differ. For Seedance 2.5, BytePlus passes it on; fal only in reference mode.",

    # ── PANDORA | Live ───────────────────────────────────────────────────────
    # Sélecteur de module (chooser)
    "Choisissez votre espace de travail":  "Choose your workspace",
    "Cinéma":                              "Cinema",
    "Live":                                "Live",
    "Prochainement":                       "Coming soon",
    # ── Accessoires : import de photo + détourage (2026-07-16) ────────────────
    "📁  Importer une photo":                    "📁  Import a photo",
    "Importer une photo d'accessoire":           "Import an accessory photo",
    "Utiliser une photo existante de l'accessoire plutôt que de le générer":
        "Use an existing photo of the prop instead of generating it",
    "Supprimer le fond ?":                       "Remove the background?",
    "Supprimer le fond de la photo importée ?\n\nRecommandé : l'élément détouré s'intègre mieux aux références envoyées à Seedance.\n(BiRefNet via fal.ai — quelques secondes ; sans clé fal.ai : simulation.)":
        "Remove the background of the imported photo?\n\nRecommended: a cut-out element blends better into the references sent to Seedance.\n(BiRefNet via fal.ai — a few seconds; without a fal.ai key: simulation.)",
    "Photo importée ✓":                          "Photo imported ✓",
    "Erreur BiRefNet":                           "BiRefNet error",
    "Importer une photo de décor":               "Import a set photo",
    "Importer une photo HMC":                    "Import a costume/make-up photo",
    "Importer une photo de véhicule":            "Import a vehicle photo",
    "Utiliser une photo existante du décor plutôt que de le générer":
        "Use an existing photo of the set instead of generating it",
    "Utiliser une photo existante (costume, maquillage, coiffure) plutôt que de générer":
        "Use an existing photo (costume, make-up, hair) instead of generating",
    "Utiliser une photo existante du véhicule plutôt que de le générer":
        "Use an existing photo of the vehicle instead of generating it",

    # ── Distribution des générations (distributeurs alternatifs, 2026-07-16) ──
    "Distribution des générations vidéo":        "Video generation distribution",
    "Mode de distribution":                      "Distribution mode",
    "Multi-distributeurs (recommandé)":          "Multi-distributor (recommended)",
    "Mono-distributeur (uniquement celui choisi)":
        "Mono-distributor (only the chosen one)",
    "Mono-distributeur : les services que le distributeur choisi ne couvre pas (Sound Design, Musique IA, Image IA, Upscaling…) sont grisés dans le Studio au lieu de repasser par fal.ai.":
        "Mono-distributor: services the chosen distributor does not cover (Sound Design, AI Music, AI Image, Upscaling…) are greyed out in the Studio instead of falling back to fal.ai.",
    "Distributeur vidéo":                        "Video distributor",
    "fal.ai (par défaut)":                       "fal.ai (default)",
    "Clé PiAPI — Seedance 2.0 low cost":         "PiAPI key — Seedance 2.0 low cost",
    "✓  Tester API PiAPI":                       "✓  Test PiAPI API",
    "⇗  Obtenir une clé PiAPI":                  "⇗  Get a PiAPI key",
    "Clé PiAPI (X-API-Key)":                     "PiAPI key (X-API-Key)",
    "Erreur PiAPI":                              "PiAPI error",
    "Entre ta clé PiAPI d'abord !":              "Enter your PiAPI key first!",
    "Connexion PiAPI OK — clé acceptée.":        "PiAPI connection OK — key accepted.",
    "Clé PiAPI refusée (401/403) — vérifie la clé.":
        "PiAPI key rejected (401/403) — check the key.",
    "fal.ai reste le distributeur par défaut et le repli automatique. Un distributeur low cost peut servir les mêmes générations Seedance 2.0 moins cher — les prix affichés dans le Studio s'adaptent. ⚠ Les images de référence transitent toujours par fal.ai (clé fal requise dès qu'un plan envoie des images).":
        "fal.ai remains the default distributor and the automatic fallback. A low-cost distributor can serve the same Seedance 2.0 generations for less — prices shown in the Studio adapt. ⚠ Reference images still transit through fal.ai (fal key required whenever a shot sends images).",

    "Créez un film ou une vidéo\ngénérés par IA":
        "Create an AI-generated\nfilm or video",
    "Créez un live vidéo ou\nun mapping générés par IA":
        "Create an AI-generated\nlive show or video mapping",
    # Splash (mode Live)
    "‹  Retour":                           "‹  Back",
    "Performance live · Mapping · VJ":     "Live performance · Mapping · VJ",
    "PROJETS RÉCENTS — LIVE":              "RECENT PROJECTS — LIVE",
    "PROJETS RÉCENTS — CINÉMA":            "RECENT PROJECTS — CINEMA",
    # Sidebar Live
    "Styles VJ":                           "VJ Styles",
    "Mapping":                             "Mapping",
    "Resolume":                            "Resolume",
    # Page Bibliothèque de styles VJ
    "Bibliothèque de styles VJ":           "VJ Style Library",
    "Presets visuels prêts à générer pour vos performances live.":
        "Visual presets ready to generate for your live performances.",
    "styles":                              "styles",
    "Sélectionnez un style et cliquez Générer.":
        "Select a style and click Generate.",
    "Boucle":                              "Loop",
    "Génération (démo) :":                 "Generation (demo):",
    "câblage des moteurs vidéo à venir.":  "video engine wiring coming soon.",
    # Page Mapping (placeholder)
    "Mapping vidéo":                       "Video Mapping",
    "Bientôt disponible":                  "Coming soon",
    "Le mapping assistera la préparation de vos projections : import d'une "
    "photo du lieu, détection automatique des zones, puis export vers votre "
    "logiciel de mapping. Cette partie sera développée prochainement.":
        "Mapping will assist the preparation of your projections: import a photo "
        "of the venue, automatically detect zones, then export to your mapping "
        "software. This part will be developed soon.",
    # Assistant — corpus Live
    "Styles VJ — Bibliothèque":            "VJ Styles — Library",
    "Galerie de presets visuels pour le live et le VJing.":
        "Gallery of visual presets for live and VJing.",
    "Chaque carte est un style prêt à générer.":
        "Each card is a style ready to generate.",
    "La génération réutilisera les moteurs vidéo de PANDORA (Seedance, Kling…).":
        "Generation will reuse PANDORA's video engines (Seedance, Kling…).",
    "Les styles en boucle sont pensés pour tourner en continu.":
        "Looping styles are designed to run continuously.",
    "Mapping vidéo (à venir).":            "Video mapping (coming soon).",
    "Préparation assistée du mapping de projection.":
        "Assisted preparation of projection mapping.",
    "Contrôle de composition Resolume — expérimental.":
        "Resolume composition control — experimental.",
    # Vidéothèque Live
    "Vidéothèque":                         "Video library",
    "Historique":                          "History",
    "Lire":                                "Play",
    "Vidéothèque Live — loops & vidéos générés":
        "Live Library — generated loops & videos",
    "▸ Retrouvez ici tous les loops et vidéos générés pour ce live.":
        "▸ Find here all the loops and videos generated for this live set.",
    "▸ ▶ Lire ouvre la vidéo dans votre lecteur par défaut.":
        "▸ ▶ Play opens the video in your default player.",
    "▸ ⤷ Modifier envoie le clip vers l'onglet « Modifier ».":
        "▸ ⤷ Edit sends the clip to the “Edit” tab.",
    "▸ → Resolume bascule vers l'onglet Resolume pour le charger dans un slot.":
        "▸ → Resolume switches to the Resolume tab to load it into a slot.",
    "Envoyer vers l'onglet Modifier (Live)":  "Send to the Edit tab (Live)",
    "Charger ce clip dans Resolume":          "Load this clip into Resolume",
    "Tri :":                               "Sort:",
    "vidéo(s)":                            "video(s)",
    "Aucune vidéo générée pour ce live.\nLancez une génération depuis « Génération directe ».":
        "No video generated for this live set.\nStart a generation from “Direct generation”.",
    # Onglet Modifier (Live)
    "Modifier un clip (Live)":             "Edit a clip (Live)",
    "▸ Envoyez un clip depuis la Vidéothèque (⤷ Modifier).":
        "▸ Send a clip from the Library (⤷ Edit).",
    "▸ Choisissez un style, écrivez la modification souhaitée, puis générez.":
        "▸ Pick a style, write the desired change, then generate.",
    "▸ Le clip source est utilisé comme référence — Seedance en produit une nouvelle version.":
        "▸ The source clip is used as reference — Seedance produces a new version.",
    "Clip à modifier":                     "Clip to edit",
    "Aucun clip — envoyez-en un depuis la Vidéothèque.":
        "No clip — send one from the Library.",
    "Prompt de modification":              "Edit prompt",
    "Décrivez la modification… (FR accepté, traduit automatiquement)":
        "Describe the change… (FR accepted, auto-translated)",
    "Moteur de génération":                "Generation engine",
    "Durée : 5 s":                         "Duration: 5 s",
    "Durée :":                             "Duration:",
    "Générer la modification":             "Generate the edit",
    "Génération en cours…":                "Generating…",
    "Aucun clip":                          "No clip",
    "Envoyez d'abord un clip depuis la Vidéothèque.":
        "First send a clip from the Library.",
    "Terminé (mode démo — aucune clé fal.ai)":
        "Done (demo mode — no fal.ai key)",
    "✓  Terminé (mode démo — aucune clé fal.ai)":
        "✓  Done (demo mode — no fal.ai key)",
    "Téléchargement échoué :":             "Download failed:",
    "Ouvrir le dossier":                   "Open folder",
    "Actualiser":                          "Refresh",
    "Onglet conservé pour évaluation — non prioritaire.":
        "Tab kept for evaluation — not a priority.",
    "Paramètres du module Live.":          "Live module settings.",
    # Studio IA / Séquences Live
    "Template de style":                   "Style template",
    "Aucun style":                         "No style",
    "Images de référence":                 "Reference images",
    "Ajouter une image de référence":      "Add a reference image",
    "Mapping source":                      "Mapping source",
    "Ajouter l'image à mapper":            "Add the image to map",
    "Contexte injecté":                    "Injected context",
    "prompt vide":                         "empty prompt",
    "image(s) jointe(s) en référence":     "reference image(s) attached",
    "dont mapping verrouillé":             "incl. locked mapping",
    "traduction automatique en anglais avant envoi":
        "automatic translation to English before sending",
    "Image du lieu/objet à mapper — gardée identique (caméra fixe). "
    "Seuls lumière, ambiance et fond peuvent changer via le prompt.":
        "Image of the place/object to map — kept identical (locked camera). "
        "Only lighting, atmosphere and background may change via the prompt.",
    "Générer depuis Séquences":            "Generate from Sequences",
    # Nav Live (nouvelles sections)
    "Conducteur":                          "Rundown",
    "Séquences Live":                      "Live Sequences",
    "Séquences Mapping":                   "Mapping Sequences",
    "Outils de mapping":                   "Mapping tools",
    "Contrôleur Resolume":                 "Resolume controller",
    # Pages Casting / Accessoires / Véhicules Live
    "Ajouter un personnage":               "Add a character",
    "Ajouter un accessoire":               "Add a prop",
    "Ajouter un véhicule":                 "Add a vehicle",
    "Nom du personnage":                   "Character name",
    "Nom de l'accessoire":                 "Prop name",
    "Nom du véhicule":                     "Vehicle name",
    "Rôle / type":                         "Role / type",
    "Catégorie":                           "Category",
    "Apparence, costume, style visuel…":   "Appearance, costume, visual style…",
    "Matière, couleur, état…":             "Material, color, condition…",
    "Marque, modèle, couleur, état…":      "Make, model, color, condition…",
    "Aucun élément. Cliquez « + » pour en créer un.":
        "No item yet. Click “+” to create one.",
    "Nouvel élément":                      "New item",
    "Nom":                                 "Name",
    "Générer une image":                   "Generate an image",
    "Ajouter une image":                   "Add an image",
    "Nom requis":                          "Name required",
    "Donnez un nom à l'élément.":          "Give the item a name.",
    "Donnez un nom avant d'ajouter des images.":
        "Give a name before adding images.",
    "Choisir une ou plusieurs images":     "Choose one or more images",
    "Description requise":                 "Description required",
    "Décrivez l'élément pour générer une image.":
        "Describe the item to generate an image.",
    # Conducteur
    "Mode :":                              "Mode:",
    "Conducteur enregistré.":              "Rundown saved.",
    "Générer le découpage avec Claude":    "Generate the breakdown with Claude",
    "Trame vide":                          "Empty outline",
    "Écrivez la trame de votre performance d'abord.":
        "Write the outline of your performance first.",
    "Génération du découpage avec Claude…": "Generating the breakdown with Claude…",
    "Génération du découpage via Claude…":  "Generating the breakdown via Claude…",
    # Fenêtre « Générer les Moods » : choix du moteur Flux / Nano Banana 2 (mêmes consignes)
    "Moteur : Flux et Nano Banana 2 reçoivent les MÊMES consignes (façade = canvas "
    "prioritaire). Teste les deux pour comparer le rendu.":
        "Engine: Flux and Nano Banana 2 receive the SAME instructions (facade = priority "
        "canvas). Try both to compare the result.",
    "✦  Flux":                              "✦  Flux",
    "◇  Nano Banana 2":                     "◇  Nano Banana 2",
    "Moteur du Mood":                       "Mood engine",
    "Avec quel moteur générer ce Mood ?":   "Which engine to generate this Mood with?",
    # Sélecteur de moteur DANS la fenêtre Mood + libellés de grammaire (2026-07-25).
    "Le prompt ci-dessous est réécrit dans la grammaire de ce moteur.\n"
    "Changer de moteur met le prompt à jour.":
        "The prompt below is rewritten in this engine's grammar.\n"
        "Switching engine updates the prompt.",
    "brief à champs nommés":                "named-field brief",
    "prose descriptive, sans interdit":     "descriptive prose, no negatives",
    "objet JSON":                           "JSON object",
    "prose descriptive":                    "descriptive prose",
    "Flux et Nano Banana 2 reçoivent les MÊMES consignes (façade = canvas prioritaire "
    "en mapping). Teste les deux pour comparer le rendu.":
        "Flux and Nano Banana 2 receive the SAME instructions (facade = priority canvas "
        "in mapping). Try both to compare the result.",
    "Tous les moteurs image de PANDORA sont disponibles — teste-les pour comparer le rendu.":
        "Every PANDORA image engine is available — try them to compare the result.",
    "Mapping façade : seuls les moteurs qui éditent une image de référence "
    "(géométrie du bâtiment préservée) sont proposés.":
        "Facade mapping: only engines that edit a reference image "
        "(building geometry preserved) are offered.",
    # Chat DA des dialogs d'éléments (ui/element_chat_panel.py)
    "☁  Améliorer avec l'IA":                "☁  Improve with AI",
    "Améliorer avec l'IA — chat de direction artistique":
        "Improve with AI — art-direction chat",
    "Replier":                               "Collapse",
    "Décris ton idée, pose une question…":   "Describe your idea, ask a question…",
    "📎  Joindre une image":                 "📎  Attach an image",
    "☁  Envoyer":                            "☁  Send",
    "✍️  Mettre à jour le prompt":           "✍️  Update the prompt",
    "Synthétise la discussion en un prompt et le place dans le champ « Prompt ».":
        "Synthesizes the discussion into a prompt and places it in the « Prompt » field.",
    "Décris l'élément que tu veux créer — ou joins une image de référence. "
    "Je t'aide à préciser l'idée, puis « Mettre à jour le prompt » l'écrit "
    "dans le champ Prompt.":
        "Describe the element you want to create — or attach a reference image. "
        "I help you refine the idea, then « Update the prompt » writes it into the "
        "Prompt field.",
    "Discute d'abord un peu de ce que tu veux, puis je pourrai rédiger le prompt.":
        "Chat a bit about what you want first, then I can write the prompt.",
    "✓ Prompt mis à jour dans le champ « Prompt ».":
        "✓ Prompt updated in the « Prompt » field.",
    "Claude réfléchit…":                     "Claude is thinking…",
    "Rédaction du prompt…":                  "Writing the prompt…",
    "{n} plan(s) sélectionné(s)":           "{n} shot(s) selected",
    # Gabarits dynamiques : {ai} = nom du moteur choisi pour la tâche storyboard_gen
    "Génération du découpage via {ai}…":   "Generating the breakdown via {ai}…",
    "Analyse du scénario via {ai}":        "Analyzing the screenplay via {ai}",
    "Analyse du scénario via {ai}…":       "Analyzing the screenplay via {ai}…",
    "Import déterministe du Découpage — sans IA…":
        "Deterministic import of the breakdown — no AI…",
    "import déterministe, sans IA":        "deterministic import, no AI",
    "✓  Découpage structuré : relecture IA fiche par fiche "
    "(1 fiche = 1 plan, fusions signalées) — en cas d'échec "
    "IA, conversion déterministe sans perte.":
        "✓  Structured breakdown: AI re-reads it card by card "
        "(1 card = 1 shot, merges flagged) — on AI failure, "
        "lossless deterministic conversion.",
    "✓  Import déterministe : un plan du Découpage devient "
    "un plan du Storyboard, sans réécriture IA.":
        "✓  Deterministic import: one breakdown card becomes "
        "one Storyboard shot, no AI rewriting.",
    # Décor 7 vues — avertissement faces manquantes
    "Vues manquantes":                     "Missing views",
    "Certaines faces de décor n'ont pas pu être générées par l'API :":
        "Some set faces could not be generated by the API:",
    "Relancez la génération du décor — c'est souvent une limite de débit temporaire de l'API d'images.":
        "Re-run the set generation — this is often a temporary rate limit of the image API.",
    "segments générés →":                  "segments generated →",
    "Mise en page du conducteur via Claude…": "Formatting the rundown via Claude…",
    "Mise en page du conducteur via {ai}…":  "Formatting the rundown via {ai}…",
    # Validation du découpage Live (2026-07-26)
    "Découpage incomplet":                  "Incomplete breakdown",
    "Ce découpage ne respecte pas complètement le format attendu.":
        "This breakdown does not fully follow the expected format.",
    "Les plans concernés risquent de mal partir en génération. Vous pouvez l'appliquer quand même et corriger ensuite.":
        "The affected shots may generate poorly. You can apply it anyway and fix them afterwards.",
    "Appliquer quand même":                 "Apply anyway",
    "Corriger":                             "Fix it",
    "Format incomplet — nouvelle tentative…": "Incomplete format — retrying…",
    # ── Rognage d'un mood à la façade (Mapping, 2026-07-26) ──────────────────
    "▦  Rogner à la façade":                "▦  Crop to the facade",
    "Superpose ce mood à la façade de référence : recale un éventuel\ndécalage, puis rend NOIR tout ce qui dépasse la silhouette.\nSi la géométrie a dérivé, PANDORA le dit — mieux vaut regénérer.":
        "Overlays this mood on the reference facade: corrects any offset, then\nrenders BLACK everything beyond the silhouette.\nIf the geometry has drifted, PANDORA says so — better regenerate.",
    "Façade absente":                       "No facade",
    "Ajoute d'abord la façade du bâtiment dans le Conducteur (« Ajouter des références » → Référence bâtiment).":
        "Add the building facade in the Rundown first (« Add references » → Building reference).",
    "Façade non isolée":                    "Facade not isolated",
    "La façade de référence n'est pas détourée sur fond noir : impossible d'en tirer un masque fiable.\n\nDétoure-la d'abord (le fond doit être noir pur autour du bâtiment).":
        "The reference facade is not cut out on a black background: no reliable mask can be derived.\n\nCut it out first (the background must be pure black around the building).",
    "Mesure impossible":                    "Measurement failed",
    "Impossible de comparer ce mood à la façade (image illisible ou vide).":
        "Cannot compare this mood to the facade (unreadable or empty image).",
    "Géométrie déformée":                   "Distorted geometry",
    "Ce mood ne se superpose pas à la façade : la géométrie du bâtiment a dérivé pendant la génération (recouvrement {iou} %, {missing} % de la façade non couverte).\n\nUn recalage ne ferait que déplacer l'erreur. Mieux vaut REGÉNÉRER ce mood.":
        "This mood does not overlay the facade: the building geometry drifted during generation (overlap {iou}%, {missing}% of the facade uncovered).\n\nRealigning would only move the error. Better REGENERATE this mood.",
    "Rognage impossible":                   "Crop failed",
    "Mood aligné sur la façade":            "Mood aligned to the facade",
    "recalé de {dy}/{dx} px puis rogné":    "offset by {dy}/{dx} px then cropped",
    "rogné à la silhouette":                "cropped to the silhouette",
    "({pc} % de lumière hors façade supprimée)":
        "({pc}% of light outside the facade removed)",
    "Mood {quoi}.{extra}\n\nL'original reste dans la galerie.":
        "Mood {quoi}.{extra}\n\nThe original stays in the gallery.",
    # Fenêtre des Séquences Live — titre distinct de celle du Découpage (2026-07-26)
    "Génération des séquences…":            "Generating the sequences…",
    "Séquences générées":                   "Sequences generated",
    "Mise en page PANDORA":                "PANDORA layout",
    "Mise en page PANDORA générée ✓":      "PANDORA layout generated ✓",
    "Clique « Mise en page PANDORA » (panneau de droite) pour générer ici la "
    "version optimisée pour les moteurs : plans découpés + prompts prêts pour Seedance. "
    "Ton conducteur, lui, reste intact dans l'onglet Conducteur.":
        "Click “PANDORA layout” (right panel) to generate here the engine-optimized "
        "version: broken-down shots + Seedance-ready prompts. Your rundown stays intact "
        "in the Rundown tab.",
    "Arrangement du conducteur via Claude…":  "Arranging the rundown via Claude…",
    "Conducteur mis à jour par Claude ✓":  "Rundown updated by Claude ✓",
    "♫  Musiques du set":                  "♫  Set music",
    # ── Cinéma : musique du film (renommage + choix film/clip) ─────────────────
    "♫  Musique du film":                  "♫  Film music",
    "Analyser la musique (BPM + drops)":   "Analyze music (BPM + drops)",
    "Ajoute d'abord des morceaux dans « Musique du film ».":
        "First add tracks in “Film music”.",
    "Analyse musicale du film":            "Film music analysis",
    "Type de musique":                     "Music type",
    "Comment intégrer cette musique ?":    "How should this music be used?",
    "Musique de film":                     "Film music",
    "Intégrée à des MOMENTS CLÉS du film (climax, transitions) — pas en continu.":
        "Placed at KEY MOMENTS of the film (climax, transitions) — not continuous.",
    "Musique de clip":                     "Clip music",
    "Couvre le scénario du DÉBUT À LA FIN — le découpage suit la musique.":
        "Covers the script from START TO END — the breakdown follows the music.",
    "Analyser le set (BPM + drops)":       "Analyze set (BPM + drops)",
    "Cale le découpage sur la musique (tempo + temps forts)":
        "Sync the breakdown to the music (tempo + peaks)",
    "Ajouter des morceaux (mp3/wav…)\nClaude calera le découpage sur leur BPM et leurs drops.":
        "Add tracks (mp3/wav…)\nClaude will sync the breakdown to their BPM and drops.",
    "non analysé":                         "not analyzed",
    "Ajouter des morceaux":                "Add tracks",
    "Morceau(x) ajouté(s) — clique « Analyser le set » pour détecter BPM et drops.":
        "Track(s) added — click “Analyze set” to detect BPM and drops.",
    "Ajoute d'abord des morceaux dans « Musiques du set ».":
        "First add tracks in “Set music”.",
    "Analyse audio en cours (BPM + drops)…":  "Analyzing audio (BPM + drops)…",
    "Analyse":                             "Analyzing",
    "morceau(x) analysé(s) — timeline musicale prête ✓":
        "track(s) analyzed — music timeline ready ✓",
    "Corriger le BPM (tap-tempo, ÷2 / ×2)":  "Fix BPM (tap-tempo, ÷2 / ×2)",
    "Corriger le BPM":                     "Fix BPM",
    "Tape en rythme sur la musique…":      "Tap along with the music…",
    "Continue à taper…":                   "Keep tapping…",
    "⊙  Tap tempo":                        "⊙  Tap tempo",
    "Valider":                             "Apply",
    "Analyse musicale du set":             "Set music analysis",
    "L'analyse apparaît au fil de l'écoute…":  "The analysis appears as it listens…",
    "✓  Appliquer l'analyse":              "✓  Apply analysis",
    "Analyse musicale annulée.":           "Music analysis cancelled.",
    "analyse…":                            "analyzing…",
    "énergie":                             "energy",
    "✓  Appliquer dans l'onglet":          "✓  Apply to the tab",
    "✓  Appliquer le découpage":           "✓  Apply the shot breakdown",
    "Écrit le découpage dans l'onglet « Découpage » et l'ouvre. Le Conducteur reste intact.":
        "Writes the shot breakdown into the « Breakdown » tab and opens it. The Rundown stays intact.",
    "Découpage appliqué à l'onglet Découpage ✓": "Shot breakdown applied to the Breakdown tab ✓",
    "📋 J'ai également votre Note de réalisation : je m'y tiens pour le style, le rythme et la durée des plans.":
        "📋 I also have your Director's note: I'll stick to it for style, pacing and shot duration.",
    "Mode :":                              "Mode:",
    "Acte":                                "Act",
    "Musique":                             "Music",
    "Notes / Repère":                      "Notes / Cue",
    "Transition":                          "Transition",
    "Fondu":                               "Fade",
    "Prompt vidéo / son":                  "Video / sound prompt",
    "Prompt":                              "Prompt",
    "Prompt (vidéo + son)":                "Prompt (video + sound)",
    "Envoyer le son vers Sound Design (Studio IA)":  "Send the sound to Sound Design (AI Studio)",
    "Vidéo":                               "Video",
    "Son":                                 "Sound",
    "Prompt vidéo (Seedance)":             "Video prompt (Seedance)",
    "Prompt sound design":                 "Sound design prompt",
    "Ambiance / SFX du plan (anglais), sans voix — injecté dans Sound Design.":
        "Shot ambience / SFX (English), no voice — fed into Sound Design.",
    "🏢  Référence bâtiment (façade)":      "🏢  Building reference (facade)",
    "Image de la façade projetée. En Séquence Mapping, les moods sont générés "
    "SUR cette façade (sa géométrie est conservée).":
        "Image of the projected facade. In the Mapping sequence, moods are generated "
        "ON this facade (its geometry is preserved).",
    "Choisir la façade":                   "Choose the facade",
    "Choisir la façade du bâtiment":       "Choose the building facade",
    "Façade enregistrée ✓":                "Facade saved ✓",
    "Isoler sur fond noir":                "Isolate on black",
    "Isoler (fond noir)":                  "Isolate (black bg)",
    "Détoure le bâtiment (BiRefNet) et le place sur fond noir pur — "
    "supprime les bâtiments et objets voisins.":
        "Cuts out the building (BiRefNet) onto pure black — removes neighboring "
        "buildings and objects.",
    "Détourage de la façade (BiRefNet)…":  "Cutting out the facade (BiRefNet)…",
    "Détourage indisponible (mode démo — renseigne la clé fal.ai).":
        "Cutout unavailable (demo mode — set your fal.ai key).",
    "Façade isolée sur fond noir ✓":       "Facade isolated on black ✓",
    "Choisis la façade du bâtiment":       "Choose the building facade",
    "Rendu de nuit automatique":           "Automatic night render",
    "Soigne les prompts vidéo et son":     "Refine the video and sound prompts",
    "Soigne le prompt vidéo":              "Refine the video prompt",
    "Pense au prompt sound design":        "Mind the sound design prompt",
    "Dans le Conducteur, renseigne la « Référence bâtiment » et isole-la "
    "sur fond noir. Les Moods sont générés SUR cette façade, dont la "
    "géométrie est conservée.":
        "In the Rundown, set the « Building reference » and isolate it on black. "
        "Moods are generated ON that facade, whose geometry is preserved.",
    "Le mapping se projette de nuit : les Moods sont automatiquement "
    "convertis en nuit (façade éclairée uniquement par la projection, "
    "environnement en fond noir).":
        "Mapping is projected at night: Moods are automatically converted to night "
        "(facade lit only by the projection, surroundings on black).",
    "Décris l'évolution sur la façade (lumière, effets, matières) dans le "
    "« Prompt vidéo ». Ajoute un « Prompt sound design » pour l'ambiance "
    "sonore du plan (injecté dans Sound Design).":
        "Describe the evolution on the facade (light, effects, materials) in the "
        "« Video prompt ». Add a « Sound design prompt » for the shot's ambience "
        "(fed into Sound Design).",
    "Le Mood teste l'ambiance du loop. Plus le « Prompt vidéo » du plan est "
    "détaillé, plus l'image générée reflète le visuel VJ que tu veux obtenir.":
        "The Mood tests the loop's mood. The more detailed the plan's « Video prompt », "
        "the more the generated image reflects the VJ visual you want.",
    "Chaque plan a aussi un « Prompt sound design » (SFX / ambiance, sans "
    "voix) qui sera injecté dans l'onglet Sound Design.":
        "Each shot also has a « Sound design prompt » (SFX / ambience, no voice) "
        "that will be fed into the Sound Design tab.",
    "Une fois les Moods satisfaisants, ils servent de référence visuelle "
    "pour générer les loops (Seedance et autres moteurs). "
    "Ce n'est pas une pré-visualisation fidèle.":
        "Once the Moods are good, they serve as visual reference to generate the "
        "loops (Seedance and other engines). It is not a faithful preview.",
    "Découpage — Aperçu":                  "Breakdown — Preview",
    "Découpage en cours…":                 "Generating breakdown…",
    "Découpage terminé":                   "Breakdown complete",
    "Découpage annulé.":                   "Breakdown cancelled.",
    "Découpage vide.":                     "Empty breakdown.",
    "Les plans découpés apparaissent ici…":  "The breakdown shots appear here…",
    "✓  Appliquer le découpage":           "✓  Apply breakdown",
    "Écrit les plans dans la séquence Live/Mapping.":
        "Writes the shots into the Live/Mapping sequence.",
    "Écrit la mise en page dans l'onglet « Mise en page PANDORA ». "
    "Le Conducteur reste intact.":
        "Writes the layout into the “PANDORA layout” tab. The Rundown stays intact.",
    "Sound Design":                        "Sound Design",
    "Sound Design — Mirelo SFX":           "Sound Design — Mirelo SFX",
    "Sonorise ta performance : un prompt son → SFX, ou un loop vidéo → bande-son "
    "synchronisée. Colle ici les PROMPT SON générés par « Mise en page PANDORA ».":
        "Score your performance: a sound prompt → SFX, or a video loop → synced "
        "soundtrack. Paste here the SOUND PROMPTS generated by “PANDORA layout”.",
    "Prompt → SFX":                        "Prompt → SFX",
    "Loop vidéo → bande-son":              "Video loop → soundtrack",
    "⚡  Générer le son":                   "⚡  Generate sound",
    "Fichiers générés":                    "Generated files",
    "Décris l'ambiance / les effets sonores (en anglais de préférence). "
    "Ex. « deep pulsing bass drone, glitchy risers, crowd energy, no vocals »":
        "Describe the ambience / sound effects (English preferred). "
        "E.g. “deep pulsing bass drone, glitchy risers, crowd energy, no vocals”",
    "📁  Choisir un loop vidéo…":           "📁  Choose a video loop…",
    "Aucun loop sélectionné":              "No loop selected",
    "Prompt son optionnel (anglais) pour orienter la bande-son. "
    "Laisse vide pour une sonorisation automatique du loop.":
        "Optional sound prompt (English) to steer the soundtrack. "
        "Leave empty for automatic scoring of the loop.",
    "Choisir un loop vidéo":               "Choose a video loop",
    "Écris d'abord un prompt son.":        "Write a sound prompt first.",
    "Choisis d'abord un loop vidéo.":      "Choose a video loop first.",
    "Mode mock — renseigne la clé fal.ai dans Paramètres.":
        "Mock mode — set your fal.ai key in Settings.",
    "Généré ✓":                            "Generated ✓",
    "Envoyer vers Sound Design (Studio IA)":  "Send to Sound Design (AI Studio)",
    "Remplacer le découpage ?":            "Replace the breakdown?",
    "Caler sur la musique":                "Sync to music",
    "Quantise les durées en MESURES (BPM du morceau assigné) et attire les cuts "
    "sur les DROPS — calage exact, calculé localement (pas par l'IA).":
        "Quantizes durations to BARS (BPM of the assigned track) and snaps cuts "
        "to DROPS — exact sync, computed locally (not by the AI).",
    "Musique non analysée":                "Music not analyzed",
    "Aucun morceau analysé.\n\nDans le Conducteur, ajoute tes morceaux "
    "dans « Musiques du set » puis clique « Analyser le set » "
    "(BPM + drops) avant de caler le découpage.":
        "No analyzed track.\n\nIn the Rundown, add your tracks in “Set music” then "
        "click “Analyze set” (BPM + drops) before syncing the breakdown.",
    "Déjà calé":                           "Already in sync",
    "Toutes les durées sont déjà calées sur les mesures et les drops ✓":
        "All durations are already snapped to bars and drops ✓",
    "plan(s) ajusté(s) en mesures":        "shot(s) adjusted to bars",
    "cut(s) sur un drop":                  "cut(s) on a drop",
    "Durée totale :":                      "Total duration:",
    "Appliquer ?":                         "Apply?",
    "Sound design auto":                   "Auto sound design",
    "Depuis les Séquences — file d'attente":  "From Sequences — queue",
    "Charger les plans":                   "Load shots",
    "Générer la file":                     "Generate queue",
    "Exporter la bande-son (fondu 1s)":    "Export soundtrack (1s crossfade)",
    "Concatène les SFX générés en UNE bande-son continue avec fondu enchaîné "
    "entre les plans (pas de coupes nettes) — ffmpeg acrossfade.":
        "Concatenates the generated SFX into ONE continuous soundtrack with "
        "crossfades between shots (no hard cuts) — ffmpeg acrossfade.",
    "Aucun plan avec prompt son dans cette séquence — génère le découpage "
    "ou renseigne les champs 🔊 Son.":
        "No shot with a sound prompt in this sequence — generate the breakdown "
        "or fill in the 🔊 Sound fields.",
    "plan(s) chargé(s) — prêt à générer.":  "shot(s) loaded — ready to generate.",
    "ambiance(s) générée(s)":              "ambience(s) generated",
    "Il faut au moins 2 ambiances générées.":  "At least 2 generated ambiences are needed.",
    "Assemblage de la bande-son (durée exacte)…":
        "Assembling the soundtrack (exact duration)…",
    "Bande-son calée exportée ✓ (durée = somme des plans)":
        "Aligned soundtrack exported ✓ (duration = sum of shots)",
    "À la fin de chaque clip, génère aussi l'ambiance SFX du plan (prompt son, "
    "Mirelo ~$0.01/s) — exportée dans data/live_sound_design":
        "At the end of each clip, also generates the shot's SFX ambience (sound "
        "prompt, Mirelo ~$0.01/s) — exported to data/live_sound_design",
    "plan(s) existant(s) seront REMPLACÉS par le nouveau découpage.\n\nContinuer ?":
        "existing shot(s) will be REPLACED by the new breakdown.\n\nContinue?",
    "Upscaling":                           "Upscaling",
    "Upscaling de la séquence (Live)":     "Sequence upscaling (Live)",
    "▸ Ajoutez des clips, ou importez toute la Vidéothèque.":
        "▸ Add clips, or import the whole library.",
    "▸ Choisissez le moteur et le facteur (ex. ×2, ×4).":
        "▸ Pick the engine and factor (e.g. ×2, ×4).",
    "▸ « Upscaler toute la file » ressort tous les plans en haute résolution.":
        "▸ “Upscale entire queue” re-renders all shots in high resolution.",
    "Ajouter des clips":                   "Add clips",
    "Importer la Vidéothèque":             "Import library",
    "Vider":                               "Clear",
    "File d'attente":                      "Queue",
    "File vide — ajoutez des clips ou importez la Vidéothèque.":
        "Empty queue — add clips or import the library.",
    "Moteur d'upscaling":                  "Upscaling engine",
    "Facteur":                             "Factor",
    "Modèle Topaz":                        "Topaz model",
    "Upscaler toute la file":              "Upscale entire queue",
    "Vidéothèque indisponible.":           "Library unavailable.",
    "clip(s) importé(s) depuis la Vidéothèque.":  "clip(s) imported from the library.",
    "upscalé(s)":                          "upscaled",
    "erreur(s)":                           "error(s)",
    "Upscale":                             "Upscale",
    "Envoyer vers l'onglet Upscaling (Live)":  "Send to the Upscaling tab (Live)",
    "Découpe le conducteur en séquence (Live/Mapping)":
        "Breaks the rundown into a sequence (Live/Mapping)",
    "Écris d'abord un texte à mettre en page.": "Write a text to format first.",
    "Écris d'abord un texte à analyser.":  "Write a text to analyze first.",
    "Écris d'abord un conducteur à découper.": "Write a rundown to break down first.",
    # Panneau Conducteur (Claude IA / Générer / Références)
    "☁  Claude IA":                        "☁  Claude AI",
    # Scénario Cinéma : section « Claude IA » renommée « Écriture assistée par IA »
    "☁  Écriture assistée par IA":         "☁  AI-assisted writing",
    "⚡  Générer depuis le conducteur":     "⚡  Generate from the rundown",
    "🎨  Références visuelles":             "🎨  Visual references",
    "Références visuelles":                "Visual references",
    "Mise en page":                        "Layout",
    "Met en forme la trame (typée Live/Mapping)": "Formats the outline (Live/Mapping-typed)",
    "Proposer un arrangement":             "Propose an arrangement",
    "Réécrit une version améliorée de la trame": "Rewrites an improved version of the outline",
    "Générer le casting":                  "Generate the casting",
    "Identifier les personnages depuis la trame": "Identify characters from the outline",
    "Générer les accessoires":             "Generate the props",
    "Identifier les accessoires depuis la trame": "Identify props from the outline",
    "Générer les véhicules":               "Generate the vehicles",
    "Identifier les véhicules depuis la trame": "Identify vehicles from the outline",
    "Générer le découpage":                "Generate the breakdown",
    "Découpe la trame en séquence (Live/Mapping)": "Breaks the outline into a sequence (Live/Mapping)",
    "Conducteur vide":                      "Empty running order",
    "Le conducteur sélectionné est vide.":  "The selected running order is empty.",
    "Réécriture des prompts":               "Prompt rewrite",
    "⚠  Cette génération va RÉÉCRIRE les prompts.":
        "⚠  This generation will REWRITE the prompts.",
    "La Mise en page PANDORA sert de source, mais l'IA reformule chaque plan pour "
    "produire le découpage : vos prompts co-écrits seront réécrits.\n\n"
    "Continuer quand même ?":
        "The PANDORA layout is used as the source, but the AI rephrases every shot to "
        "produce the breakdown: your co-written prompts will be rewritten.\n\n"
        "Continue anyway?",
    "Continuer":                            "Continue",
    "Tout générer":                        "Generate all",
    "Casting + accessoires + véhicules + découpage": "Casting + props + vehicles + breakdown",
    "Ajouter des images":                  "Add images",
    "Photos de lieux, ambiances, références": "Photos of places, moods, references",
    "Analyser avec Claude":                "Analyze with Claude",
    "Enrichit la trame à partir des images": "Enriches the outline from the images",
    "Mise en page en cours via Claude…":   "Formatting via Claude…",
    "Arrangement en cours via Claude…":    "Arranging via Claude…",
    "Trame mise à jour par Claude.":       "Outline updated by Claude.",
    "Extraction en cours via Claude…":     "Extracting via Claude…",
    "éléments ajoutés à":                  "items added to",
    "Lancer l'extraction du casting, des accessoires, des véhicules et "
    "le découpage depuis la trame ?":
        "Run extraction of casting, props, vehicles and the breakdown from the outline?",
    "Tout générer — en cours via Claude…": "Generate all — running via Claude…",
    "Tout générer terminé.":               "Generate all finished.",
    "Choisir des images de référence":     "Choose reference images",
    "Ajoutez d'abord des images de référence.": "Add reference images first.",
    "Analyse des références avec Claude…": "Analyzing references with Claude…",
    "Trame enrichie depuis les références.": "Outline enriched from the references.",
    "Écrivez la trame de votre performance… (ambiances, moments, montée, "
    "ruptures, final). Claude la découpera en segments selon le mode choisi.":
        "Write the outline of your performance… (moods, moments, build-up, breaks, "
        "finale). Claude will break it into segments based on the chosen mode.",
    "Mode Mapping : la trame sera découpée en une séquence CONTINUE projetée "
    "sur une façade verrouillée (caméra fixe, raccord automatique).":
        "Mapping mode: the outline will be broken into a CONTINUOUS sequence projected "
        "onto a locked facade (static camera, automatic continuity).",
    "Mode Live : la trame sera découpée en une suite de plans/loops pour "
    "votre performance VJ (valeurs de plan, mouvements).":
        "Live mode: the outline will be broken into a series of shots/loops for your "
        "VJ performance (shot sizes, movements).",
    # Séquences
    "Source de mapping :":                 "Mapping source:",
    "Choisir la façade…":                  "Choose facade…",
    "Choisir la façade à mapper":          "Choose the facade to map",
    "Raccord continu (un seul plan long)": "Continuous take (one long shot)",
    "Ajouter un plan":                     "Add a shot",
    "Aucun plan. Cliquez « + » ou générez le découpage depuis le Conducteur.":
        "No shot yet. Click “+” or generate the breakdown from the Rundown.",
    "(plan sans description)":             "(shot without description)",
    "Aucun plan sélectionné":              "No shot selected",
    "Valeur de plan":                      "Shot size",
    "Mouvement":                           "Movement",
    "Supprimer ce plan":                   "Delete this shot",
    "Plan":                                "Shot",
    "Écrivez la trame de votre performance. À la création, vous choisissez "
    "Live ou Mapping : l'arrangement avec Claude et la mise en page PANDORA "
    "sont alors calibrés pour produire un découpage adapté — séquence live "
    "ou séquence à mapper. À venir.":
        "Write the outline of your performance. When creating it, you choose Live or "
        "Mapping: the Claude arrangement and the PANDORA layout are then calibrated to "
        "produce a suitable breakdown — a live sequence or a sequence to map. Coming soon.",
    "Personnages et performers de la performance, propres au module Live "
    "(générés et stockés séparément du Cinéma). À venir.":
        "Characters and performers of the show, specific to the Live module (generated "
        "and stored separately from Cinema). Coming soon.",
    "Objets et accessoires propres au Live, avec leurs images de référence. "
    "À venir.":
        "Objects and props specific to Live, with their reference images. Coming soon.",
    "Véhicules propres au Live, avec leurs images de référence. À venir.":
        "Vehicles specific to Live, with their reference images. Coming soon.",
    "Séquence destinée à être mappée sur un bâtiment. On choisit la source "
    "de mapping (façade), puis on construit une séquence continue où les plans "
    "s'enchaînent via le raccord automatique — pour ne former qu'un seul plan "
    "long. À venir.":
        "A sequence meant to be mapped onto a building. You pick the mapping source "
        "(facade), then build a continuous sequence where shots chain together via "
        "auto-continuity — forming a single long take. Coming soon.",
    "Cet onglet générera les loops directement à partir de vos séquences "
    "(onglet Séquences) : choix du segment, du style et du moteur, puis envoi "
    "vers Resolume. Disponible une fois les Séquences construites.":
        "This tab will generate loops directly from your sequences (Sequences tab): "
        "pick the segment, style and engine, then send to Resolume. Available once "
        "Sequences are built.",
    "Studio IA":                           "AI Studio",
    "Séquences":                           "Sequences",
    "Studio IA — Live":                    "AI Studio — Live",
    "Génération de loops vidéo optimisés pour Resolume.":
        "Generation of video loops optimized for Resolume.",
    "Onglet « Génération directe » : choisissez un moteur et lancez un loop.":
        "“Direct generation” tab: pick an engine and launch a loop.",
    "Un sélecteur de 20 styles VJ sera intégré à la génération.":
        "A selector of 20 VJ styles will be integrated into generation.",
    "Mode loop Resolume : la première image rejoint la dernière (boucle parfaite).":
        "Resolume loop mode: the first frame meets the last (perfect loop).",
    "Sans clé fal.ai, la génération est simulée (mode démo).":
        "Without a fal.ai key, generation is simulated (demo mode).",
    "Enchaînements de loops pour le live (équivalent storyboard).":
        "Loop sequences for live (storyboard equivalent).",
    "Composez des séquences de loops par segment.":
        "Build loop sequences segment by segment.",
    "À venir : style par segment, durées, transitions, export Resolume.":
        "Coming: per-segment style, durations, transitions, Resolume export.",
    "Composez des enchaînements de loops optimisés pour Resolume — "
    "l'équivalent du storyboard, pensé pour le live. Choix du style par "
    "segment, durées et transitions, puis export vers votre composition. "
    "Cette partie sera développée prochainement.":
        "Build chains of loops optimized for Resolume — the storyboard equivalent, "
        "designed for live. Per-segment style, durations and transitions, then export "
        "to your composition. This part will be developed soon.",

    # ── Communs ────────────────────────────────────────────────────────────────
    "Annuler":              "Cancel",
    "↑  Importer des photos": "↑  Import photos",
    "Copier le texte":      "Copy text",
    "Copié":                "Copied",
    "Traduction du prompt en français…":  "Translating prompt to French…",
    "Erreur d'enregistrement":  "Save error",
    "Le scénario n'a pas pu être enregistré :":
        "The screenplay could not be saved:",
    "Scénario enregistré":  "Screenplay saved",
    "Scénario reconstruit enregistré":  "Reconstructed screenplay saved",
    "caractères":           "characters",
    "sous":                 "under",
    "Ouvre l'onglet Scénario pour le voir.":  "Open the Screenplay tab to see it.",
    "Sauvegarder":          "Save",
    "💾  Sauvegarder":      "💾  Save",
    "📂  Ouvrir":           "📂  Open",
    "Ouvert":               "Opened",
    "Sauvegardé.":          "Saved.",
    "Sauvegarder dans un fichier":  "Save to a file",
    "Ouvrir depuis un fichier":     "Open from a file",
    "Rien à sauvegarder.":  "Nothing to save.",
    "Charger ce fichier ? Les éléments actuels seront remplacés.":
        "Load this file? The current items will be replaced.",
    "{n} élément(s) chargé(s).":    "{n} item(s) loaded.",
    "Fermer":               "Close",
    "Supprimer":            "Delete",
    "Ajouter":              "Add",
    "Modifier":             "Edit",
    "Éditer":               "Edit",
    "Importer":             "Import",
    "Exporter":             "Export",
    "Générer":              "Generate",
    "Générer tout":         "Generate all",
    "OK":                   "OK",
    "Oui":                  "Yes",
    "Non":                  "No",
    "Confirmer":            "Confirm",
    "Retour":               "Back",
    "Suivant":              "Next",
    "Précédent":            "Previous",
    "Terminer":             "Done",
    "Valider":              "Validate",
    "Appliquer":            "Apply",
    "Réinitialiser":        "Reset",
    "Chargement…":          "Loading…",
    "Chargement...":        "Loading...",
    "Génération en cours…": "Generating…",
    "Génération en cours...": "Generating...",
    "Terminé":              "Done",
    "Erreur":               "Error",
    "Succès":               "Success",
    "Attention":            "Warning",
    "Information":          "Information",
    "Aucun résultat":       "No results",
    "Rechercher…":          "Search…",
    "Rechercher...":        "Search...",
    "Nom":                  "Name",
    "Description":          "Description",
    "Notes":                "Notes",
    "Image":                "Image",
    "Date":                 "Date",
    "Statut":               "Status",
    "Type":                 "Type",
    "Durée":                "Duration",
    "Résolution":           "Resolution",
    "Modèle":               "Model",
    "Prompt":               "Prompt",
    "Nouveau":              "New",
    "Ouvrir":               "Open",
    "Parcourir…":           "Browse…",
    "Parcourir...":         "Browse...",
    "Copier":               "Copy",
    "Coller":               "Paste",
    "Couper":               "Cut",
    "Sélectionner":         "Select",
    "Tout sélectionner":    "Select all",
    "Désélectionner":       "Deselect",
    "Actualiser":           "Refresh",
    "Recharger":            "Reload",

    # ── Navigation ─────────────────────────────────────────────────────────────
    "Projets":              "Projects",
    "Scénario":             "Screenplay",
    "Storyboard":           "Storyboard",
    "Castings":             "Cast",
    "Décors":               "Locations",
    "Accessoires":          "Props",
    "HMC":                  "HMC",
    "Véhicules":            "Vehicles",
    "Image & Son":          "Camera & Sound",
    "Doublage":             "Dubbing",
    "Seedance 2.0":         "Seedance 2.0",
    "Paramètres":           "Settings",

    # ── Page Projets ───────────────────────────────────────────────────────────
    "Nouveau projet":             "New project",
    "✦  Nouveau projet":          "✦  New project",
    "Ouvrir un projet":           "Open a project",
    "Ouvrir un dossier…":         "Open a folder…",
    "Créer un projet":            "Create a project",
    "Nom du projet":              "Project name",
    "Emplacement":                "Location",
    "Projets récents":            "Recent projects",
    "PROJETS RÉCENTS":            "RECENT PROJECTS",
    "PROJET ACTUEL":              "CURRENT PROJECT",
    "Aucun projet récent":        "No recent projects",
    "Aucun autre projet récent.": "No other recent project.",
    "Créer":                      "Create",

    # ── Splash ────────────────────────────────────────────────────────────────
    "Suite de pré-production IA":                         "AI pre-production suite",
    "  NOUVEAU PROJET":                                   "  NEW PROJECT",
    "  OUVRIR UN PROJET":                                 "  OPEN PROJECT",
    "Aucun projet récent.\nCrée ton premier projet →":    "No recent projects.\nCreate your first project →",
    "Votre environnement créatif pour le cinéma et le live": "Your creative environment for cinema and live",
    "Créez un film ou une vidéo générés par IA":             "Create a film or an AI-generated video",
    "Créez un live vidéo ou un mapping générés par IA":      "Create a live video or AI-generated mapping",
    "Créez un projet vierge et commencez l'écriture.":        "Create a blank project and start writing.",
    "Parcourez vos projets en local.":                        "Browse your local projects.",
    "Le module Live n'est pas disponible dans cette édition.": "The Live module is not available in this edition.",
    "Ce dossier ne contient pas de projet PANDORA valide.":   "This folder does not contain a valid PANDORA project.",

    # ── Dates relatives ───────────────────────────────────────────────────────
    "Aujourd'hui":          "Today",
    "Hier":                 "Yesterday",

    # ── Page Scénario ──────────────────────────────────────────────────────────
    "Nouveau scénario":          "New screenplay",
    "Importer un fichier":       "Import a file",
    "Scénarios récents":         "Recent screenplays",
    "Écrire depuis zéro":        "Write from scratch",
    "Aucun scénario récent.":    "No recent screenplay.",
    "↩  Annuler":           "↩  Undo",
    "↪  Refaire":           "↪  Redo",
    "✚ Nouvelle version":   "✚ New version",
    "⤓ Charger":            "⤓ Load",
    "✕ Supprimer":          "✕ Delete",
    "Mettre en page":       "Format",
    "Analyser et arranger": "Analyze & arrange",
    "☁ Claude IA":          "☁ Claude AI",
    "☁ Générer depuis le scénario": "☁ Generate from screenplay",
    "Génération automatique depuis le scénario": "Auto-generate from screenplay",
    "Personnages":          "Characters",
    "Lieux / Décors":       "Locations / Sets",
    "Intensité d'arrangement": "Arrangement intensity",
    "Version":              "Version",
    "Versions":             "Versions",
    "Éditeur":              "Editor",
    "Résultat":             "Result",
    "Analyse":              "Analysis",
    "Scénario":             "Screenplay",

    # ── Réorg panneau droit : Conducteur/Scénario + Finalisation (2026-07-06) ──
    "Co-écriture":                         "Co-writing",
    "Finalisation":                        "Finalization",
    "Co-écriture des plans":               "Shot-by-shot co-writing",
    # ── Enrichissement chirurgical (Références visuelles) ─────────────────────
    "{n} passage(s) enrichi(s) ✓":          "{n} passage(s) enriched ✓",
    " · {n} non localisé(s)":               " · {n} not located",
    "Aucun passage à enrichir localisé":    "No passage to enrich was located",
    "✓  Conducteur déjà enrichi":           "✓  Rundown already enriched",
    "✓  Scénario déjà enrichi":             "✓  Screenplay already enriched",
    "Déjà enrichi avec l'analyse courante — clique pour ré-enrichir.":
        "Already enriched with the current analysis — click to re-enrich.",
    "Générer depuis le conducteur":        "Generate from the rundown",
    "Générer depuis le scénario":          "Generate from the screenplay",
    "Analyse la structure du conducteur (rythme, séquences)":
        "Analyzes the rundown structure (pacing, sequences)",
    "Dialogue avec l'assistant pour réécrire le conducteur":
        "Chat with the assistant to rewrite the rundown",
    "Analyse la structure narrative du scénario":
        "Analyzes the screenplay's narrative structure",
    "Dialogue avec l'assistant pour réécrire le scénario":
        "Chat with the assistant to rewrite the screenplay",
    "Réécrire/enrichir chaque plan un par un avant le découpage":
        "Rewrite/enrich each shot one by one before the breakdown",
    "Réécrire/enrichir chaque plan un par un avant le storyboard":
        "Rewrite/enrich each shot one by one before the storyboard",
    "Écris d'abord un conducteur à co-écrire.":
        "Write a rundown to co-write first.",
    "Écris d'abord un scénario à co-écrire.":
        "Write a screenplay to co-write first.",
    "Génère d'abord « Mise en page PANDORA », puis co-écris les plans.":
        "Generate “PANDORA layout” first, then co-write the shots.",
    "Plans co-écrits appliqués à la mise en page ✓":
        "Co-written shots applied to the layout ✓",
    # ── Fenêtre de co-écriture des plans ──────────────────────────────────────
    "☁  Co-écriture des plans — Finalisation":  "☁  Shot co-writing — Finalization",
    "☁  Co-écriture des plans":                 "☁  Shot co-writing",
    "Choisis un plan, dialogue avec l'assistant pour le réécrire et l'enrichir, puis applique-le. Le reste de la mise en page reste intact.":
        "Pick a shot, chat with the assistant to rewrite and enrich it, then apply it. The rest of the layout stays untouched.",
    "PLANS":                                    "SHOTS",
    "APERÇU DU PLAN":                           "SHOT PREVIEW",
    "DIALOGUE":                                 "DIALOGUE",
    "Aucun plan détecté. Génère d'abord « Mise en page PANDORA », puis reviens co-écrire les plans un par un.":
        "No shot detected. Generate “PANDORA layout” first, then come back to co-write the shots one by one.",
    "Ex : « Rends ce plan plus intime, lumière tamisée, caméra plus proche… »":
        "E.g. “Make this shot more intimate, dim light, closer camera…”",
    "Décris à l'assistant comment retravailler ce plan.":
        "Describe to the assistant how to rework this shot.",
    "Toi":                                      "You",
    "Assistant":                                "Assistant",
    "{n} plan(s)":                              "{n} shot(s)",
    "💬  Envoyer à l'assistant":                "💬  Send to the assistant",
    "✏️  Modifier le plan":                     "✏️  Modify the shot",
    "◆  Tous les plans":                        "◆  All shots",
    "✏️  Modifier tous les plans":              "✏️  Modify all shots",
    "Appliquer un correctif à TOUS les plans en une fois (ex. « corrige tous les plans pour n'utiliser qu'une seule fenêtre »).":
        "Apply a fix to ALL shots at once (e.g. “fix every shot to use only one window”).",
    "◆ TOUS LES PLANS sélectionnés ({n} plans).\n\nÉcris une consigne puis « Modifier tous les plans » pour l'appliquer à l'ENSEMBLE des plans en une fois (ex. « corrige tous les plans pour n'utiliser qu'une seule fenêtre »).\n« Envoyer à l'assistant » discute du correctif sans rien appliquer.\n\nTout reste enregistré automatiquement — Ctrl+Z pour annuler.":
        "◆ ALL SHOTS selected ({n} shots).\n\nType an instruction then “Modify all shots” to apply it to EVERY shot at once (e.g. “fix every shot to use only one window”).\n“Send to the assistant” discusses the fix without applying anything.\n\nEverything is saved automatically — Ctrl+Z to undo.",
    "Applique ce qu'on vient de discuter à TOUS les plans concernés.":
        "Apply what we just discussed to ALL relevant shots.",
    "Tous les plans corrigés ✓ (Ctrl+Z pour annuler)":
        "All shots fixed ✓ (Ctrl+Z to undo)",
    "Correctif appliqué — ⚠ {a}/{b} plans (réponse peut-être tronquée, Ctrl+Z pour annuler)":
        "Fix applied — ⚠ {a}/{b} shots (response may be truncated, Ctrl+Z to undo)",
    "Réponse inattendue — aucun plan reconnu (rien appliqué)":
        "Unexpected response — no shot recognized (nothing applied)",
    "Correctif en cours… {p} plans":            "Fixing… {p} shots",
    "⚠ Correctif NON appliqué ({a}/{b} plans reçus) — aucun plan perdu. Réessaie.":
        "⚠ Fix NOT applied ({a}/{b} shots received) — no shot lost. Try again.",
    "Aucun plan à corriger.":                   "No shot to fix.",
    "Correctif interrompu (réponse incomplète) — RIEN n'a été appliqué pour ne perdre aucun plan. Réessaie.":
        "Fix interrupted (incomplete response) — NOTHING was applied so no shot is lost. Try again.",
    "💾  Sauvegarder":                          "💾  Save",
    "📂  Ouvrir":                               "📂  Open",
    "Enregistrer la co-écriture dans un fichier (copie de sécurité avant d'appliquer).":
        "Save the co-writing to a file (safety copy before applying).",
    "Charger une co-écriture enregistrée (remplace la mise en page ; Ctrl+Z pour annuler).":
        "Load a saved co-writing (replaces the layout; Ctrl+Z to undo).",
    "Rien à sauvegarder.":                      "Nothing to save.",
    "Sauvegarder la co-écriture":               "Save the co-writing",
    "Co-écriture sauvegardée ✓":                "Co-writing saved ✓",
    "Ouvrir une co-écriture":                   "Open a co-writing",
    "Fichier sans plan reconnu — non chargé.":  "File with no recognized shot — not loaded.",
    "Co-écriture chargée ✓ (Ctrl+Z pour annuler)":  "Co-writing loaded ✓ (Ctrl+Z to undo)",
    "Réécris le plan en appliquant ce qu'on vient de discuter.":
        "Rewrite the shot applying what we just discussed.",
    "Plan modifié ✓ (enregistré automatiquement)":  "Shot modified ✓ (saved automatically)",
    "Discuter du plan avec l'assistant (conseils, idées) — SANS modifier le plan.":
        "Discuss the shot with the assistant (advice, ideas) — WITHOUT modifying it.",
    "Appliquer une modification au plan : l'assistant le réécrit en tenant compte de la discussion.":
        "Apply a change to the shot: the assistant rewrites it taking the discussion into account.",
    # (« Rédaction en cours… » : clé déjà traduite plus bas dans le bloc arrangement —
    #  ne PAS la dupliquer ici, un dict Python garde la dernière valeur.)
    "Proposition prête — relis, ajuste, passe à un autre plan si besoin, puis « Appliquer les modifications ».":
        "Proposal ready — review, adjust, move to another shot if needed, then “Apply changes”.",
    "Plan appliqué à la mise en page ✓":        "Shot applied to the layout ✓",
    "Ajouter des images d'inspiration (bibliothèque ou fichier, max {n})":
        "Add inspiration images (library or file, max {n})",
    "✓  Appliquer les modifications":           "✓  Apply changes",
    "Réécris chaque plan avec l'assistant, réordonne-les, ajoute ou supprime — puis « Appliquer les modifications » écrit tout dans la mise en page en une fois.":
        "Rewrite each shot with the assistant, reorder them, add or delete — then “Apply changes” writes everything into the layout at once.",
    "Modifications non appliquées":             "Unapplied changes",
    "Des modifications n'ont pas été appliquées à la mise en page. Que veux-tu faire ?":
        "Some changes have not been applied to the layout. What do you want to do?",
    "Appliquer et fermer":                      "Apply and close",
    "Fermer sans appliquer":                    "Close without applying",
    "Supprimer ce plan":                        "Delete this shot",
    "Dupliquer ce plan":                        "Duplicate this shot",
    "＋  Ajouter un plan":                       "＋  Add a shot",
    "Glisse un plan pour le déplacer · clic droit : ajouter / dupliquer / supprimer":
        "Drag a shot to move it · right-click: add / duplicate / delete",
    "Plan déplacé ✓":                           "Shot moved ✓",
    "Plan ajouté ✓":                            "Shot added ✓",
    "Plan dupliqué ✓":                          "Shot duplicated ✓",
    "Plan supprimé ✓":                          "Shot deleted ✓",
    "Réécris chaque plan avec l'assistant, réordonne, ajoute ou supprime. Tout s'enregistre AUTOMATIQUEMENT dans la mise en page (Ctrl+Z pour annuler).":
        "Rewrite each shot with the assistant, reorder, add or delete. Everything is saved AUTOMATICALLY into the layout (Ctrl+Z to undo).",
    "Nouveau(x) plan(s) créé(s) — plans renumérotés. Relis, ajuste, puis « Appliquer les modifications ».":
        "New shot(s) created — shots renumbered. Review, adjust, then “Apply changes”.",
    "Plan {n} mis à jour ✓":                    "Shot {n} updated ✓",
    "Rien à annuler":                           "Nothing to undo",
    "Annulé ✓ (Ctrl+Y pour rétablir)":          "Undone ✓ (Ctrl+Y to redo)",
    "Rien à rétablir":                          "Nothing to redo",
    "Rétabli ✓":                                "Redone ✓",

    # ── Page Storyboard ────────────────────────────────────────────────────────
    "✚ Nouveau plan":           "✚ New shot",
    "✚  Ajouter un plan":       "✚  Add shot",
    "Ajouter un plan":          "Add shot",
    "Aperçu IA":                "AI Preview",
    "Générer les prompts":      "Generate prompts",
    "Générer les sketches":     "Generate sketches",
    "Exporter CSV":             "Export CSV",
    "Créer un storyboard":      "Create a storyboard",
    "Plan":                     "Shot",
    "PLAN":                     "SHOT",
    "Séquence":                 "Sequence",
    "Action":                   "Action",
    "ACTION":                   "ACTION",
    "MISE EN SCÈNE":            "STAGING",
    "MISE EN SCENE":            "STAGING",
    "Mouvement":                "Movement",
    "MOUVEMENT":                "MOVEMENT",
    "Valeur":                   "Size",
    "VALEUR":                   "SIZE",
    "Focal":                    "Focal",
    "FOCALE":                   "FOCAL",
    "Vitesse":                  "Speed",
    "VITESSE":                  "SPEED",
    "Décor":                    "Location",
    "DÉCORS":                   "LOCATIONS",
    "DECORS":                   "LOCATIONS",
    "Heure":                    "Time",
    "ACCESSOIRES":              "PROPS",
    "Acteurs":                  "Characters",
    "ACTEURS":                  "CAST",
    "Axe":                      "Axis",
    "AXE":                      "AXIS",
    "PROMPT":                   "PROMPT",
    "Aperçu":                   "Preview",
    "Éditer":                   "Edit",
    "Suppr":                    "Del",
    "Valider":                  "Confirm",

    # ── Page Castings ──────────────────────────────────────────────────────────
    "✚ Nouveau personnage":     "✚ New character",
    "Créer un personnage":      "Create a character",
    "Générer les personnages":  "Generate characters",
    "Modifier le personnage":   "Edit character",
    "Nouveau personnage":       "New character",
    "Image actuelle":           "Current image",
    "Modifier image":           "Change image",
    "Générer un portrait":      "Generate portrait",
    "Sauvegarder le personnage": "Save character",
    "Rendre non modifiable":    "Make non-editable",
    "Exporter cette image":     "Export this image",
    "Portrait généré":          "Generated portrait",
    "Utiliser cette image":     "Use this image",
    "Supprimer cette image":    "Delete this image",
    "Prompt pour tous réseaux": "Prompt for all networks",
    "🔍  Rechercher un personnage…": "🔍  Search characters…",
    "Rechercher un personnage…": "Search characters…",
    "Castings — Personnages du film": "Cast — Film characters",
    "▸ Créez une fiche par personnage : nom, rôle, description physique et psychologique.":
        "▸ Create a card per character: name, role, physical and psychological description.",
    "▸ Générez un portrait IA via Nano Banana en un clic (clé API requise dans Paramètres).":
        "▸ Generate an AI portrait via Nano Banana in one click (API key required in Settings).",
    "▸ Plusieurs portraits peuvent être générés pour un même personnage — choisissez le meilleur.":
        "▸ Multiple portraits can be generated for the same character — choose the best.",
    "▸ Les personnages sont réutilisés dans le storyboard et injectés comme références visuelles dans Seedance.":
        "▸ Characters are reused in the storyboard and injected as visual references in Seedance.",
    "▸ Filtrez et recherchez par nom ou rôle depuis la barre d'outils.":
        "▸ Filter and search by name or role from the toolbar.",

    # ── Dialogue personnage ─────────────────────────────────────────────────────
    "Éditer le personnage":     "Edit character",
    "Nouveau personnage":       "New character",
    "Prénom":                   "First name",
    "Nom de famille":           "Last name",
    "Surnom":                   "Nickname",
    "Rôle dans l'histoire":     "Role in the story",
    "Genre":                    "Gender",
    "Homme":                    "Male",
    "Femme":                    "Female",
    "Non-binaire":              "Non-binary",
    "Âge":                      "Age",
    "Traits de caractère":      "Character traits",
    "Biographie":               "Biography",
    "Apparence physique":       "Physical appearance",
    "Générer le portrait":      "Generate portrait",
    "✂ Supprimer le fond":      "✂ Remove background",
    "🖼 Générer depuis photo":   "🖼 Generate from photo",
    "Importer une photo":       "Import photo",
    "Importer":                 "Import",
    "Portrait":                 "Portrait",
    "Character sheet":          "Character sheet",

    # ── Dialogue décor ──────────────────────────────────────────────────────────
    "Créer un décor":           "Create a location",
    "Éditer le décor":          "Edit location",
    "Modifier le décor":        "Edit location",
    "Nouveau décor":            "New location",
    "Lieu":                     "Place",
    "Période":                  "Period",
    "Atmosphère":               "Atmosphere",
    "Générer le décor":         "Generate location",
    "Générer décor":            "Generate location",
    "🔍  Rechercher un décor…":  "🔍  Search locations…",
    "Rechercher un décor…":     "Search locations…",

    # ── Dialogue accessoire ─────────────────────────────────────────────────────
    "Créer un accessoire":      "Create a prop",
    "Éditer l'accessoire":      "Edit prop",
    "Modifier l'accessoire":    "Edit prop",
    "Nouvel accessoire":        "New prop",
    "Catégorie":                "Category",
    "Matière":                  "Material",
    "Couleur":                  "Color",
    "Générer l'accessoire":     "Generate prop",
    "🔍  Rechercher un accessoire…": "🔍  Search props…",
    "Rechercher un accessoire…": "Search props…",

    # ── Dialogue HMC ────────────────────────────────────────────────────────────
    "Créer un élément HMC":     "Create HMC item",
    "Éditer HMC":               "Edit HMC",
    "Modifier HMC":             "Edit HMC",
    "Nouveau HMC":              "New HMC",
    "Nouvel élément HMC":       "New HMC item",
    "Aucun élément HMC":        "No HMC items",
    "Cliquez sur Créer un élément pour commencer.": "Click Create an item to get started.",
    "Habillage":                "Costume",
    "Maquillage":               "Makeup",
    "Coiffure":                 "Hair",
    "Personnage associé":       "Associated character",
    "🔍  Rechercher…":           "🔍  Search…",
    "Rechercher…":              "Search…",

    # ── Dialogue véhicule ────────────────────────────────────────────────────────
    "Créer un véhicule":        "Create a vehicle",
    "Éditer le véhicule":       "Edit vehicle",
    "Modifier le véhicule":     "Edit vehicle",
    "Nouveau véhicule":         "New vehicle",
    "Aucun véhicule":           "No vehicles",
    "Cliquez sur Créer un véhicule pour commencer.": "Click Create a vehicle to get started.",
    "Marque":                   "Brand",
    "Année":                    "Year",
    "Immatriculation":          "License plate",
    "Générer le véhicule":      "Generate vehicle",
    "🔍  Rechercher un véhicule…": "🔍  Search vehicles…",
    "Rechercher un véhicule…":  "Search vehicles…",

    # ── Dialogue plan storyboard ─────────────────────────────────────────────────
    "Éditer le plan":           "Edit shot",
    "CAMÉRA":                   "CAMERA",
    "ÉLÉMENTS":                 "ELEMENTS",
    "MISE EN SCÈNE":            "STAGING",
    "DURÉE":                    "DURATION",
    "COMMENTAIRES":             "NOTES",
    "PROMPT SEEDANCE":          "SEEDANCE PROMPT",
    "Mouvement caméra":         "Camera movement",
    "Valeur de plan":           "Shot size",
    "Focale":                   "Focal length",
    "Optique":                  "Lens",
    "Vitesse tournage":         "Shooting speed",
    "Heure du plan":            "Shot time",
    "Axe caméra":               "Camera axis",
    "Placement caméra":         "Camera placement",
    "Placement acteurs":        "Actor placement",
    "Entrée dans le plan":      "Entering the shot",
    "Sortie du plan":           "Exiting the shot",
    "Placement micro":          "Mic placement",
    "Face":                     "Front",
    "Latéral 90°":              "Side 90°",
    "Dos":                      "Back",
    "Plongée":                  "High angle",
    "Contre-plongée":           "Low angle",
    "Générer la vidéo":         "Generate video",
    "Envoyer à Seedance":       "Send to Seedance",

    # ── Page Paramètres ─────────────────────────────────────────────────────────
    "Connexion DaVinci Resolve":    "DaVinci Resolve Connection",
    "Clés API":                     "API Keys",
    "Clé API fal.ai":               "fal.ai API Key",
    "Clé Anthropic":                "Anthropic API Key",
    "Clé Nano Banana":              "Nano Banana API Key",
    "Dossier de sortie":            "Output folder",
    # Emplacement des projets (disque externe) — Paramètres Cinéma ET Live
    "Dossier des projets":          "Projects folder",
    # Fenêtre « moteur cible » à la création du storyboard
    "Moteur de génération visé":    "Target generation engine",
    "Pour quel moteur écrit-on ce découpage ?":
        "Which engine are we writing this breakdown for?",
    "Chaque moteur attend une forme de prompt différente. Le découpage "
    "sera écrit dans celle du moteur choisi — c'est plus simple que de "
    "réécrire tous les plans ensuite.":
        "Each engine expects a different prompt shape. The breakdown will be "
        "written in the chosen engine's shape — simpler than rewriting every "
        "shot afterwards.",
    "Ce choix n'enferme rien : vous pourrez toujours rendre un plan "
    "avec un autre moteur depuis le Studio.":
        "This choice locks nothing in: you can still render any shot with "
        "another engine from the Studio.",
    "Écrire le découpage":          "Write the breakdown",
    "Forme du prompt":              "Prompt shape",
    # Sélecteur d'essai « Forme du prompt » (barre Storyboard)
    "essai":                        "trial",
    # Bascule « Prompt structuré / Prompt final » (barre Storyboard)
    "Prompt structuré":             "Structured prompt",
    "Prompt final":                 "Final prompt",
    "Modifier le prompt final":     "Edit the final prompt",
    "⟳ Composer ({n})":             "⟳ Compose ({n})",
    "Composer le prompt final des plans qui n'en ont pas "
    "(ou plus) — un appel IA par plan.":
        "Compose the final prompt of the shots that lack one "
        "(or lost it) — one AI call per shot.",
    "⟳ Composition… {i}/{n}":       "⟳ Composing… {i}/{n}",
    "Composition des prompts finaux…": "Composing final prompts…",
    "Composition des prompts finaux… {i}/{n}":
        "Composing final prompts… {i}/{n}",
    "Composer les prompts finaux":  "Compose final prompts",
    "Composer le prompt final de {n} plan(s) ?\n"
    "Un appel IA par plan — le texte composé est celui qui "
    "partira au moteur.":
        "Compose the final prompt of {n} shot(s)?\n"
        "One AI call per shot — the composed text is what will be sent to "
        "the engine.",
    "{ok} plan(s) composé(s), {ko} en échec (plans {plans}).\n\n"
    "Raison : {why}":
        "{ok} shot(s) composed, {ko} failed (shots {plans}).\n\n"
        "Reason: {why}",
    "Prompts finaux : {i}/{n} plans composés…":
        "Final prompts: {i}/{n} shots composed…",
    "Ce texte est CE QUI PART au moteur — anglais, dans sa grammaire. "
    "Après validation, PANDORA réaligne le document structuré du plan sur vos "
    "changements (quelques secondes).":
        "This text is WHAT IS SENT to the engine — English, in its grammar. "
        "After you confirm, PANDORA realigns the shot's structured document "
        "with your changes (a few seconds).",
    "Votre document de travail : les blocs qui structurent le plan. "
    "C'est ce que vous éditez.":
        "Your working document: the blocks that structure the shot. This is "
        "what you edit.",
    "Le texte réellement envoyé au moteur, réécrit en anglais dans sa "
    "grammaire. Affiché seulement s'il a déjà été composé.":
        "The text actually sent to the engine, rewritten in English in its own "
        "grammar. Shown only if it has already been composed.",
    "La forme ne concerne que le prompt final — passez en « Prompt "
    "final » pour la changer.":
        "The shape only affects the final prompt — switch to “Final prompt” to "
        "change it.",
    "Automatique (recommandé par le moteur)": "Automatic (engine's own shape)",
    "Fiche technique":              "Technical sheet",
    "Phrase de réalisateur":        "Director's sentence",
    "Directive courte":             "Short directive",
    "Prose dense":                  "Dense prose",
    "PANDORA choisit la forme d'après le moteur visé. C'est le comportement "
    "d'origine.":
        "PANDORA picks the shape from the target engine. Original behaviour.",
    "Une ligne par poste : Camera:, Subject:, Action:, Lighting:, Style:.":
        "One line per department: Camera:, Subject:, Action:, Lighting:, Style:.",
    "Une phrase continue qui décrit le plan comme on le dirait à un chef "
    "opérateur, puis une phrase de détails.":
        "One continuous sentence describing the shot the way you would tell a "
        "cinematographer, then a sentence of detail.",
    "Ce qui bouge, où va la caméra. Rien d'autre.":
        "What moves, where the camera goes. Nothing else.",
    "Un bloc serré, sans étiquettes et sans remplissage.":
        "One tight block, no labels and no filler.",
    "Résolutions":                  "Resolutions",
    "Durées":                       "Durations",
    "Images de référence":          "Reference images",
    "Coût indicatif":               "Indicative cost",
    "en 720p":                      "at 720p",
    "Les fiches sont désignées dans le prompt (@Image1).":
        "Sheets are addressed inside the prompt (@Image1).",
    "Audio natif : chaque plan reçoit une clause sonore.":
        "Native audio: every shot gets a sound clause.",
    "Aucune contrainte particulière relevée pour ce moteur.":
        "No specific constraint recorded for this engine.",
    "DOSSIER DES PROJETS":          "PROJECTS FOLDER",
    "Parcourir…":                   "Browse…",
    "Choisir le dossier des projets": "Choose the projects folder",
    "Dossier par défaut.":          "Default folder.",
    "Dossier par défaut — créé au premier projet.":
        "Default folder — created with your first project.",
    "Dossier accessible ✓":         "Folder reachable ✓",
    "⚠  Dossier introuvable actuellement (disque débranché ?). "
    "Les projets qui s'y trouvent ne sont pas listés tant qu'il "
    "n'est pas rebranché — ils ne sont pas perdus.":
        "⚠  Folder currently unreachable (drive unplugged?). Projects stored "
        "there are not listed until it is plugged back in — they are not lost.",
    "Les nouveaux projets seront créés ici — pratique pour travailler "
    "sur un disque externe depuis plusieurs machines. Changer ce dossier "
    "ne déplace aucun projet existant : déplacez-le vous-même, puis "
    "utilisez « Ouvrir un projet » une fois.":
        "New projects will be created here — handy for working from an "
        "external drive across several machines. Changing this folder does not "
        "move any existing project: move it yourself, then use “Open a "
        "project” once.",
    "Langue":                       "Language",
    "Sauvegarder les paramètres":   "Save settings",
    "Modèle de génération d'images": "Image Generation Model",
    "Utilisé pour les portraits (Castings), décors, accessoires, HMC et véhicules.":
        "Used for portraits (Cast), locations, props, HMC and vehicles.",
    "Tester API fal.ai":            "Test fal.ai API",
    "Tester API Anthropic":         "Test Anthropic API",
    "fal.ai — Seedance 2.0 (vidéo)  ·  Nano Banana (portraits, accessoires, HMC)":
        "fal.ai — Seedance 2.0 (video)  ·  Nano Banana (portraits, props, HMC)",
    "Anthropic — Claude  (optimisation prompts, scénario, storyboard)":
        "Anthropic — Claude  (prompt optimization, screenplay, storyboard)",
    "⇗  Obtenir une clé fal.ai":    "⇗  Get a fal.ai key",
    "⇗  Obtenir une clé Anthropic": "⇗  Get an Anthropic key",
    "Guide de connexion DaVinci Resolve": "DaVinci Resolve connection guide",
    "Comment obtenir les clés API": "How to get API keys",
    "Recommandé — Gemini 3.1 Flash · rapide · $0.08/image":
        "Recommended — Gemini 3.1 Flash · fast · $0.08/image",
    "Haute qualité — Gemini 3 Pro · $0.15/image · plus lent":
        "High quality — Gemini 3 Pro · $0.15/image · slower",
    "Ultra-rapide — idéal pour sketches storyboard · ~$0.003/image":
        "Ultra-fast — ideal for storyboard sketches · ~$0.003/image",
    "Texte dans l'image parfait — logos, inscriptions · ~$0.21/image":
        "Perfect in-image text — logos, signs · ~$0.21/image",
    "Sauvegardé":                   "Saved",
    "Configuration sauvegardée ✓":  "Configuration saved ✓",
    "Clé manquante":                "Missing key",
    "Entre ta clé API Anthropic d'abord !": "Enter your Anthropic API key first!",
    "✓ Connexion OK":               "✓ Connection OK",
    "Clé Anthropic valide !":       "Anthropic API key is valid!",
    "Clé invalide":                 "Invalid key",
    "La clé API Anthropic est incorrecte.": "The Anthropic API key is incorrect.",
    "anthropic manquant":           "anthropic missing",
    "Installe le client :\n\npip install anthropic": "Install the client:\n\npip install anthropic",

    # ── Page Paramètres supplémentaires ───────────────────────────────────────
    "Vérification Backend DANGER":   "Backend Check DANGER",
    "Manuel d'utilisation":          "User manual",
    "Financer le plugin":            "Fund the plugin",
    "Test backend API":              "Test backend API",
    "Test DaVinci Resolve API":      "Test DaVinci Resolve API",
    "Save":                          "Save",

    # ── Page Doublage ──────────────────────────────────────────────────────────
    "Doublage & Post-Production Audio":  "Dubbing & Audio Post-Production",
    "En développement...":              "Under development...",
    "Synthèse vocale IA, assignation aux personnages, Sound FX et Ambiences... en cours de développement.":
        "AI voice synthesis, character assignment, Sound FX and Ambiences... under development.",
    "Synthèse Vocale IA — Kokoro TTS":  "AI Voice Synthesis — Kokoro TTS",
    "Génère des voix naturelles en anglais, espagnol, portugais, italien, japonais et mandarin."
    "  ·  $0.02 / 1 000 caractères":
        "Generates natural voices in English, Spanish, Portuguese, Italian, Japanese and Mandarin."
        "  ·  $0.02 / 1,000 characters",
    "Texte à synthétiser :":        "Text to synthesize:",
    "Voix :":                       "Voice:",
    "Vitesse : 1.0×":               "Speed: 1.0×",
    "🎙  Générer la voix":           "🎙  Generate voice",
    "Fichiers Audio Générés":        "Generated Audio Files",
    "Aucun fichier généré pour l'instant.": "No files generated yet.",
    "▶  Lire":                       "▶  Play",
    "Ouvrir le dossier":             "Open folder",
    "Suppression de Fond — BiRefNet": "Background Removal — BiRefNet",
    "Supprime automatiquement le fond d'une photo de personnage ou de décor."
    "  Résultat PNG avec canal alpha transparent.":
        "Automatically removes the background from a character or location photo."
        "  Result: PNG with transparent alpha channel.",
    "── Recommandées ──":            "── Recommended ──",
    "── Toutes les voix ──":         "── All voices ──",
    "Entrez ici le texte à synthétiser…\n\n"
    "Conseil : pour un résultat optimal, écrivez en anglais. "
    "Le texte sera lu tel quel par la voix sélectionnée.":
        "Enter the text to synthesize here…\n\n"
        "Tip: for best results, write in English. "
        "The text will be read as-is by the selected voice.",
    "Sélectionner une image…":       "Select an image…",
    "Aucune image sélectionnée":     "No image selected",
    "✂ Supprimer le fond":           "✂ Remove background",
    "Lipsync — Conseil":             "Lipsync — Tip",
    "Lipsync via Seedance T2V":      "Lipsync via Seedance T2V",
    "→ Aller à Seedance 2.0":        "→ Go to Seedance 2.0",

    # ── Studio IA (AI Studio) ────────────────────────────────────────────────────
    "Outils génériques":             "Generic tools",
    "Audio prompt":                  "Audio prompt",
    "Musique générée":               "Generated music",
    "Sons libres":                   "Free sounds",
    "Export vers Media Pool":        "Export to Media Pool",
    "Générer les ressources":        "Generate assets",
    "Génération directe":            "Direct generation",
    "Générer un fichier avec Seedance 2.0": "Generate a file with Seedance 2.0",

    # ── Seedance / Onglets vidéo ────────────────────────────────────────────────
    "Text-to-Video":                 "Text-to-Video",
    "Image-to-Video":                "Image-to-Video",
    "Extension":                     "Extension",
    "Référence":                     "Reference",
    "Kling & PixVerse":              "Kling & PixVerse",
    "Historique":                    "History",
    "Prompt négatif":                "Negative prompt",
    "Image de départ":               "Start image",
    "Image de fin":                  "End image",
    "Image source":                  "Source image",
    "Vidéo source":                  "Source video",
    "Audio":                         "Audio",
    "Générer l'audio":               "Generate audio",
    "Moteur vidéo":                  "Video engine",
    "Moteur de génération":          "Generation engine",
    "✎  Générer le scénario":        "✎  Generate the screenplay",
    "✎  Générer le conducteur":      "✎  Generate the rundown",
    "Réécrit le scénario COMPLET en intégrant toute la discussion "
    "(coûteux en tokens — le chat ne modifie que les passages demandés).":
        "Rewrites the FULL screenplay, incorporating the whole discussion "
        "(token-heavy — the chat only edits the requested passages).",
    "Réécrit le conducteur COMPLET en intégrant toute la discussion "
    "(coûteux en tokens — le chat ne modifie que les passages demandés).":
        "Rewrites the FULL rundown, incorporating the whole discussion "
        "(token-heavy — the chat only edits the requested passages).",
    # Co-écriture — bouton ciblé « Réécrire selon la co-écriture » + « Générer tout … »
    "✦  Réécrire selon la co-écriture":  "✦  Rewrite from the co-writing",
    # Co-écriture — anti-perte de travail (2026-07-21) : relance auto + alerte tokens
    "↻ Nouvelle tentative automatique sur les passages non retrouvés…":
        "↻ Automatic retry on the passages that were not found…",
    "⚠ La session devient volumineuse — on approche de la limite de tokens. "
    "Pour ne rien perdre : lance « ✦ Réécrire selon la co-écriture » pour "
    "consolider les changements, applique le scénario au projet, puis "
    "continue la discussion.":
        "⚠ The session is getting large — we are approaching the token limit. "
        "To avoid losing anything: run \"✦ Rewrite from the co-writing\" to "
        "consolidate the changes, apply the screenplay to the project, then "
        "continue the discussion.",
    "⚠ La session devient volumineuse — on approche de la limite de tokens. "
    "Pour ne rien perdre : lance « ✦ Réécrire selon la co-écriture » pour "
    "consolider les changements, applique le conducteur au projet, puis "
    "continue la discussion.":
        "⚠ The session is getting large — we are approaching the token limit. "
        "To avoid losing anything: run \"✦ Rewrite from the co-writing\" to "
        "consolidate the changes, apply the show script to the project, then "
        "continue the discussion.",
    "✎  Générer tout le scénario":       "✎  Generate the whole screenplay",
    "✎  Générer tout le conducteur":     "✎  Generate the whole rundown",
    "Applique les modifications discutées, mais SEULEMENT sur les passages "
    "travaillés dans le chat — le reste du scénario est conservé tel quel "
    "(sans risque de troncature).":
        "Applies the discussed changes, but ONLY to the passages worked on in the "
        "chat — the rest of the screenplay is kept as is (no truncation risk).",
    "Applique les modifications discutées, mais SEULEMENT sur les passages "
    "travaillés dans le chat — le reste du conducteur est conservé tel quel "
    "(sans risque de troncature).":
        "Applies the discussed changes, but ONLY to the passages worked on in the "
        "chat — the rest of the rundown is kept as is (no truncation risk).",
    "Réécrit le scénario ENTIER en intégrant toute la discussion, y compris "
    "les passages non abordés (coûteux en tokens).":
        "Rewrites the WHOLE screenplay, incorporating the entire discussion, "
        "including passages not addressed (token-heavy).",
    "Réécrit le conducteur ENTIER en intégrant toute la discussion, y compris "
    "les passages non abordés (coûteux en tokens).":
        "Rewrites the WHOLE rundown, incorporating the entire discussion, "
        "including passages not addressed (token-heavy).",
    "Supprimer la dernière frame de ce plan (repart du mood à la régénération)":
        "Delete this shot's last frame (regenerating restarts from the mood)",
    "⚠  Ce moteur ne supporte pas les images de référence nativement. "
    "Vos personnages, décors et accessoires seront convertis en mots-clés de style "
    "via Claude Vision et ajoutés au prompt texte.":
        "⚠  This engine does not natively support reference images. "
        "Your characters, sets and props will be converted to style keywords "
        "via Claude Vision and added to the text prompt.",
    "Créer un nouveau clip":         "Create a new clip",
    "Sélectionner une image":        "Select an image",
    "Choisir une image…":            "Choose an image…",
    "Parcourir":                     "Browse",

    # ── Tab video engines (DaVinci Edit — LatentSync) ────────────────────────────
    "Resynchroniser les lèvres":     "Resync lips",
    "Synchronisation labiale LatentSync — ⚠ réencode (qualité moindre) + audio sur piste séparée":
        "LatentSync lip sync — ⚠ re-encodes (lower quality) + audio on a separate track",
    # ── Modifier un clip : « Type de modification » (modèles de prompt) ─────────
    "Type de modification":          "Modification type",
    "✎ Insérer un modèle…":          "✎ Insert a template…",
    "Pixverse Swap · remplacer un visage (≤720p)": "Pixverse Swap · replace a face (≤720p)",
    "Pixverse Swap · remplacer un fond (≤720p)":   "Pixverse Swap · replace a background (≤720p)",
    "Moteur Pixverse Swap (visage) : remplace le visage du clip par l'image de référence SANS régénérer la scène. Ajoute le nouveau visage en « Image de référence ». (720p max · audio conservé.)":
        "Pixverse Swap engine (face): replaces the clip's face with the reference image WITHOUT regenerating the scene. Add the new face under « Reference image ». (720p max · audio preserved.)",
    "Moteur Pixverse Swap (fond) : remplace le fond du clip par l'image de référence SANS régénérer la scène. Ajoute le nouveau fond en « Image de référence ». (720p max · audio conservé.)":
        "Pixverse Swap engine (background): replaces the clip's background with the reference image WITHOUT regenerating the scene. Add the new background under « Reference image ». (720p max · audio preserved.)",
    "Mode face-swap (Pixverse Swap) : l'image de référence remplace le visage du clip SANS régénérer la scène. Ajoute le nouveau visage en « Image de référence ». (Seedance non utilisé · 720p max · audio conservé.)":
        "Face-swap mode (Pixverse Swap): the reference image replaces the clip's face WITHOUT regenerating the scene. Add the new face under « Reference image ». (Seedance not used · 720p max · audio preserved.)",
    "Mode remplacement de fond (Pixverse Swap) : l'image de référence remplace le fond du clip SANS régénérer la scène. Ajoute le nouveau fond en « Image de référence ». (Seedance non utilisé · 720p max · audio conservé.)":
        "Background-replace mode (Pixverse Swap): the reference image replaces the clip's background WITHOUT regenerating the scene. Add the new background under « Reference image ». (Seedance not used · 720p max · audio preserved.)",
    "Corriger un défaut précis (Retake)": "Fix a specific flaw (Retake)",
    "Insère un modèle de prompt (@Video1 = clip d'origine) — à compléter ensuite.":
        "Inserts a prompt template (@Video1 = original clip) — fill it in afterwards.",
    # « Modifier des clips » Live en mode LOT (2026-07-01)
    "Modifier des clips (Live)":    "Modify clips (Live)",
    "▸ Ajoutez des clips (fichiers ou Vidéothèque). Cochez ceux à régénérer.":
        "▸ Add clips (files or Video library). Check the ones to regenerate.",
    "▸ Prompt GLOBAL (même consigne pour tout le lot) ou PAR CLIP.":
        "▸ GLOBAL prompt (same instruction for the whole batch) or PER CLIP.",
    "▸ Le clip source sert de référence (@Video1) — Seedance en produit une nouvelle version.":
        "▸ The source clip is used as reference (@Video1) — Seedance produces a new version.",
    "Clips à modifier":             "Clips to modify",
    "Aucun clip — ajoutez-en ou importez la Vidéothèque.":
        "No clip — add some or import the Video library.",
    "Tout cocher":                  "Check all",
    "Générer l'audio (son natif)":  "Generate audio (native sound)",
    "Image de référence globale":   "Global reference image",
    "Image de référence de ce clip": "Reference image for this clip",
    "← Sélectionnez un clip dans la liste pour écrire son prompt.":
        "← Select a clip in the list to write its prompt.",
    "Prompt de CE clip… (FR accepté, traduit automatiquement)":
        "Prompt for THIS clip… (FR accepted, auto-translated)",
    "Prompt du clip :":             "Clip prompt:",
    "File terminée.":               "Queue finished.",
    "Cochez au moins un clip à modifier.": "Check at least one clip to modify.",
    # Sauvegarder / Ouvrir le conducteur (Live)
    "Sauvegarder le conducteur":    "Save the conductor",
    "Ouvrir un conducteur":         "Open a conductor",
    "Changer le décor (arrière-plan)": "Change the set (background)",
    "Changer un visage":             "Change a face",
    "Changer l'étalonnage (couleurs)": "Change the color grade",
    "Changer la tenue (vêtements)":  "Change the outfit (clothing)",
    "Insère un modèle de prompt (balises @Video1 = clip d'origine, @Image1 = image de référence) — à compléter ensuite.":
        "Inserts a prompt template (tags @Video1 = source clip, @Image1 = reference image) — fill it in afterwards.",

    # ── Tab Kling & PixVerse ─────────────────────────────────────────────────────
    "Kling v3 Pro I2V":              "Kling v3 Pro I2V",
    "Kling v3 Pro T2V":              "Kling v3 Pro T2V",
    "Prompt (en anglais)":           "Prompt (in English)",
    "Prompt négatif (en anglais)":   "Negative prompt (in English)",
    "Durée (secondes)":              "Duration (seconds)",
    "Générer avec l'audio":          "Generate with audio",
    "🎬  Générer":                   "🎬  Generate",
    "Résultat":                      "Result",
    "Ouvrir dans l'explorateur":     "Open in explorer",

    # ── Page Image & Son ─────────────────────────────────────────────────────────
    "Image & Son":                        "Camera & Sound",
    "Caméra":                             "Camera",
    "Sons":                               "Sound",
    "Optique":                            "Lens",
    "Son":                                "Sound",
    "Format":                             "Format",
    "Ratio":                              "Ratio",
    "FPS":                                "FPS",
    "ISO":                                "ISO",
    "Profondeur de champ":               "Depth of field",
    "Balance des blancs":                "White balance",
    "Choisis la caméra...":              "Choose a camera...",
    "Choisis le modèle...":              "Choose a model...",
    "Filtres/lumières globaux pour ce tournage": "Global filters/lighting for this shoot",

    # ── Page Style ────────────────────────────────────────────────────────────────
    "Style visuel":                  "Visual style",
    "Ambiance":                      "Mood",
    "Références":                    "References",
    "Palette de couleurs":           "Color palette",

    # ── Splash / Projets ─────────────────────────────────────────────────────────
    "Bienvenue dans PANDORA":        "Welcome to PANDORA",
    "Sélectionnez ou créez un projet": "Select or create a project",
    "Créer un nouveau projet":       "Create a new project",
    "Parcourir…":                    "Browse…",
    "Derniers projets":              "Recent projects",
    "Aucun projet récent.":          "No recent project.",
    "Ouvrir ce projet":              "Open this project",
    "Supprimer de la liste":         "Remove from list",

    # ── Topbar PandoraWindow ──────────────────────────────────────────────────────
    "Manuel d'utilisation":          "User manual",
    "Nous contacter":                "Contact us",
    "✦  Soutenir":                   "✦  Support",

    # ── Messages d'état / progression ─────────────────────────────────────────────
    "Connexion en cours…":           "Connecting…",
    "Connexion réussie":             "Connection successful",
    "Connexion échouée":             "Connection failed",
    "Génération terminée":           "Generation complete",
    "Erreur de génération":          "Generation error",
    "Fichier sauvegardé":            "File saved",
    "Importation réussie":           "Import successful",
    "Suppression réussie":           "Deletion successful",
    "Aucun élément":                 "No items",
    "En cours…":                     "In progress…",
    "Terminé !":                     "Done!",
    "Annulé":                        "Cancelled",
    "Traduction en cours…":          "Translating…",
    "Optimisation du prompt…":       "Optimizing prompt…",
    "Upload en cours…":              "Uploading…",

    # ── Storyboard — colonnes ──────────────────────────────────────────────────────
    "Séq":                           "Seq",
    "Mouvement":                     "Move",
    "Valeur":                        "Size",
    "Focal":                         "Focal",
    "Vitesse":                       "Speed",
    "Heure":                         "Time",
    "Axe":                           "Axis",
    "Durée":                         "Dur.",

    # ── Manuel d'utilisation sections ─────────────────────────────────────────────
    "Bienvenue":                     "Welcome",
    "Démarrage rapide":              "Quick start",
    "Génération vidéo":              "Video generation",
    "Portraits & Images":            "Portraits & Images",
    "Storyboard":                    "Storyboard",
    "Scénario":                      "Screenplay",
    "Doublage & Tarifs IA":          "Dubbing & AI Pricing",
    "DaVinci Resolve":               "DaVinci Resolve",
    "Tarifs":                        "Pricing",

    # ── Divers / HelpBlock ─────────────────────────────────────────────────────────
    "Aucun décor trouvé.":           "No location found.",
    "Aucun accessoire trouvé.":      "No prop found.",
    "Aucun véhicule trouvé.":        "No vehicle found.",
    "Aucun HMC trouvé.":             "No HMC found.",
    "Aucun personnage trouvé.":      "No character found.",
    "Aucun plan.":                   "No shot.",
    "Aucune version.":               "No version.",
    "Choisir un fichier":            "Choose a file",
    "Tous les fichiers":             "All files",
    "Images":                        "Images",
    "Vidéos":                        "Videos",
    "Fichiers audio":                "Audio files",
    "Sauvegarder sous":              "Save as",
    "Fermer la fenêtre":             "Close window",
    "Aide":                          "Help",
    "À propos":                      "About",
    "Version":                       "Version",
    "Licence":                       "License",

    # ── Splash "Pandora" ────────────────────────────────────────────────────────
    "Pré-production cinéma":         "Film pre-production",
    "Propulsé par Seedance 2.0":     "Powered by Seedance 2.0",

    # ── Dialog Galerie ────────────────────────────────────────────────────────────
    "Galerie":                       "Gallery",
    "Précédent":                     "Previous",
    "Suivant":                       "Next",
    "Télécharger":                   "Download",
    "Utiliser cette image":          "Use this image",

    # ── Tooltips fréquents ─────────────────────────────────────────────────────────
    "Undo":                          "Undo",
    "Redo":                          "Redo",
    "Copier le prompt":              "Copy prompt",
    "Voir l'image":                  "View image",
    "Supprimer l'image":             "Delete image",

    # ── Boutons avec icônes ────────────────────────────────────────────────────
    "🎨  Générer l'image":              "🎨  Generate image",
    "✓  Sauvegarder le décor":          "✓  Save location",
    "✓  Sauvegarder l'accessoire":      "✓  Save prop",
    "✓  Sauvegarder":                   "✓  Save",
    "✓  Confirmer":                     "✓  Confirm",
    "✓  Choisir cette image":           "✓  Choose this image",
    "↩  Recommencer":                   "↩  Retry",
    "✓  Utiliser cette image":          "✓  Use this image",
    "⎘  Copier":                        "⎘  Copy",
    "🗺  Sheet 4 vues":                  "🗺  4-view sheet",
    "✓  Sauvegarder le plan":           "✓  Save shot",
    "✓  Sauvegarder le HMC":            "✓  Save HMC",
    "✓  Sauvegarder le véhicule":       "✓  Save vehicle",
    "✓  Sauvegarder le personnage":     "✓  Save character",
    "🖼  Importer une photo":            "🖼  Import photo",
    "📁  Importer une image":            "📁  Import image",
    "🎨  Générer":                       "🎨  Generate",
    "✚ Assigner":                       "✚ Assign",

    # ── Section labels ────────────────────────────────────────────────────────
    "Nom du décor":                     "Location name",
    "Nom de l'accessoire":              "Prop name",
    "Nom de l'élément HMC":             "HMC item name",
    "Prompt pour Nano Banana":          "Nano Banana prompt",
    "Références visuelles":             "Visual references",
    "Claude analyse les images pour enrichir le prompt":
        "Claude analyzes images to enrich the prompt",
    "Style d'image":                    "Image style",
    "IDENTIFICATION":                   "IDENTIFICATION",
    "TECHNIQUE CAMÉRA":                 "CAMERA TECHNIQUE",
    "LIEU & TEMPS":                     "PLACE & TIME",
    "NOTES & PROMPT":                   "NOTES & PROMPT",
    "Nombre d'images à générer (1–4)":  "Number of images to generate (1–4)",
    # Studio Images / onglet Image IA — comparatif « plusieurs moteurs » (multi-sélection)
    "🧪  Générer avec plusieurs moteurs": "🧪  Generate with several engines",
    "Générer avec plusieurs moteurs":     "Generate with several engines",
    "Choisis PLUSIEURS moteurs, puis génère ×N images par moteur sélectionné, "
    "à la suite, avec le même prompt — pour comparer les rendus.\n"
    "Le nom du moteur est ajouté à la fin de chaque fichier.\n"
    "⚠ Chaque image est facturée séparément ; « Annuler » interrompt la file.":
        "Pick SEVERAL engines, then generate ×N images per selected engine, one after "
        "another, from the same prompt — to compare their output.\n"
        "The engine name is appended to the end of each file.\n"
        "⚠ Each image is billed separately; « Cancel » stops the queue.",
    # Studio Images / onglet Image IA — lot jusqu'à 10 images en file d'attente
    "Nombre d'images à générer (variations).\n"
    "Le lot part en file d'attente : les images sont générées une par une, "
    "l'aperçu affiche la progression, et « Annuler » interrompt le reste du lot.\n"
    "⚠ Chaque image du lot est facturée séparément par le moteur.":
        "Number of images to generate (variations).\n"
        "The batch is queued: images are generated one by one, the preview shows "
        "progress, and « Cancel » stops the rest of the batch.\n"
        "⚠ Each image in the batch is billed separately by the engine.",
    "Assigner à des personnages":       "Assign to characters",
    "Sélectionne les personnages":      "Select characters",
    "Personnages assignés":             "Assigned characters",
    "Aucun personnage assigné":         "No characters assigned",
    "Référence visuelle (optionnelle)": "Visual reference (optional)",

    # ── Combo items ───────────────────────────────────────────────────────────
    "Image unique":                     "Single image",
    "Sheet 4 vues (avant · arrière · gauche · droite)":
        "4-view sheet (front · back · left · right)",
    "Nano Banana 2  —  rapide  ·  $0.08":   "Nano Banana 2  —  fast  ·  $0.08",
    "Nano Banana Pro  —  qualité  ·  $0.15": "Nano Banana Pro  —  quality  ·  $0.15",
    "— Style du projet —":              "— Project style —",
    "— Aucun —":                        "— None —",
    "— Sélectionner —":                 "— Select —",

    # ── Status messages ───────────────────────────────────────────────────────
    "Mode mock : aucune image générée (clé fal.ai absente)":
        "Mock mode: no image generated (fal.ai key missing)",
    "Image ajoutée ✓":                  "Image added ✓",
    "Image importée ✓":                 "Image imported ✓",
    "Optimisation en cours…":           "Optimizing…",
    "Optimisation en cours...":         "Optimizing...",
    "Prompt optimisé ✓":                "Prompt optimized ✓",
    "Prompt enrichi ✓":                 "Prompt enriched ✓",
    "Suppression du fond en cours…":    "Removing background…",
    "Fond supprimé (mode mock)":        "Background removed (mock mode)",
    "Fond supprimé ✓":                  "Background removed ✓",
    "Génération en cours…":             "Generating…",
    "Analyse en cours…":                "Analyzing…",
    "Sauvegarde en cours…":             "Saving…",

    # ── Error / validation messages ───────────────────────────────────────────
    "Nom manquant":                     "Name missing",
    "Entre le nom du décor.":           "Enter the location name.",
    "Entre le nom de l'accessoire.":    "Enter the prop name.",
    "Entre le nom de l'élément HMC.":   "Enter the HMC item name.",
    "Entre le nom du véhicule.":        "Enter the vehicle name.",
    "Entre le nom du personnage.":      "Enter the character name.",
    "Génère ou importe une image d'abord.": "Generate or import an image first.",
    "Aucune image sélectionnée.":       "No image selected.",
    "Clé API manquante":                "Missing API key",
    "Configure ta clé fal.ai dans Paramètres.": "Configure your fal.ai key in Settings.",

    # ── Storyboard sync confirm dialog ───────────────────────────────────────────
    "Synchronisation — Confirmation":   "Sync — Confirmation",
    "Synchronisation — Storyboard":     "Sync — Storyboard",
    "Synchronisation du Storyboard":    "Storyboard Synchronization",
    "Continuer":                        "Continue",
    "Continuer →":                      "Continue →",
    "Appliquer la synchronisation":     "Apply synchronization",
    "Lancer la synchronisation":        "Run synchronization",
    "Réassigner les noms":              "Reassign names",
    "Réécrire les prompts":             "Rewrite prompts",
    "Re-synchroniser les décors":       "Re-sync locations",
    "Synchroniser le casting":          "Sync the cast",
    "Synchroniser les accessoires":     "Sync the props",
    "Synchroniser les véhicules":       "Sync the vehicles",
    "Met à jour les noms de personnages renommés et ré-assigne aux plans les "
    "personnages cités dans le titre ou le prompt.":
        "Updates renamed character names and reassigns to each shot the characters "
        "mentioned in its title or prompt.",
    "Met à jour les accessoires renommés et ré-assigne aux plans les accessoires "
    "cités dans le titre ou le prompt.":
        "Updates renamed props and reassigns to each shot the props mentioned in its "
        "title or prompt.",
    "Met à jour les véhicules renommés et ré-assigne aux plans les véhicules "
    "cités dans le titre ou le prompt.":
        "Updates renamed vehicles and reassigns to each shot the vehicles mentioned in "
        "its title or prompt.",
    "Réécrire le scénario depuis le storyboard": "Rewrite screenplay from storyboard",
    "Scénario":                         "Screenplay",
    "Scénario reconstruit depuis le storyboard": "Screenplay rebuilt from storyboard",
    "nouvelle version":                 "new version",
    "Réécriture du scénario…":          "Rewriting screenplay…",
    "Enregistrer le scénario":          "Save screenplay",
    "Réessayer":                        "Retry",
    "Identifier et générer les 7 vues de la pièce": "Identify and generate the 7 room views",
    "Chat Storyboard":                  "Storyboard Chat",
    # Panneaux latéraux : GAUCHE = « Guide » (pédagogie), DROITE = « IA » (actions projet).
    "IA":                               "AI",
    "Guide":                            "Guide",
    "GUIDE":                            "GUIDE",
    "Ouvrir / fermer le Guide (aide & pédagogie d'utilisation)":
        "Open / close the Guide (help & usage tutorial)",
    "Ouvrir / fermer l'IA (actions sur le projet)":
        "Open / close the AI (project actions)",
    "Guide hors-ligne — aide & pédagogie, sans IA":
        "Offline guide — help & tutorial, no AI",
    "Discuter avec l'IA au sujet du logiciel (utilise des crédits Anthropic)":
        "Chat with the AI about the software (uses Anthropic credits)",
    "Vous êtes désormais en discussion avec l'IA au sujet du logiciel.\n\n"
    "Vous pouvez poser des questions pour la compréhension du logiciel.":
        "You are now chatting with the AI about the software.\n\n"
        "You can ask questions to understand how the program works.",
    "Discuter du storyboard avec l'IA…": "Chat about the storyboard with the AI…",
    # ── Libellés couleur + plans récurrents (Storyboard) ──────────────────────
    "Libellé couleur":                  "Colour label",
    "Aucun libellé":                    "No label",
    "Plan récurrent":                   "Recurring shot",
    "Pas récurrent":                    "Not recurring",
    "Plans récurrents":                 "Recurring shots",
    "Analyse…":                         "Analysing…",
    "Groupes :":                        "Groups:",
    "Sélectionner tous les plans de ce groupe": "Select all shots in this group",
    "{n} groupe(s) de plans récurrents identifié(s) et colorés.":
        "{n} recurring-shot group(s) identified and coloured.",
    "Aucun groupe de plans récurrents détecté dans ce storyboard.":
        "No recurring-shot group detected in this storyboard.",
    "Rouge": "Red", "Ambre": "Amber", "Vert": "Green", "Cyan": "Cyan",
    "Bleu": "Blue", "Violet": "Purple", "Rose": "Pink", "Olive": "Olive",
    # ── Variations d'une pièce (décors) ───────────────────────────────────────
    "Variations":                       "Variations",
    "Créer des variations de la pièce": "Create room variations",
    "Créer des variations de TOUTE la pièce (toutes les vues), avec un prompt éditable":
        "Create variations of the WHOLE room (all views), with an editable prompt",
    "Régénère EN BLOC toutes les vues de la pièce":
        "Regenerates ALL the room's views at once",
    "L'ancienne image de chaque vue est conservée en variante.":
        "Each view's previous image is kept as a variant.",
    "Prompt (éditable) :":              "Prompt (editable):",
    "Générer les variations":           "Generate variations",
    "Génération des variations…":       "Generating variations…",
    "{n} vue(s) régénérée(s) en variations.": "{n} view(s) regenerated as variations.",
    "Aucune vue régénérée (mode mock sans clé fal.ai, ou échec).":
        "No view regenerated (mock mode without a fal.ai key, or failure).",
    "Écris un prompt.":                 "Write a prompt.",
    "Envoyer":                          "Send",
    "Le chat IA est désactivé.":        "The AI chat is disabled.",
    "▶  Paramètres avancés — moteur IA par tâche": "▶  Advanced — AI engine per task",
    "▼  Paramètres avancés — moteur IA par tâche": "▼  Advanced — AI engine per task",
    "Par défaut":                       "Default",
    "Amélioration des prompts":         "Prompt enhancement",
    "Chat du Storyboard":               "Storyboard chat",
    "Assistant / guide complet":        "Assistant / full guide",
    "Génération du storyboard":         "Storyboard generation",
    "Scénario (mise en page, arrangement)": "Screenplay (formatting, arrangement)",
    "Extraction d'éléments (personnages, décors…)": "Element extraction (characters, locations…)",
    "Synchronisation du storyboard":    "Storyboard synchronization",
    "Traduction des prompts (FR → EN/ZH)": "Prompt translation (FR → EN/ZH)",
    "Prompt final (storyboard → moteur)": "Final prompt (storyboard → engine)",
    "Éléments injectés":                  "Injected elements",
    "Prompt vidéo Seedance (prose anglaise)": "Seedance video prompt (English prose)",
    "Direction artistique des éléments": "Element art direction",
    "Analyse visuelle":                 "Visual analysis",
    "Anthropic optimisé par tâche":     "Anthropic optimized per task",
    "ChatGPT optimisé par tâche":       "ChatGPT optimized per task",
    "Actualiser les modèles accessibles": "Refresh accessible models",
    "Recherche des modèles accessibles…": "Searching accessible models…",
    "✓  Tester API GPT-5.5":            "✓  Test GPT-5.5 API",
    "✓  Tester API OpenAI":             "✓  Test OpenAI API",
    "✓  Tester le fournisseur":         "✓  Test provider",
    "✓  Tester API fal.ai":             "✓  Test fal.ai API",
    "✓  Tester API Anthropic":          "✓  Test Anthropic API",
    "◐  Sombre":                        "◐  Dark",
    "◑  Clair":                         "◑  Light",
    "ℹ  Comment obtenir les clés API":  "ℹ  How to get API keys",
    "Clé OpenAI (GPT-5.5) :":           "OpenAI key (GPT-5.5):",
    "Clé OpenAI (GPT-5.6 / GPT-5.5) :": "OpenAI key (GPT-5.6 / GPT-5.5):",
    "Clé fournisseur personnalisé :":   "Custom provider key:",
    "Personnalisé (URL · modèle) :":     "Custom (URL · model):",
    "✓  Tester API Mistral":            "✓  Test Mistral API",
    "✓  Tester API Kimi":               "✓  Test Kimi API",
    "⇗  Obtenir une clé OpenAI":        "⇗  Get an OpenAI key",
    "⇗  Obtenir une clé Mistral":       "⇗  Get a Mistral key",
    "⇗  Obtenir une clé Kimi":          "⇗  Get a Kimi key",
    "OpenAI — GPT-5.5  (assistant texte, par moteur ou par tâche)":
        "OpenAI — GPT-5.5  (text assistant, per engine or per task)",
    "OpenAI — GPT-5.6 / GPT-5.5  (assistant, par profil ou par tâche)":
        "OpenAI — GPT-5.6 / GPT-5.5  (assistant, per profile or per task)",
    "Fournisseur personnalisé  (API OpenAI-compatible ou serveur local)":
        "Custom provider  (OpenAI-compatible API or local server)",
    "Mistral  (assistant texte, expérimental)":
        "Mistral  (text assistant, experimental)",
    "Kimi K2.7 (Moonshot)  (assistant texte — API ou local, expérimental)":
        "Kimi K2.7 (Moonshot)  (text assistant — API or local, experimental)",
    "Kimi K2.7 (Moonshot) — API ou local (expérimental)":
        "Kimi K2.7 (Moonshot) — API or local (experimental)",
    "URL Kimi (défaut : https://api.moonshot.ai/v1 — ou serveur local /v1)":
        "Kimi URL (default: https://api.moonshot.ai/v1 — or local server /v1)",
    "Modèle Kimi (défaut : kimi-k2.7-code)":
        "Kimi model (default: kimi-k2.7-code)",
    # ── Mise en scène / Plan de feu : échelle réelle du plan (2026-07-02) ─────
    "Échelle du plan (largeur en mètres)…":  "Plan scale (width in meters)…",
    "Échelle du plan":                        "Plan scale",
    "Largeur réelle du décor sur le plan (mètres) :":
        "Real width of the set on the plan (meters):",
    # ── Draw-to-Video : timeline de monteur (2026-07-02) ──────────────────────
    "Timeline : cliquer = sauter, glisser = naviguer":
        "Timeline: click to jump, drag to scrub",
    "Flèches : ±1 image · Maj+flèches : ±1 s · molette : ±1 image":
        "Arrows: ±1 frame · Shift+arrows: ±1 s · wheel: ±1 frame",
    "Aperçu du trait":                  "Stroke preview",
    "Taille":                           "Size",
    # ── GLM 4.7 (Zhipu) — moteur texte API ou local (2026-07-02) ──────────────
    "✓  Tester API GLM":                "✓  Test GLM API",
    "⇗  Obtenir une clé GLM":           "⇗  Get a GLM key",
    "GLM 4.7 (Zhipu)  (assistant texte — API ou local, expérimental)":
        "GLM 4.7 (Zhipu)  (text assistant — API or local, experimental)",
    "GLM 4.7 (Zhipu) — API ou local (expérimental)":
        "GLM 4.7 (Zhipu) — API or local (experimental)",
    "GLM 4.7 (Zhipu) — API ou local":   "GLM 4.7 (Zhipu) — API or local",
    "URL GLM (défaut : https://open.bigmodel.cn/api/paas/v4 — ou serveur local /v1)":
        "GLM URL (default: https://open.bigmodel.cn/api/paas/v4 — or local server /v1)",
    "Modèle GLM (défaut : glm-4.7)":    "GLM model (default: glm-4.7)",
    "Clé API GLM  (vide si serveur local)":
        "GLM API key  (empty if local server)",
    "PANDORA optimisé — idéal par tâche (défaut)":
        "PANDORA optimized — ideal per task (default)",
    # Libellés des Paramètres Live (parité EN — Kimi n'y avait jamais été ajouté)
    "Clé GLM (Zhipu) :":                "GLM key (Zhipu):",
    "GLM (URL · modèle) :":             "GLM (URL · model):",
    "Clé Kimi (Moonshot) :":            "Kimi key (Moonshot):",
    "Kimi (URL · modèle) :":            "Kimi (URL · model):",
    "sk-••••••••••••  (vide si serveur local)":
        "sk-••••••••••••  (empty if local server)",
    "Obligatoire":                      "Required",
    "Facultatif":                       "Optional",
    "▶  Clés API facultatives  (PiAPI, OpenAI, Mistral…)":
        "▶  Optional API keys  (PiAPI, OpenAI, Mistral…)",
    "▼  Clés API facultatives  (PiAPI, OpenAI, Mistral…)":
        "▼  Optional API keys  (PiAPI, OpenAI, Mistral…)",
    "PiAPI — Seedance 2.0 low cost  (distributeur vidéo, voir avancés)":
        "PiAPI — Seedance 2.0 low cost  (video distributor, see advanced)",
    "La clé PiAPI se renseigne dans « Clés API facultatives » ci-dessous.":
        "The PiAPI key goes in \"Optional API keys\" below.",
    "La clé PiAPI se renseigne dans « Clés API facultatives » ci-dessus.":
        "The PiAPI key goes in \"Optional API keys\" above.",
    "Clé PiAPI (distributeur) :":                "PiAPI key (distributor):",
    "Non requises pour faire fonctionner PANDORA — distributeur vidéo low cost (PiAPI) ou moteurs d'assistant texte (global ou par tâche).":
        "Not required to run PANDORA — low-cost video distributor (PiAPI) or text assistant engines (global or per task).",
    "Choix personnalisé — un moteur par tâche":
        "Custom — one engine per task",
    "PANDORA optimisé — moteur conseillé par tâche":
        "PANDORA optimized — recommended engine per task",
    "✓  Sauvegarde automatique — chaque modification est enregistrée.":
        "✓  Auto-save — every change is saved.",
    "✓  Enregistré automatiquement.":   "✓  Saved automatically.",
    "Tout est synchronisé":             "Everything is in sync",
    "Chargement du casting…":           "Loading cast…",
    "Sauvegarde…":                      "Saving…",

    # ── Dialog titles ─────────────────────────────────────────────────────────
    "Aperçu du décor":                  "Location preview",
    "Aperçu du personnage":             "Character preview",
    "Aperçu du HMC":                    "HMC preview",
    "Aperçu du véhicule":               "Vehicle preview",
    "Aperçu de l'accessoire":           "Prop preview",
    "Images de référence":              "Reference images",
    "Nouveau plan":                     "New shot",
    "Générer une variation":            "Generate a variation",
    "Générer à nouveau":                "Generate again",
    "Générer avec HMC":                 "Generate with HMC",
    "Choisir un portrait":              "Choose a portrait",
    "Choisir une image":                "Choose an image",
    "Comment obtenir les clés API":     "How to get API keys",
    "Guide de connexion DaVinci":       "DaVinci connection guide",
    "Manuel d'utilisation PANDORA":     "PANDORA user manual",
    "Soutenir le projet":               "Support the project",

    # ── Long strings ─────────────────────────────────────────────────────────
    "Mode mock — aucune image réelle générée\n(configure ta clé fal.ai dans Paramètres)":
        "Mock mode — no real image generated\n(configure your fal.ai key in Settings)",
    "Aucune image\ngénérée":            "No image\ngenerated",
    "Aucune image générée pour ce personnage.\nLance une génération depuis le dialogue d'édition.":
        "No image generated for this character.\nStart a generation from the edit dialog.",
    "Aucun personnage créé.\nCrée des personnages dans l'onglet Castings d'abord.":
        "No characters created.\nCreate characters in the Cast tab first.",
    "Les modifications sont bidirectionnelles : la fiche personnage sera mise à jour automatiquement.":
        "Changes are bidirectional: the character card will be updated automatically.",

    # ── Contact dialog ────────────────────────────────────────────────────────
    "Signaler un bug — objet : Bug":    "Report a bug — subject: Bug",
    "Décrivez le problème et les étapes pour le reproduire.":
        "Describe the issue and the steps to reproduce it.",
    "Demande de fonctionnalité — objet : Feature":
        "Feature request — subject: Feature",
    "Nous contacter":                   "Contact us",

    # ── Envoi direct avis/bugs (Supabase) — fenêtre Nous contacter ────────────
    "💬  Donner votre avis / Signaler un bug":
        "💬  Share feedback / Report a bug",
    "Envoyé directement à 22eme ARKANE — aucune boîte mail requise.":
        "Sent directly to 22eme ARKANE — no email account needed.",
    "💬  Avis / suggestion":            "💬  Feedback / suggestion",
    "🐛  Bug":                          "🐛  Bug",
    "Votre e-mail (optionnel, pour une réponse)":
        "Your email (optional, for a reply)",
    "Décrivez votre avis ou le problème rencontré (étapes pour le reproduire)…":
        "Describe your feedback or the issue you hit (steps to reproduce)…",
    "✉  Envoyer":                       "✉  Send",
    "Écrivez d'abord votre message.":   "Write your message first.",
    "Envoi en cours…":                  "Sending…",
    "Envoyé — merci pour votre retour ! ✓":
        "Sent — thank you for your feedback! ✓",

    # ── Api help dialog ───────────────────────────────────────────────────────

    # ── DaVinci help dialog ───────────────────────────────────────────────────
    "Connexion DaVinci Resolve":        "DaVinci Resolve Connection",
    "DaVinci Resolve — Studio requis":  "DaVinci Resolve — Studio required",
    "Intégration DaVinci Resolve":      "DaVinci Resolve Integration",

    # ── Dialogs aperçu / preview ──────────────────────────────────────────────
    "Image précédente":                 "Previous image",
    "Image suivante":                   "Next image",
    "Supprimer de la liste":            "Remove from list",
    "Définir comme portrait actif":     "Set as active portrait",
    "Portrait actif":                   "Active portrait",

    # ── Arrangement session ───────────────────────────────────────────────────
    "Session d'arrangement":            "Arrangement session",
    "Appliquer les modifications":      "Apply changes",
    "Ignorer":                          "Ignore",
    "Déplacer":                         "Move",
    "Couper en deux":                   "Split in two",
    "Fusionner avec le suivant":        "Merge with next",

    # ── User manual ───────────────────────────────────────────────────────────
    "Table des matières":               "Table of contents",
    "Introduction":                     "Introduction",
    "Premiers pas":                     "Getting started",

    # ── Funding dialog ────────────────────────────────────────────────────────
    "Financer le plugin":               "Fund the plugin",
    "Soutenir PANDORA":                 "Support PANDORA",
    "Payer par carte":                  "Pay by card",
    "Payer en crypto":                  "Pay in crypto",
    "Retour":                           "Back",
    "← Retour":                         "← Back",
    "Merci pour votre soutien. ◈ 22eme ARKANE": "Thank you for your support. ◈ 22eme ARKANE",
    "✓  Copié !":                       "✓  Copied!",

    # ── Contact dialog (manquants) ─────────────────────────────────────────────
    "Partagez vos retours, idées de fonctionnalités ou impressions.":
        "Share your feedback, feature ideas or impressions.",

    # ── Page Paramètres — en-têtes majuscules ──────────────────────────────────
    "CLÉS API":                         "API KEYS",
    "CONNEXION DAVINCI RESOLVE":        "DAVINCI RESOLVE CONNECTION",

    # ── Page Image & Son ──────────────────────────────────────────────────────
    "CORPS DE CAMÉRA":                  "CAMERA BODY",
    "OPTIQUES":                         "LENSES",
    "FILTRES":                          "FILTERS",
    "MICROPHONE":                       "MICROPHONE",
    "— Choisir la marque —":            "— Choose brand —",
    "— Choisir le modèle —":            "— Choose model —",
    "— Choisir la série —":             "— Choose series —",
    "— Choisir la catégorie —":         "— Choose category —",
    "Série":                            "Series",
    "Suffixe Seedance généré :":        "Generated Seedance suffix:",
    "Sauvegardé ✓":                     "Saved ✓",
    "Sélectionnez un ou plusieurs filtres utilisés sur ce tournage.":
        "Select one or more filters used for this shoot.",
    "Choisissez le microphone principal utilisé pour ce tournage.":
        "Choose the main microphone for this shoot.",
    "▶  FILTRES":                       "▶  FILTERS",
    "▼  FILTRES":                       "▼  FILTERS",
    "Image & Son — Préférences caméra et optique":
        "Camera & Sound — Camera and lens preferences",

    # ── Dialogue plan storyboard (manquants) ──────────────────────────────────
    "Séq.":                             "Seq.",
    "Nom de séquence":                  "Sequence name",
    "Description de l'action":         "Action description",
    "Acteurs / Personnages":            "Actors / Characters",
    "Durée du plan":                    "Shot duration",
    "Prompt Seedance 2.0":              "Seedance 2.0 Prompt",
    "IN — dans le cadre":               "IN — in the shot",
    "OUT — hors-champ":                 "OUT — off screen",
    "Micro — on entend":                "Mic — we hear",
    "Dist. sujet":                      "Subj. dist.",
    "Amélioration en cours…":           "Enhancing…",
    "Description améliorée ✓":         "Description improved ✓",
    "Écris une description avant d'améliorer.": "Write a description first.",
    "Écris un prompt avant d'améliorer.":       "Write a prompt first.",
    "— Aucun décor —":                  "— No location —",
    "Aucun accessoire":                 "No props",
    "Aucun personnage":                 "No characters",

    # ── Dialogue personnage (manquants) ──────────────────────────────────────
    "Nom du personnage":                "Character name",
    "Rôle":                            "Role",
    "Style de génération :":           "Generation style:",
    "Style d'image :":                  "Image style:",

    # ── Lot 15 — fenêtre Tout Générer (confirmation) ──
    '⚡  Génération complète du projet': '⚡  Full project generation',
    "Vous êtes sur le point de lancer la génération complète :\n\n  ☁  Extraction depuis le scénario (Claude IA)\n       personnages · décors · accessoires · HMC · véhicules · storyboard\n\n  ◉  Génération d'images (Nano Banana)\n       1 image par personnage · 1 image par décor · 1 image par accessoire\n       1 image par élément HMC · 1 image par véhicule\n\n  ◈  Génération des Moods storyboard (Flux IA)\n       1 aperçu par plan storyboard": 'You are about to launch the full generation:\n\n  ☁  Extraction from the screenplay (Claude AI)\n       characters · sets · props · HMC · vehicles · storyboard\n\n  ◉  Image generation (Nano Banana)\n       1 image per character · 1 image per set · 1 image per prop\n       1 image per HMC item · 1 image per vehicle\n\n  ◈  Storyboard Mood generation (Flux AI)\n       1 preview per storyboard shot',
    'Éléments actuels :': 'Current elements:',
    'personnages': 'characters',
    'accessoires': 'props',
    'Plans storyboard :': 'Storyboard shots:',
    'Estimation (éléments actuels) :': 'Estimate (current elements):',
    "L'extraction peut créer plus d'éléments — le coût final sera plus élevé.": 'Extraction may create more elements — the final cost will be higher.',
    'Estimation (sans données actuelles) :\n  • Images Nano Banana : ~$0.039/image (standard) — $0.15/image (Pro)\n  • Moods Flux IA : ~$0.06/image\n  • Extraction Claude IA : < $0.05': 'Estimate (no current data):\n  • Nano Banana images: ~$0.039/image (standard) — $0.15/image (Pro)\n  • Flux AI Moods: ~$0.06/image\n  • Claude AI extraction: < $0.05',
    '⚠  Les tarifs sont indicatifs et peuvent varier.\nConsultez fal.ai pour vérifier les prix actuels avant de lancer.': '⚠  Prices are indicative and may vary.\nCheck fal.ai for current prices before launching.',
    "💡  La méthode la moins coûteuse\n\nIdentifiez vos éléments manuellement et créez-les un à un dans les onglets dédiés : Castings pour les personnages, Décors, Accessoires, HMC, Véhicules. Vous gardez ainsi la main sur chaque génération d'image et ne payez que ce que vous validez.\n\n« Tout générer » est pratique pour un premier jet rapide, mais chaque image générée automatiquement est facturée — le coût peut rapidement devenir élevé si le scénario contient de nombreux éléments.": '💡  The least expensive method\n\nIdentify your elements manually and create them one by one in the dedicated tabs: Castings for characters, Sets, Props, HMC, Vehicles. This way you keep control over each image generation and only pay for what you validate.\n\n« Generate all » is handy for a quick first draft, but each automatically generated image is billed — the cost can quickly become high if the screenplay contains many elements.',
    "⚠  ATTENTION — SUPPRESSION PRÉALABLE\n\nAvant de régénérer, cette opération va d'abord supprimer\nTOUS les personnages, décors, accessoires, HMC, véhicules\net plans storyboard existants.\n\nCette action est irréversible. Partez d'un scénario finalisé.": '⚠  WARNING — PRIOR DELETION\n\nBefore regenerating, this operation will first delete\nALL existing characters, sets, props, HMC, vehicles\nand storyboard shots.\n\nThis action is irreversible. Start from a finalized screenplay.',
    '⚡  Lancer la génération complète': '⚡  Launch full generation',

    # ── Lot 16 — Analyse références visuelles + plans importés ──
    "Analyser avec Claude": "Analyze with Claude",
    "Décrypte les images pour enrichir le scénario": "Decodes the images to enrich the screenplay",
    "Analyse en cours via Claude…": "Analysis in progress via Claude…",
    "Références visuelles — Analyse Claude": "Visual references — Claude Analysis",
    "◎  Analyse des références visuelles": "◎  Visual references analysis",
    "◎  Enrichir le scénario": "◎  Enrich the screenplay",
    "image(s) analysée(s)": "image(s) analyzed",
    "plans importés dans le Storyboard ✓": "shots imported into the Storyboard ✓",
    "plans importés ✓": "shots imported ✓",

    # ── Références visuelles Live — persistance, bibliothèque, chat DA ──
    "Analyse des références disponible ✓": "Reference analysis available ✓",
    "Discuter de la direction artistique avec": "Discuss the art direction with",
    "Envoyer": "Send",
    "Vous": "You",
    "↻  Relancer l'analyse": "↻  Re-run analysis",
    "Refait l'analyse complète des images (une requête par image).":
        "Re-runs the full image analysis (one request per image).",
    "Aucune image dans la section Références visuelles.":
        "No image in the Visual references section.",
    "Relancer l'analyse": "Re-run analysis",
    "Relancer l'analyse complète ?": "Re-run the full analysis?",
    "requête(s) IA": "AI request(s)",
    "💾  Sauvegarder": "💾  Save",
    "Sauvegarde cette analyse dans la bibliothèque globale\npour la réutiliser dans d'autres projets.":
        "Saves this analysis to the global library\nto reuse it in other projects.",
    "Sauvegarder l'analyse": "Save analysis",
    "Nom de l'analyse :": "Analysis name:",
    "Analyse sans titre": "Untitled analysis",
    "Analyse sauvegardée dans la bibliothèque ✓": "Analysis saved to the library ✓",
    "📂  Bibliothèque": "📂  Library",
    "Charge une analyse sauvegardée — mêmes références visuelles,\nmême direction artistique, sans refaire l'analyse.":
        "Loads a saved analysis — same visual references,\nsame art direction, without re-running the analysis.",
    "Analyse chargée": "Analysis loaded",
    "Charger une analyse": "Load an analysis",
    "Recharge une analyse sauvegardée — réutilisable entre projets":
        "Reloads a saved analysis — reusable across projects",
    "Supprimer une analyse": "Delete an analysis",
    "Aucune analyse sauvegardée": "No saved analysis",
    "Analyse supprimée de la bibliothèque.": "Analysis deleted from the library.",

    # ── Bibliothèque d'images globale (Cinéma + Live) ──
    "Bibliothèque d'images": "Image library",
    "📚  Bibliothèque d'images": "📚  Image library",
    "Partagée entre tous les projets — Cinéma et Live":
        "Shared across all projects — Cinema and Live",
    "Nouvelle collection": "New collection",
    "Renommer la collection": "Rename collection",
    "Supprimer la collection": "Delete collection",
    "Nom de la collection :": "Collection name:",
    "Crée une collection (✚) puis ajoute-lui des images.":
        "Create a collection (✚) then add images to it.",
    "⬆  Ajouter des images": "⬆  Add images",
    "Copie des images du disque dans cette collection\n(la bibliothèque garde sa propre copie).":
        "Copies images from disk into this collection\n(the library keeps its own copy).",
    "Retirer de la collection": "Remove from collection",
    "💻  Parcourir le disque…": "💻  Browse disk…",
    "Choisir des fichiers hors bibliothèque —\nPANDORA proposera de les ranger dans une collection.":
        "Pick files outside the library —\nPANDORA will offer to file them into a collection.",
    "✓  Utiliser la sélection": "✓  Use selection",
    "Utiliser la sélection": "Use selection",
    "Supprimer cette collection et ses images ?":
        "Delete this collection and its images?",
    "les copies de la bibliothèque seront effacées.":
        "the library copies will be erased.",
    "Ajouter des images à la collection": "Add images to the collection",
    "Choisir des images sur le disque": "Pick images from disk",
    "Ajouter aussi ces images à la collection courante ?":
        "Also add these images to the current collection?",
    "⬆  Importer une image": "⬆  Import an image",
    "Utiliser une image à toi comme mood — choisie dans la\nbibliothèque ou sur le disque (copiée dans le plan).":
        "Use one of your own images as the mood — picked from the\nlibrary or from disk (copied into the shot).",
    "Image(s) importée(s) — clique « Activer » pour en faire le mood du plan.":
        "Image(s) imported — click « Activate » to make it the shot's mood.",
    "◎  Mood inspiré d'une image": "◎  Mood inspired by an image",
    "Choisis une image d'inspiration (bibliothèque ou disque) :\nson univers — palette, lumière, matières, style — est transposé\nsur la façade (mapping) ou réinterprété pour le plan.\nL'image n'est jamais collée telle quelle.":
        "Pick an inspiration image (library or disk):\nits universe — palette, light, materials, style — is transposed\nonto the facade (mapping) or reinterpreted for the shot.\nThe image is never pasted as-is.",
    "Mood inspiré de l'image…": "Mood inspired by the image…",
    "Envoi de la façade et de l'inspiration à fal.ai…":
        "Sending facade and inspiration to fal.ai…",
    "Mood inspiré sur la façade (Kontext multi)…":
        "Inspired mood on the facade (Kontext multi)…",
    "Envoi de l'image d'inspiration à fal.ai…":
        "Sending inspiration image to fal.ai…",
    "Mood inspiré de l'image (Kontext)…":
        "Mood inspired by the image (Kontext)…",
    "Co-écrire l'arrangement avec": "Co-write the arrangement with",
    "plan(s) → colonnes Musique/BPM remplies": "shot(s) → Music/BPM columns filled",
    "Aucun plan — génère le découpage depuis le Conducteur.":
        "No shot — generate the breakdown from the Rundown.",
    "Charge les plans en file d'attente — la sélection du Conducteur\nsi tu en as une (Ctrl+clic = multi), sinon toute la séquence.":
        "Loads shots into the queue — the Rundown selection\nif you have one (Ctrl+click = multi), otherwise the whole sequence.",
    "RENDU": "OUTPUT",
    "Assembler la bande-son (durée exacte)":
        "Assemble the soundtrack (exact duration)",
    "À la fin de la file : une seule piste CALÉE sur la vidéo — chaque plan garde sa durée exacte, micro-fondus aux jonctions (pas de coupes nettes, pas de décalage).":
        "When the queue ends: one single track ALIGNED with the video — every shot keeps its exact duration, micro-fades at junctions (no hard cuts, no drift).",
    "prompt son chargé ✓": "sound prompt loaded ✓",
    "⚠ pas de prompt son sur ce plan (champ 🔊 Son)":
        "⚠ no sound prompt on this shot (🔊 Sound field)",

    # ── Lot 17 — co-écriture (accueil), génération en série, divers ──
    "J'ai analysé votre scénario et rédigé des suggestions détaillées (visibles dans l'onglet « Analyse initiale »).\n\nDites-moi ce que vous souhaitez modifier, affiner ou conserver — je produirai alors une version remaniée de votre scénario en direct. Nous pouvons itérer autant de fois que nécessaire.": "I've analyzed your screenplay and written detailed suggestions (visible in the « Initial analysis » tab).\n\nTell me what you'd like to change, refine or keep — I'll then produce a reworked version of your screenplay live. We can iterate as many times as needed.",
    "J'ai analysé votre conducteur et rédigé des suggestions détaillées (visibles dans l'onglet « Analyse initiale »).\n\nDites-moi ce que vous souhaitez modifier, affiner ou conserver — je produirai alors une version remaniée de votre conducteur en direct. Nous pouvons itérer autant de fois que nécessaire.": "I've analyzed your rundown and written detailed suggestions (visible in the « Initial analysis » tab).\n\nTell me what you'd like to change, refine or keep — I'll then produce a reworked version of your rundown live. We can iterate as many times as needed.",
    "🎵 J'ai aussi l'analyse musicale de votre set (durée, BPM, courbe d'énergie et temps forts de chaque morceau) : demandez-moi directement de caler le conducteur dessus.": "🎵 I also have the musical analysis of your set (duration, BPM, energy curve and peaks of each track): just ask me to sync the rundown to it.",
    "dernière frame du plan précédent": "last frame of the previous shot",
    "⚓ Image de départ : le Mood du plan": "⚓ Start image: the shot's Mood",
    "⚓ Départ : dernière frame du plan précédent  →  Arrivée : Mood de ce plan":
        "⚓ Start: previous shot's last frame  →  End: this shot's Mood",
    "⚓ Départ : le Mood de ce plan": "⚓ Start: this shot's Mood",
    "  (aucune frame rendue au plan précédent)": "  (no rendered frame on the previous shot)",
    "⚓ Départ : la dernière frame du plan précédent":
        "⚓ Start: the previous shot's last frame",
    "   (le Mood est prioritaire sur le raccord automatique — décochez-le pour repartir de la frame précédente)":
        "   (the Mood takes priority over the automatic match cut — uncheck it to start from the previous frame)",
    "⚠ « Utiliser les images du Mood » est coché mais ce plan n'a aucun Mood — génère-le d'abord":
        "⚠ « Use the Mood images » is checked but this shot has no Mood — generate one first",
    "🔒 Verrou façade ajouté à l'envoi : appareil figé, aucun zoom, proportions du bâtiment identiques à chaque image":
        "🔒 Facade lock added on send: static camera, no zoom, building proportions identical in every frame",
    "Définition": "Resolution",
    "Format": "Aspect ratio",
    "Automatique": "Automatic",
    "Variations": "Variations",
    "✕  Annuler": "✕  Cancel",
    "Arrête la génération en cours. Les variations déjà obtenues sont conservées.":
        "Stops the running generation. Variations already produced are kept.",
    "Génération annulée.": "Generation cancelled.",
    "Ce prompt est votre document de travail : gardez ces blocs, ils structurent le plan. À chaque envoi, PANDORA le réécrit pour le moteur choisi — en anglais, en texte continu, sans les étiquettes — selon la grammaire propre à la vidéo ou à l'image.":
        "This prompt is your working document: keep these blocks, they give the shot its structure. On every send, PANDORA rewrites it for the chosen engine — in English, as continuous text, without the labels — following the grammar specific to video or to image.",
    "composition du prompt…": "composing the prompt…",
    "composition du prompt par l'IA…": "AI is composing the prompt…",
    "Image active du plan": "Active image of the shot",
    "Recalage de durée (ffmpeg)": "Duration conform (ffmpeg)",
    "Retime léger après l'export : le clip dure EXACTEMENT la durée du "
    "plan (calage musical) · Décoché → le clip est livré brut":
        "Light retime after export: the clip lasts EXACTLY the shot "
        "duration (music sync) · Unchecked → the clip is delivered as is",
    "prompt retouché à la main": "prompt edited by hand",
    "♻ déjà composé": "♻ already composed",
    "✓ composé pour ce moteur": "✓ composed for this engine",
    "variations": "variations",
    "✦  Générer": "✦  Generate",
    "Nombre de variations à générer d'affilée. Chaque variation est une génération facturée.":
        "Number of variations to generate in a row. Each variation is a billed generation.",
    "Nombre de moods generes par plan. Chaque variation est facturee.":
        "Number of moods generated per shot. Each variation is billed.",
    "⚓ Image de départ : la dernière frame du plan précédent":
        "⚓ Start image: the last frame of the previous shot",
    # Refus de rognage façade — message diagnostique (2026-07-26).
    "Impossible de tirer un masque de la façade de référence.":
        "Could not derive a mask from the reference facade.",
    "l'image est illisible.": "the image cannot be read.",
    "presque tout le cadre est éclairé — il n'y a pas de fond noir autour du bâtiment, c'est encore une photo avec son décor.":
        "almost the whole frame is lit — there is no black background around the "
        "building, this is still a photo with its surroundings.",
    "presque rien ne ressort du fond — l'image est trop sombre pour qu'une silhouette s'en détache.":
        "almost nothing stands out — the image is too dark for a silhouette to emerge.",
    "Mesuré : {pct} % du cadre éclairé (il en faut entre {lo} et {hi} %).":
        "Measured: {pct} % of the frame lit (it must be between {lo} and {hi} %).",
    "Conducteur → « Ajouter des références » → Référence bâtiment → bouton « ◐ Isoler (fond noir) ».":
        "Rundown → « Add references » → Building reference → « ◐ Isolate (black "
        "background) » button.",
    # Composition du prompt final Live (parité Cinéma, 2026-07-26).
    "⟳  Composition du prompt final par": "⟳  Composing the final prompt with",
    "⟳  composition du prompt final…": "⟳  composing the final prompt…",
    "l'IA": "the AI",
    "✓ Prose composée et vérifiée (structure de barre conservée)":
        "✓ Prose composed and verified (bar structure preserved)",
    "⚠ Composition refusée": "⚠ Composition rejected",
    "repli sur l'assemblage déterministe": "fell back to deterministic assembly",
    "raison inconnue": "reason unknown",
    "♻ Déjà composé pour ce plan — aucun crédit consommé":
        "♻ Already composed for this shot — no credits used",
    "⚠ Le moteur ou le mode a changé depuis l'assemblage":
        "⚠ Engine or mode changed since assembly",
    "⚠ Prompt final indisponible — l'encart garde le prompt de travail":
        "⚠ Final prompt unavailable — the box keeps the working prompt",
    "⚠  Crédits IA épuisés — rechargez le compte":
        "⚠  AI credits exhausted — top up the account",
    "Génération en série": "Batch generation",
    "Vous avez sélectionné": "You selected",
    "plans.": "shots.",
    "La génération sera lancée en file d'attente — un clip après l'autre.\n\n⚠  Chaque plan consomme des crédits fal.ai.": "Generation will run in a queue — one clip after another.\n\n⚠  Each shot consumes fal.ai credits.",
    "Impossible d'ouvrir la fenêtre de soutien.": "Could not open the support window.",
    "Utilisées par Claude pour enrichir le prompt":
        "Used by Claude to enrich the prompt",
    "⚠ Mode mock actif\n(clé fal.ai non configurée)":
        "⚠ Mock mode active\n(fal.ai key not configured)",
    "Sélectionner les éléments HMC":   "Select HMC items",
    "ASSIGNÉS À CE PERSONNAGE":         "ASSIGNED TO THIS CHARACTER",
    "AUTRES ÉLÉMENTS HMC":              "OTHER HMC ITEMS",
    "✓  Générer avec la sélection":    "✓  Generate with selection",
    "🎨  Générer le portrait":          "🎨  Generate portrait",
    "🎨  Générer une variation":        "🎨  Generate a variation",
    "🎲  Générer une variation":        "🎲  Generate a variation",
    "🖼  Générer depuis photo":         "🖼  Generate from photo",
    "📁  Importer une image":           "📁  Import image",
    "✓  Active":                        "✓  Active",
    "ACTIF":                            "ACTIVE",
    "✕ Ne pas utiliser":               "✕ Don't use",
    "✓ Utiliser":                       "✓ Use",
    "🗑  Supprimer cette image":        "🗑  Delete this image",
    "Aucun accessoire assigné.":        "No prop assigned.",
    "Aucun élément HMC assigné.":       "No HMC item assigned.",
    "Aucun HMC assigné — ajoutes-en dans l'onglet HMC pour personnaliser le look.":
        "No HMC assigned — add some in the HMC tab to customize the look.",
    "Aucune image générée.\nClique sur « Générer le portrait ».":
        "No image generated.\nClick 'Generate portrait'.",
    "Aucune image":                     "No image",
    "Castings → Personnages du film":   "Cast → Film characters",

    # ── Dialogue décor / accessoire / HMC / véhicule (manquants) ──────────────
    "Utilisé dans les séquences :":     "Used in sequences:",
    "Utilisé dans les plans :":         "Used in shots:",
    "Aucun plan dans le storyboard":    "No shot in storyboard",
    "Aucune séquence dans le storyboard": "No sequence in storyboard",
    "✂  Supprimer le fond":             "✂  Remove background",
    "Génération du sheet 4 vues…":      "Generating 4-view sheet…",
    "🖼  Image unique":                 "🖼  Single image",
    "🗺  Sheet 4 vues  (avant · arrière · gauche · droite)":
        "🗺  4-view sheet  (front · back · left · right)",
    "Mode":                             "Mode",
    "Nouvel accessoire":                "New prop",
    "Modifier l'élément HMC":          "Edit HMC item",
    "Choisir des personnages…":         "Choose characters…",
    "Aperçu accessoire":                "Prop preview",
    "Aperçu HMC":                       "HMC preview",
    "Aperçu véhicule":                  "Vehicle preview",
    "Image générée":                    "Generated image",
    "Image non utilisée — clique Générer pour réessayer.":
        "Image not used — click Generate to retry.",

    # ── Panel Contrôles créatifs ───────────────────────────────────────────────
    "▶  Contrôles créatifs":            "▶  Creative controls",
    "▼  Contrôles créatifs":            "▼  Creative controls",
    "▶  Liberté créative":              "▶  Creative freedom",
    "▼  Liberté créative":              "▼  Creative freedom",
    "Contrôles créatifs":               "Creative controls",
    "Liberté créative":                 "Creative freedom",

    # ── Studio IA — onglet T2V / I2V / Edit ──────────────────────────────────
    "Style de film":                    "Film style",
    "STORYBOARD":                       "STORYBOARD",
    "Caméra · Optiques · Micro":        "Camera · Lenses · Mic",
    "Caméra dynamique":                 "Dynamic camera",
    "Audio natif":                      "Native audio",
    "Seedance génère le son ambiant et les effets sonores du clip":
        "Seedance generates the clip's ambient sound and sound effects",
    "Utiliser les images du Mood":      "Use the Mood images",
    "Coché → le Mood du plan (et du suivant) sert d'images-clés · Décoché → "
    "génération depuis la seule façade (respect strict : ni zoom ni déplacement)":
        "Checked → the shot's Mood (and the next one's) is used as keyframes · Unchecked → "
        "generate from the facade only (strict lock: no zoom, no shift)",
    # ── Mode de génération mapping : chaîne d'images (spec 2026-07-30) ──────
    "Génération mapping":               "Mapping generation",
    "Raccord par frame vidéo":          "Video-frame chaining",
    "Chaîne d'images (I2V)":            "Image chain (I2V)",
    "Frame vidéo → le plan part de la dernière image du clip précédent · "
    "Chaîne d'images → il part du Mood du plan précédent (aucune frame "
    "vidéo réinjectée : la dérive ne s'accumule plus)":
        "Video frame → each shot starts from the previous clip's last frame · "
        "Image chain → it starts from the previous shot's Mood (no video "
        "frame is re-ingested: drift can no longer accumulate)",
    # Pastilles de la page Séquence Mapping (à droite du bouton Action).
    "Frame vidéo":                      "Video frame",
    "Chaîne d'images":                  "Image chain",
    "Raccord par frame vidéo (historique) : le plan part de la "
    "dernière image du clip précédent":
        "Video-frame chaining (historic): the shot starts from the "
        "previous clip's last frame",
    "Chaîne d'images (I2V) : le plan part du Mood du plan précédent — "
    "aucune frame vidéo réinjectée, la dérive ne s'accumule plus. "
    "Le plan 1 part de son image de départ (état 0), générée avec "
    "les Moods.":
        "Image chain (I2V): the shot starts from the previous shot's Mood — "
        "no video frame is re-ingested, drift can no longer accumulate. "
        "Shot 1 starts from its start image (state 0), generated along "
        "with the Moods.",
    # Sections repliables de la fenêtre Mood (prompt en grand sans défiler).
    "Prévisualisation":                 "Preview",
    # Retrait de l'intégration Resolume (« pour le moment », 2026-07-30).
    "▸ Sortie : les clips arrivent dans la Vidéothèque et dans le dossier vidéos du projet.":
        "▸ Output: clips land in the Video library and in the project's videos folder.",
    "▸ Les fichiers sont dans le dossier vidéos du projet — "
    "importez-les dans votre logiciel VJ.":
        "▸ The files live in the project's videos folder — "
        "import them into your VJ software.",
    "Configuration des clés API du module Live.":
        "Configuration of the Live module's API keys.",
    # Échec d'enregistrement des frames post-génération (audit 2026-07-30).
    "Clip généré, mais frames de raccord non enregistrées : ":
        "Clip generated, but continuity frames could not be saved: ",
    # Fenêtre « Coût du projet » (2026-07-31).
    "Coût du projet":                   "Project cost",
    "Chaque opération facturée depuis la création du projet. Les montants "
    "sont ESTIMÉS d'après les grilles annoncées par les fournisseurs — un "
    "essai refusé, une remise ou un changement de tarif peuvent écarter ce "
    "total de votre relevé réel.":
        "Every billed operation since the project was created. Amounts are "
        "ESTIMATED from the providers' published rates — a refused attempt, a "
        "discount or a price change can move this total away from your actual "
        "statement.",
    "Aucune dépense enregistrée pour ce projet.\n\nLes générations "
    "lancées à partir de maintenant apparaîtront ici.":
        "No spending recorded for this project.\n\nGenerations started from "
        "now on will appear here.",
    "Total estimé":                     "Estimated total",
    "opérations":                       "operations",
    "Afficher":                         "Show",
    "Tout":                             "All",
    "Vidéo":                            "Video",
    "Texte (IA)":                       "Text (AI)",
    "Audio":                            "Audio",
    "Autre":                            "Other",
    "Opération":                        "Operation",
    "Impossible d'ouvrir le coût du projet : ":
        "Could not open the project cost: ",
    # RENDU & AUDIO : ce que le moteur fait de l'image du décor (2026-07-31).
    "Image du décor":                   "Location image",
    "Ce que le moteur fait de l'image de la fiche décor : le lieu où se "
    "passe la scène, le cadrage exact du plan, ou une simple ambiance.":
        "What the engine does with the location sheet's image: the place where "
        "the scene happens, the shot's exact framing, or just a mood.",
    "Lieu — la caméra s'y déplace selon l'axe et la valeur du plan":
        "Location — the camera moves inside it, following the shot's axis and size",
    "Identique — l'image EST le cadrage, seule l'action bouge":
        "Identical — the image IS the framing, only the action moves",
    "Inspiration — ambiance et palette seulement, espace libre":
        "Inspiration — mood and palette only, space reinterpreted",
    "Ce que le moteur doit faire de l'image de la fiche décor.\n"
    "« Lieu » : elle dit OÙ se passe la scène, le cadrage vient du plan.\n"
    "« Identique » : elle dit AUSSI comment c'est cadré.\n"
    "« Inspiration » : elle ne donne que l'ambiance.":
        "What the engine should do with the location sheet's image.\n"
        "“Location”: it says WHERE the scene happens; framing comes from the shot.\n"
        "“Identical”: it also says how the shot is framed.\n"
        "“Inspiration”: it only gives the mood.",
    # Casting : deux espaces, principaux et figuration (2026-07-31).
    "Personnages principaux":           "Main characters",
    "Figuration":                       "Extras",
    "Personnage principal":             "Main character",
    "Type":                             "Type",
    "Range le personnage dans « Personnages principaux » ou "
    "« Figuration » sur la page Casting.":
        "Files the character under “Main characters” or “Extras” on the "
        "Cast page.",
    # Rangée « images envoyées au moteur » de la fenêtre Mood (2026-07-31).
    "🖼  Images envoyées au moteur":     "🖼  Images sent to the engine",
    "🖼  Ce moteur n'accepte aucune image de référence — "
    "il travaillera d'après le texte seul":
        "🖼  This engine accepts no reference image — "
        "it will work from the text alone",
    "🖼  Aucune image envoyée — ce plan n'a ni décor ni personnage "
    "avec une fiche image":
        "🖼  No image sent — this shot has no set and no character "
        "with a sheet image",
    "Façade":                           "Facade",
    "Personnage":                       "Character",
    "Décor":                            "Set",
    "Accessoire":                       "Prop",
    "Véhicule":                         "Vehicle",
    "Inspiration":                      "Inspiration",
    "Plan d'architecte":                "Floor plan",
    # Rangée chaîne de la fenêtre Mood (deux vignettes DÉPART → ARRIVÉE).
    "⛓  Chaîne":                        "⛓  Chain",
    "Départ — état 0 (plan 1)":         "Start — state 0 (shot 1)",
    "Départ — arrivée du plan précédent": "Start — previous shot's end",
    "Arrivée — image active":           "End — active image",
    "État 0\nà générer":                "State 0\nto generate",
    "Mood du plan\nprécédent absent":   "Previous shot's\nMood missing",
    "Aucun Mood\nactif":                "No active\nMood",
    # Génération / import du DÉPART (état 0) sans passer par le lot.
    "✦  Générer l'état 0":              "✦  Generate state 0",
    "Image de DÉPART du plan 1 (état 0)\n"
    "Cliquer : ✦ Générer l'état 0  ou  ⬆ Importer une image":
        "Shot 1 START image (state 0)\n"
        "Click: ✦ Generate state 0  or  ⬆ Import an image",
    "Départ = arrivée du plan précédent — il se génère depuis la "
    "fenêtre Mood du plan précédent":
        "Start = previous shot's end — generate it from the previous "
        "shot's Mood window",
    "Image de départ générée ✓":        "Start image generated ✓",
    "Échec de l'image de départ — réessaie.":
        "Start image failed — try again.",
    "Image de départ importée ✓":       "Start image imported ✓",
    "Image de départ (état 0)…":        "Start image (state 0)…",
    # Cellule Mood du storyboard mapping : deux vignettes DÉPART | ARRIVÉE.
    "Départ — état 0 du plan 1\nCliquer : fenêtre Mood du plan "
    "(✦ Générer l'état 0 ou ⬆ Importer)":
        "Start — shot 1 state 0\nClick: the shot's Mood window "
        "(✦ Generate state 0 or ⬆ Import)",
    "Départ — arrivée du plan précédent\nCliquer : fenêtre "
    "Mood du plan précédent":
        "Start — previous shot's end\nClick: previous shot's "
        "Mood window",
    "Arrivée — Mood du plan\nCliquer : voir / générer":
        "End — the shot's Mood\nClick: view / generate",
    "⚓ Chaîne d'images — Départ : image de départ (état 0)"
    "  →  Arrivée : Mood de ce plan":
        "⚓ Image chain — Start: start image (state 0)"
        "  →  End: this shot's Mood",
    "⚓ Chaîne d'images — Départ : Mood du plan précédent"
    "  →  Arrivée : Mood de ce plan":
        "⚓ Image chain — Start: previous shot's Mood"
        "  →  End: this shot's Mood",
    "⚓ Chaîne d'images — Départ : le Mood de ce plan":
        "⚓ Image chain — Start: this shot's Mood",
    "  (image de départ du plan 1 à générer via « Générer les Moods »)":
        "  (shot 1's start image still to generate via “Generate the Moods”)",
    "Se référer au mood":               "Refer to the mood",
    "Envoie le mood validé du plan comme image de référence → cohésion exacte "
    "(composition, cadrage, lumière, couleurs) avec le mood. Sans effet si le "
    "plan n'a pas de mood.":
        "Sends the shot's validated mood as a reference image → exact cohesion "
        "(composition, framing, lighting, colors) with the mood. No effect if the "
        "shot has no mood.",
    "Resynchroniser les lèvres (lip-sync)": "Re-sync lips (lip-sync)",
    "Après génération, recale les lèvres sur une voix : doublage/TTS auto depuis "
    "le dialogue du plan, ou un audio attaché. Post-traitement payant (par minute).":
        "After generation, re-aligns the lips to a voice: auto dubbing/TTS from the "
        "shot's dialogue, or an attached audio. Paid post-processing (per minute).",
    "Moteur lip-sync":                  "Lip-sync engine",
    "Audio lip-sync (override)":        "Lip-sync audio (override)",
    "Auto (TTS du dialogue) — ou attache un .wav / .mp3 pour ce plan":
        "Auto (TTS from dialogue) — or attach a .wav / .mp3 for this shot",
    "Audio lip-sync du plan":           "Shot lip-sync audio",
    "Sous-titres":                      "Subtitles",
    "Import auto · Media Pool":         "Auto import · Media Pool",
    "MODÈLE":                           "MODEL",
    "RATIO":                            "RATIO",
    "RÉSOLUTION":                       "RESOLUTION",
    "Générer le clip":                  "Generate clip",
    "🎬  Générer le clip":              "🎬  Generate clip",
    "Modifier un clip existant":        "Edit an existing clip",
    "CLIP SOURCE":                      "SOURCE CLIP",
    "CLIP SÉLECTIONNÉ":                 "SELECTED CLIP",
    "Durée à ajouter":                  "Duration to add",
    "PROMPT (OPTIONNEL)":               "PROMPT (OPTIONAL)",
    "Import auto dans Media Pool":      "Auto import to Media Pool",
    "Générer un nouveau rush":          "Generate a new take",
    "GÉNÉRATIONS RÉCENTES":             "RECENT GENERATIONS",
    "Casting":                          "Cast",
    "Mood":                             "Mood",

    # ── Pandora sidebar buttons ────────────────────────────────────────────────
    "☰  Manuel d'utilisation":          "☰  User manual",
    "✉  Nous contacter":                "✉  Contact us",

    # ── Storyboard page ────────────────────────────────────────────────────────
    "＋  Ajouter un plan":              "＋  Add shot",
    "Suppr.":                           "Del.",
    "✦  Générer les Moods":             "✦  Generate Moods",
    "✓ Scénario reconstruit enregistré — ouvre l'onglet Scénario pour le voir.":
        "✓ Reconstructed screenplay saved — open the Screenplay tab to see it.",
    "⏹  Arrêter":                       "⏹  Stop",
    "Ouvrir →":                         "Open →",
    "＋ Créer un storyboard":           "＋ Create storyboard",
    "Tout":                             "All",
    "Aucun":                            "None",
    "Sans Mood":                        "No Mood",
    "✦  Générer":                       "✦  Generate",
    "Cliquer\npour Mood":               "Click\nfor Mood",

    # ── Scenario page ──────────────────────────────────────────────────────────
    "⤢  Rouvrir la fenêtre":            "⤢  Reopen window",
    "↩  Remplacer le texte":            "↩  Replace text",
    "↺  Annuler":                       "↺  Cancel",
    "→  Voir dans le Storyboard":       "→  View in Storyboard",
    "Identifier  →":                    "Identify  →",
    "🎨  Nano Banana  →":               "🎨  Nano Banana  →",
    "▶  Légende niveaux 1-10":          "▶  Levels 1-10 guide",
    "▼  Légende niveaux 1-10":          "▼  Levels 1-10 guide",
    "✓  Appliquer ce scénario au projet": "✓  Apply this screenplay",
    "✓  Appliquer ce conducteur au projet": "✓  Apply this rundown",

    # ── Tab T2V / I2V ─────────────────────────────────────────────────────────
    "▶  Générer le clip":               "▶  Generate clip",
    "▶  Animer l'image":                "▶  Animate image",
    "Non, annuler":                     "No, cancel",
    "Oui, ajouter":                     "Yes, add",
    "Connecter":                        "Connect",
    "⚙  Contrôles créatifs    ▶":       "⚙  Creative controls    ▶",
    "— Non défini —":                   "— Undefined —",

    # ── Tab Extension / Reference ─────────────────────────────────────────────
    "◈  Utiliser le clip DaVinci":      "◈  Use DaVinci clip",
    "Effacer":                          "Clear",
    "◎  Générer un nouveau rush":       "◎  Generate a new take",
    "▶  Générer depuis références":     "▶  Generate from references",
    "✦ Améliorer":                      "✦ Enhance",

    # ── Tab video engines ─────────────────────────────────────────────────────
    "Choisir…":                         "Choose…",
    "▶  Générer":                       "▶  Generate",

    # ── Settings tab ──────────────────────────────────────────────────────────
    "Tester API":                       "Test API",

    # ── Tab T2V — HelpBlock ───────────────────────────────────────────────────
    "Seedance 2.0 — Générer un clip vidéo IA":
        "Seedance 2.0 — Generate an AI video clip",
    "▸ Storyboard : sélectionnez un plan pour pré-remplir le prompt, la durée et la caméra automatiquement.":
        "▸ Storyboard: select a shot to auto-fill the prompt, duration and camera settings.",
    "▸ Batch : cochez plusieurs plans pour les générer en file d'attente.":
        "▸ Batch: check multiple shots to queue them for sequential generation.",
    "▸ Casting : ajoutez des personnages pour injecter leurs portraits comme images de référence visuelles.":
        "▸ Cast: add characters to inject their portraits as visual reference images.",
    "▸ Style de film : choisissez un preset ou importez une image de référence pour définir l'esthétique du clip.":
        "▸ Film style: pick a preset or import a reference image to define the clip's visual aesthetic.",
    "▸ Continuité : la dernière frame du plan précédent s'injecte automatiquement comme image de départ.":
        "▸ Continuity: the last frame of the previous shot is automatically injected as the starting image.",
    "▸ Seed : verrouillez un seed pour garantir la cohérence visuelle entre plusieurs clips.":
        "▸ Seed: lock a seed value to ensure visual consistency across multiple clips.",
    "▸ Contrôles créatifs : réglez l'interprétation, le rythme, la fidélité et la tolérance de contenu.":
        "▸ Creative controls: adjust interpretation, rhythm, fidelity and content tolerance.",
    "▸ Mode mock : sans clé fal.ai configurée, la génération est simulée localement (aucun crédit consommé).":
        "▸ Mock mode: without a fal.ai key, generation is simulated locally (no credits used).",

    # ── Tab Modifier depuis DaVinci Resolve ────────────────────────────────────
    "Modifier depuis DaVinci Resolve — Génération batch":
        "Edit from DaVinci Resolve — Batch generation",
    "▸ Sélectionner des clips spécifiques : clic droit sur chaque clip → Flag → couleur.":
        "▸ Select specific clips: right-click each clip → Flag → color.",
    "  pandora_send n'envoie que les clips flaggés. Sans flag = toute la timeline.":
        "  pandora_send only sends flagged clips. No flag = entire timeline.",
    "▸ Envoyez vos clips : Espace de travail → Scripts → pandora_send":
        "▸ Send your clips: Workspace → Scripts → pandora_send",
    "  (ou votre raccourci clavier — Personnalisation du clavier → pandora_send).":
        "  (or your keyboard shortcut — Keyboard Customization → pandora_send).",
    "▸ Écrivez un prompt global ou un prompt différent par clip.":
        "▸ Write a global prompt or a different prompt per clip.",
    "▸ Cliquez sur « Lancer la file d'attente » : chaque clip est uploadé comme référence":
        "▸ Click 'Launch queue': each clip is uploaded as a reference",
    "  vidéo (@Video1) et Seedance génère une nouvelle version selon votre prompt,":
        "  video (@Video1) and Seedance generates a new version based on your prompt,",
    "  séquentiellement (1 clip à la fois), N prises par clip.":
        "  sequentially (1 clip at a time), N takes per clip.",
    "▸ Les vidéos générées sont automatiquement importées dans le Media Pool de DaVinci.":
        "▸ Generated videos are automatically imported into DaVinci's Media Pool.",
    "⚠  Format requis par Seedance 2.0 pour l'upload de référence vidéo :":
        "⚠  Format required by Seedance 2.0 for video reference upload:",
    "  • Résolution : 720p maximum":             "  • Resolution: 720p maximum",
    "  • Taille : moins de 50 MB":               "  • Size: less than 50 MB",
    "  • Format : H.264 MP4 ou MOV recommandé":  "  • Format: H.264 MP4 or MOV recommended",
    "  → Depuis DaVinci : Fichier → Exporter → sélectionner H.264 Master à 720p":
        "  → From DaVinci: File → Export → select H.264 Master at 720p",
    "    avant d'envoyer les clips via pandora_send.":
        "    before sending clips via pandora_send.",

    # Status bridge
    "○  Bridge non connecté":                   "○  Bridge not connected",
    "↻  Actualiser":                             "↻  Refresh",
    "Pour connecter le bridge : dans DaVinci Resolve Studio →\n"
    "Espace de travail → Scripts → seedance_bridge\n"
    "Laissez la fenêtre PANDORA Bridge ouverte pendant votre session.":
        "To connect the bridge: in DaVinci Resolve Studio →\n"
        "Workspace → Scripts → seedance_bridge\n"
        "Keep the PANDORA Bridge window open during your session.",

    # Style film
    "selon image de référence":                  "according to reference image",
    "\U0001f5bc  Template de style":             "\U0001f5bc  Style template",

    # ADN visuel
    "🔓  ADN visuel — aléatoire":                "🔓  Visual DNA — random",
    "🔒  ADN visuel — garder pour tous les plans": "🔒  Visual DNA — keep for all shots",

    # Section Clips importés
    "Clips importés":                            "Imported clips",
    "▼  Clips importés":                         "▼  Imported clips",
    "▶  Clips importés":                         "▶  Imported clips",
    "Tout désélectionner":                       "Deselect all",
    "✕  Vider la liste":                         "✕  Clear list",
    "Aucun clip — lancez pandora_send dans DaVinci (Espace de travail → Scripts)":
        "No clips — run pandora_send in DaVinci (Workspace → Scripts)",

    # Section Prompt de modification
    "Prompt de modification":                    "Edit prompt",
    "▼  Prompt de modification":                 "▼  Edit prompt",
    "▶  Prompt de modification":                 "▶  Edit prompt",
    "Prompt global":                             "Global prompt",
    "Prompt par clip":                           "Per-clip prompt",
    "← Sélectionne un clip pour écrire son prompt":
        "← Select a clip to write its prompt",

    # Section Paramètres (section headers)
    "16:9 — Paysage":                            "16:9 — Landscape",
    "9:16 — Portrait":                           "9:16 — Portrait",
    "▼  Paramètres":                             "▼  Settings",
    "▶  Paramètres":                             "▶  Settings",

    # Section File d'attente
    "File d'attente":                            "Queue",
    "▼  File d'attente":                         "▼  Queue",
    "▶  File d'attente":                         "▶  Queue",
    "Aucune génération en cours.":               "No generation in progress.",
    "Import auto dans DaVinci Media Pool après génération":
        "Auto import to DaVinci Media Pool after generation",
    "▶▶  Lancer la file d'attente":              "▶▶  Launch queue",
    "📁  Ouvrir le dossier des vidéos":          "📁  Open videos folder",
    "Ouvrir le dossier des vidéos":              "Open videos folder",
    "Nombre de prises par clip (1–10)":          "Number of takes per clip (1–10)",

    # Dialog bridge non connecté
    "Bridge non connecté":                       "Bridge not connected",
    "○  Le bridge DaVinci n'est pas connecté.\n\n"
    "Les vidéos générées ne seront pas importées\n"
    "automatiquement dans le Media Pool.\n\n"
    "Pour connecter le bridge :\n"
    "DaVinci Resolve → Espace de travail → Scripts → seedance_bridge\n"
    "Laissez la fenêtre PANDORA Bridge ouverte.":
        "○  The DaVinci bridge is not connected.\n\n"
        "Generated videos will not be imported\n"
        "automatically into the Media Pool.\n\n"
        "To connect the bridge:\n"
        "DaVinci Resolve → Workspace → Scripts → seedance_bridge\n"
        "Keep the PANDORA Bridge window open.",
    "↻  Vérifier la connexion":                  "↻  Check connection",
    "Générer sans import":                       "Generate without import",

    # Warning dialogs queue
    "Génération en cours":                       "Generation in progress",
    "Une génération est déjà en cours. Attendez qu'elle se termine.":
        "A generation is already in progress. Wait for it to finish.",
    "Aucun clip sélectionné":                    "No clip selected",
    "Cochez au moins un clip avant de lancer la file d'attente.":
        "Check at least one clip before launching the queue.",

    # Status labels
    "File annulée.":                             "Queue cancelled.",
    "× Retirer":                                 "× Remove",

    # Enhance Claude — DaVinci Edit prompts
    "Optimiser avec Claude\nAméliore le prompt de modification pour Seedance 2.0.":
        "Optimize with Claude\nImproves the modification prompt for Seedance 2.0.",
    "Prompt vide":                               "Empty prompt",
    "Écris un prompt à améliorer !":             "Write a prompt to improve!",
    "Amélioration impossible":                   "Cannot improve",

    # Format validation
    "Format non supporté":                       "Unsupported format",

    # ── HelpBlock — titres ────────────────────────────────────────────────────
    "Scénario — Éditeur et assistant Claude IA":
        "Screenplay — Editor and Claude AI assistant",
    "Storyboard — Découpage plan par plan":
        "Storyboard — Shot-by-shot breakdown",
    "Séquences — Découpage plan par plan":
        "Sequences — Shot-by-shot breakdown",
    "Castings — Personnages du film":
        "Cast — Film characters",
    "Décors — Lieux de tournage":
        "Locations — Shooting locations",
    "Accessoires — Props & matériel":
        "Props — Equipment & materials",
    "HMC — Habillage, Maquillage, Coiffure":
        "HMC — Costume, Makeup, Hair",
    "Véhicules — Parc automobile & transport":
        "Vehicles — Fleet & transport",
    "Image & Son":
        "Camera & Sound",
    "Doublage & Synthèse vocale IA":
        "Dubbing & AI Voice Synthesis",
    "Image-to-Video — Animer une image fixe":
        "Image-to-Video — Animate a still image",
    "Extension de clip — Prolonger ou modifier":
        "Clip Extension — Extend or modify",
    "Référence multimodale — Guider avec image, vidéo ou audio":
        "Multimodal Reference — Guide with image, video or audio",
    "Historique des générations":
        "Generation history",
    "Paramètres — Clés API et préférences":
        "Settings — API keys and preferences",

    # ── HelpBlock — page Scénario ─────────────────────────────────────────────
    "▸ Rédigez ou collez votre scénario, puis utilisez Claude pour le formater en mise en page cinéma standard.":
        "▸ Write or paste your screenplay, then use Claude to format it in standard cinema layout.",
    "▸ Arrangement IA : Claude analyse la structure narrative et propose des améliorations (intensité réglable 1-10).":
        "▸ AI Arrangement: Claude analyzes the narrative structure and suggests improvements (adjustable intensity 1-10).",
    "▸ Générez automatiquement depuis le scénario : personnages, décors, accessoires, HMC, véhicules et storyboard.":
        "▸ Auto-generate from the screenplay: characters, locations, props, HMC, vehicles and storyboard.",
    "▸ Versions : sauvegardez plusieurs versions nommées et basculez entre elles à tout moment.":
        "▸ Versions: save multiple named versions and switch between them at any time.",
    "▸ Undo\\Redo : chaque modification par Claude est annulable — les boutons ↩ ↪ conservent l'historique manuel.":
        "▸ Undo/Redo: every Claude edit is reversible — the ↩ ↪ buttons keep the manual history.",
    "▸ Style de film : le style sélectionné ici se propage à Seedance 2.0 et aux générations d'éléments.":
        "▸ Film style: the style selected here propagates to Seedance 2.0 and element generations.",

    # ── HelpBlock — page Storyboard ───────────────────────────────────────────
    "▸ Chaque ligne représente un plan : numéro, mouvement caméra, valeur, focale, vitesse, décor, acteurs.":
        "▸ Each row represents a shot: number, camera movement, size, focal, speed, location, actors.",
    "▸ Chaque ligne représente un plan : numéro, TC, prompt vidéo/son, musique, BPM, durée, acteurs.":
        "▸ Each row represents a shot: number, TC, video/sound prompt, music, BPM, duration, actors.",
    "▸ Cliquez sur une cellule pour modifier en ligne, ou sur Éditer pour ouvrir la fiche complète du plan.":
        "▸ Click a cell to edit inline, or click Edit to open the full shot card.",
    "▸ Glissez-déposez les plans (⠿) pour réorganiser le découpage.":
        "▸ Drag and drop shots (⠿) to reorder the breakdown.",
    "▸ Mood IA : générez automatiquement le prompt Seedance de chaque plan depuis la description de la scène.":
        "▸ AI Mood: automatically generate the Seedance prompt for each shot from the scene description.",
    "▸ Mood IA : générez automatiquement le prompt Seedance de chaque plan depuis la description de la séquence.":
        "▸ AI Mood: automatically generate the Seedance prompt for each shot from the sequence description.",
    "▸ Bouton Générer (▶) sur chaque plan : envoie directement le plan vers Seedance 2.0 pour la génération.":
        "▸ Generate button (▶) on each shot: sends the shot directly to Seedance 2.0 for generation.",
    "▸ Versions : gérez plusieurs versions du découpage (découpage final, alternatives, montage court…).":
        "▸ Versions: manage multiple breakdown versions (final cut, alternatives, short edit…).",

    # ── HelpBlock — page Décors ───────────────────────────────────────────────
    "▸ Répertoriez tous les lieux de tournage avec description, ambiance et contraintes techniques.":
        "▸ List all shooting locations with description, atmosphere and technical constraints.",
    "▸ Ajoutez des images de référence (photo de repérage, moodboard) pour chaque décor.":
        "▸ Add reference images (location scouting photo, moodboard) for each location.",
    "▸ Catégorisez par type (intérieur, extérieur, studio…) pour filtrer rapidement.":
        "▸ Categorize by type (interior, exterior, studio…) for quick filtering.",
    "▸ Les décors sont assignables aux plans du storyboard pour un suivi de production précis.":
        "▸ Locations can be assigned to storyboard shots for precise production tracking.",
    "▸ La liste des décors peut être générée automatiquement depuis le scénario (page Scénario → Claude IA).":
        "▸ The location list can be auto-generated from the screenplay (Screenplay page → Claude AI).",

    # ── HelpBlock — page Accessoires ──────────────────────────────────────────
    "▸ Listez tous les accessoires nécessaires au tournage avec description et quantité.":
        "▸ List all props needed for the shoot with description and quantity.",
    "▸ Ajoutez des images de référence pour chaque prop afin de faciliter les achats et la régie.":
        "▸ Add reference images for each prop to facilitate purchasing and production management.",
    "▸ Assignez les accessoires aux personnages et aux plans du storyboard.":
        "▸ Assign props to characters and storyboard shots.",
    "▸ La liste peut être générée automatiquement depuis le scénario (page Scénario → Claude IA).":
        "▸ The list can be auto-generated from the screenplay (Screenplay page → Claude AI).",

    # ── HelpBlock — page HMC ─────────────────────────────────────────────────
    "▸ Créez une fiche HMC par personnage ou par scène avec description et références visuelles.":
        "▸ Create an HMC card per character or scene with description and visual references.",
    "▸ Catégories : Habillage (costumes, tenues), Maquillage, Coiffure, Effets spéciaux.":
        "▸ Categories: Costume, Makeup, Hair, Special effects.",
    "▸ Ajoutez des images de référence pour chaque élément afin de guider les équipes artistiques.":
        "▸ Add reference images for each item to guide the artistic teams.",
    "▸ Les fiches HMC peuvent être générées automatiquement depuis le scénario (page Scénario → Claude IA).":
        "▸ HMC cards can be auto-generated from the screenplay (Screenplay page → Claude AI).",

    # ── HelpBlock — page Véhicules ────────────────────────────────────────────
    "▸ Répertoriez tous les véhicules nécessaires au tournage (voitures, motos, camions…).":
        "▸ List all vehicles needed for the shoot (cars, motorcycles, trucks…).",
    "▸ Précisez la marque, le modèle, l'année, la couleur et les contraintes de disponibilité.":
        "▸ Specify the brand, model, year, color and availability constraints.",
    "▸ Ajoutez des images de référence pour faciliter la recherche et la location.":
        "▸ Add reference images to facilitate sourcing and rental.",

    # ── HelpBlock — page Image & Son ──────────────────────────────────────────
    "▸ Bloc 1 — Réglages techniques : corps de caméra, optiques, filtres et microphone.":
        "▸ Block 1 — Technical settings: camera body, lenses, filters and microphone.",
    "  Ces préférences sont injectées dans les prompts Seedance pour guider le rendu visuel.":
        "  These preferences are injected into Seedance prompts to guide the visual rendering.",
    "▸ Bloc 2 — Sound Design : génère des ambiances sonores IA (Mirelo AI SFX 1.6 · $0.01/s).":
        "▸ Block 2 — Sound Design: generates AI soundscapes (Mirelo AI SFX 1.6 · $0.01/s).",
    "  L'audio généré est automatiquement importé dans le Media Pool de DaVinci Resolve.":
        "  Generated audio is automatically imported into DaVinci Resolve's Media Pool.",

    # ── HelpBlock — page Doublage ─────────────────────────────────────────────
    "▸ ElevenLabs Turbo v2.5 : synthèse vocale avec sélection de voix — principalement anglais, résultats variables en français.":
        "▸ ElevenLabs Turbo v2.5: voice synthesis with voice selection — mainly English, variable results in French.",
    "▸ F5-TTS Clonage : clone une voix depuis un échantillon audio — langue détectée depuis le texte. Entraîné principalement sur l'anglais et le chinois : le français peut sonner avec un accent.":
        "▸ F5-TTS Cloning: clones a voice from an audio sample — language detected from text. Trained mainly on English and Chinese: French may sound accented.",
    "▸ Note : les modèles de synthèse vocale IA sont encore peu optimisés pour le français. Pour un résultat professionnel en FR, un comédien de doublage reste la meilleure option.":
        "▸ Note: AI voice synthesis models are still poorly optimized for French. For professional FR results, a voice actor remains the best option.",
    "▸ Sélectionne un mode, écris le texte, puis clique sur « Générer l'audio ».":
        "▸ Select a mode, write the text, then click 'Generate audio'.",
    "▸ Les fichiers générés apparaissent en bas — clique ▶ pour écouter ou 📁 pour ouvrir le dossier.":
        "▸ Generated files appear below — click ▶ to listen or 📁 to open the folder.",

    # ── HelpBlock — tab I2V ───────────────────────────────────────────────────
    "▸ Chargez une image (PNG · JPG · WEBP) pour l'animer et en faire un clip vidéo.":
        "▸ Load an image (PNG · JPG · WEBP) to animate it into a video clip.",
    "▸ Ajoutez un prompt pour décrire le mouvement et l'ambiance souhaitée.":
        "▸ Add a prompt to describe the desired movement and atmosphere.",
    "▸ Activez Référence casting pour injecter les portraits des personnages sélectionnés.":
        "▸ Enable Cast Reference to inject the portraits of selected characters.",
    "▸ Choisissez la durée (2–10 s), la résolution et le style de film avant de lancer.":
        "▸ Choose the duration (2–10 s), resolution and film style before launching.",
    "▸ Sans clé fal.ai → mode mock (simulation locale, aucun crédit consommé).":
        "▸ Without a fal.ai key → mock mode (local simulation, no credits used).",

    # ── HelpBlock — tab Extension ─────────────────────────────────────────────
    "▸ Prolongez un clip existant avant (étendre au début) ou après (étendre à la fin) sa durée originale.":
        "▸ Extend an existing clip before (extend at start) or after (extend at end) its original duration.",
    "▸ Mode Nouveau rush : génère une nouvelle prise à partir du même clip source.":
        "▸ New take mode: generates a new take from the same source clip.",
    "▸ Importez un fichier vidéo local ou récupérez le clip actif depuis la timeline DaVinci Resolve.":
        "▸ Import a local video file or retrieve the active clip from the DaVinci Resolve timeline.",
    "▸ Ajoutez un prompt pour guider la direction visuelle de la continuation.":
        "▸ Add a prompt to guide the visual direction of the continuation.",
    "▸ La durée ajoutée s'additionne à la durée originale du clip source.":
        "▸ The added duration is cumulative with the original source clip duration.",

    # ── HelpBlock — tab Référence ─────────────────────────────────────────────
    "▸ Combinez jusqu'à 3 références (image + vidéo + audio) pour guider la génération.":
        "▸ Combine up to 3 references (image + video + audio) to guide generation.",
    "▸ Image de référence : impose l'apparence visuelle, les couleurs et la composition.":
        "▸ Reference image: imposes the visual appearance, colors and composition.",
    "▸ Vidéo de référence : guide le mouvement et le rythme du clip généré.":
        "▸ Reference video: guides the movement and rhythm of the generated clip.",
    "▸ Audio de référence : synchronise l'ambiance sonore avec le rendu visuel.":
        "▸ Reference audio: synchronizes the soundscape with the visual rendering.",
    "▸ Ajoutez un prompt pour affiner davantage le résultat au-delà des références.":
        "▸ Add a prompt to further refine the result beyond the references.",

    # ── HelpBlock — tab Historique ────────────────────────────────────────────
    "▸ Retrouvez toutes les générations effectuées pour ce projet (50 entrées max).":
        "▸ Find all generations made for this project (50 entries max).",
    "▸ Chaque entrée affiche le mode (T2V · I2V · Extension · Référence), le prompt, la durée et la résolution.":
        "▸ Each entry shows the mode (T2V · I2V · Extension · Reference), prompt, duration and resolution.",
    "▸ Les clips sont sauvegardés localement ; utilisez le bouton Import DaVinci au moment de la génération.":
        "▸ Clips are saved locally; use the Import DaVinci button at the time of generation.",

    # ── HelpBlock — tab Paramètres ────────────────────────────────────────────
    "▸ Clé fal.ai : requise pour générer des vidéos réelles via Seedance 2.0. Sans clé → mode mock.":
        "▸ fal.ai key: required to generate real videos via Seedance 2.0. Without key → mock mode.",
    "▸ Clé Anthropic : requise pour l'assistant Claude (formatage scénario, génération storyboard, optimisation prompts).":
        "▸ Anthropic key: required for the Claude assistant (screenplay formatting, storyboard generation, prompt optimization).",
    "▸ Clé Nano Banana : requise pour la génération de portraits de personnages (page Castings).":
        "▸ Nano Banana key: required for character portrait generation (Cast page).",
    "▸ Dossier de sortie : répertoire local où sont sauvegardés les clips générés.":
        "▸ Output folder: local directory where generated clips are saved.",

    "(durées calées sur le set)":       "(durations conformed to the set)",

    # ── Onboarding / Guide de démarrage ──────────────────────────────────────
    # (Refonte 2026-07-16, maquette validée : une idée par écran — icône
    #  lumineuse, titre, description précise, UN bouton. Vraies captures via
    #  _shot quand assets/onboarding/*.png existent.)
    "Deux clés, cinq minutes : c'est tout ce qu'il faut pour débloquer la génération.":
        "Two keys, five minutes: that's all it takes to unlock generation.",
    "🔑  2 clés":                                "🔑  2 keys",
    "⏳  ≈ 5 minutes":                           "⏳  ≈ 5 minutes",
    "👌  aucune connaissance technique":         "👌  no technical knowledge",
    "GUIDE DE CONFIGURATION DES SERVICES IA":    "AI SERVICES SETUP GUIDE",
    "FAL.AI · VIDÉOS & IMAGES — 1 SUR 3":        "FAL.AI · VIDEOS & IMAGES — 1 OF 3",
    "FAL.AI · VIDÉOS & IMAGES — 2 SUR 3":        "FAL.AI · VIDEOS & IMAGES — 2 OF 3",
    "FAL.AI · VIDÉOS & IMAGES — 3 SUR 3":        "FAL.AI · VIDEOS & IMAGES — 3 OF 3",
    "CLAUDE · SCÉNARIO & STORYBOARD — 1 SUR 3":  "CLAUDE · SCREENPLAY & STORYBOARD — 1 OF 3",
    "CLAUDE · SCÉNARIO & STORYBOARD — 2 SUR 3":  "CLAUDE · SCREENPLAY & STORYBOARD — 2 OF 3",
    "CLAUDE · SCÉNARIO & STORYBOARD — 3 SUR 3":  "CLAUDE · SCREENPLAY & STORYBOARD — 3 OF 3",
    "DERNIÈRE ÉTAPE":                            "FINAL STEP",
    "Créons ton compte fal.ai":                  "Let's create your fal.ai account",
    "Copie ta clé fal.ai":                       "Copy your fal.ai key",
    "Ajoute quelques crédits":                   "Add some credits",
    "Créons ton compte Claude":                  "Let's create your Claude account",
    "Copie ta clé Claude":                       "Copy your Claude key",
    "fal.ai est le service qui génère tes <b>vidéos</b> (Seedance, Kling, Veo…) et tes <b>images</b> (portraits, décors, storyboards).":
        "fal.ai is the service that generates your <b>videos</b> (Seedance, Kling, Veo…) and your <b>images</b> (portraits, sets, storyboards).",
    "La clé API est ton <b>badge d'accès personnel</b> : PANDORA l'utilise pour lancer les générations en ton nom.":
        "The API key is your <b>personal access badge</b>: PANDORA uses it to run generations on your behalf.",
    "fal.ai fonctionne <b>à la consommation, sans abonnement</b> : tu ne paies que ce que tu génères.":
        "fal.ai is <b>pay-as-you-go, no subscription</b>: you only pay for what you generate.",
    "Claude est l'IA qui t'assiste sur le <b>scénario</b>, génère le <b>storyboard</b> et optimise tes <b>prompts vidéo</b>.":
        "Claude is the AI that assists you with the <b>screenplay</b>, generates the <b>storyboard</b> and optimizes your <b>video prompts</b>.",
    "Comme pour fal.ai : une clé personnelle — colle-la ci-dessous, PANDORA s'en souviendra.":
        "Same as fal.ai: a personal key — paste it below, PANDORA will remember it.",
    "Même principe que fal.ai : <b>à la consommation, sans abonnement</b>.":
        "Same principle as fal.ai: <b>pay-as-you-go, no subscription</b>.",
    "Dernière vérification":                     "Final check",
    "Si tu as collé tes deux clés aux étapes précédentes, tout est prêt — vérifie ci-dessous. Tu peux aussi les gérer à tout moment depuis la page <b>Paramètres</b>.":
        "If you pasted your two keys in the previous steps, everything is ready — check below. You can also manage them at any time from the <b>Settings</b> page.",
    "… puis colle la clé copiée ici :":          "… then paste the copied key here:",
    "📋  Coller":                                "📋  Paste",
    "Colle ici ta clé fal.ai (fal_key_…)":       "Paste your fal.ai key here (fal_key_…)",
    "Colle ici ta clé Claude (sk-ant-…)":        "Paste your Claude key here (sk-ant-…)",
    "✅  Clé enregistrée — tu peux passer à l'étape suivante.":
        "✅  Key saved — you can move on to the next step.",
    "✅  Une clé est déjà enregistrée pour ce service.":
        "✅  A key is already saved for this service.",
    "⚠️  Clé enregistrée — mais elle ne ressemble pas à une clé attendue, vérifie au besoin.":
        "⚠️  Key saved — but it doesn't look like an expected key, double-check if needed.",
    "Le champ est vide — copie d'abord la clé, puis colle-la ici.":
        "The field is empty — copy the key first, then paste it here.",
    "Le presse-papiers est vide — copie d'abord la clé sur la page ouverte, puis reviens cliquer ici.":
        "The clipboard is empty — copy the key on the opened page first, then come back and click here.",
    "✅  Clé fal.ai enregistrée":                "✅  fal.ai key saved",
    "○  Clé fal.ai manquante — reviens à l'étape 3":
        "○  fal.ai key missing — go back to step 3",
    "✅  Clé Claude enregistrée":                "✅  Claude key saved",
    "○  Clé Claude manquante — reviens à l'étape 7":
        "○  Claude key missing — go back to step 7",
    # Écran « distributeurs low cost » de l'onboarding (04/10/2026)
    "DISTRIBUTEURS VIDÉO — FACULTATIF": "VIDEO DISTRIBUTORS — OPTIONAL",
    "Tes vidéos jusqu'à deux fois moins cher": "Your videos up to half the price",
    "fal.ai revend Seedance environ <b>deux fois</b> son prix officiel. Ces distributeurs "
    "vendent <b>le même moteur</b> moins cher. C'est facultatif : tu peux aussi le faire "
    "plus tard dans <b>Paramètres → Distribution des vidéos</b>.":
        "fal.ai resells Seedance at about <b>twice</b> its official price. These "
        "distributors sell <b>the same engine</b> for less. It's optional: you can also do "
        "it later in <b>Settings → Video distribution</b>.",
    "Un plan Seedance 2.5 de 30 s en 720p : <b>fal.ai ${fal:.2f}</b> · BytePlus "
    "${byteplus:.2f} HT · Runware ${runware:.2f} · PiAPI ${piapi:.2f}":
        "A 30-second Seedance 2.5 shot in 720p: <b>fal.ai ${fal:.2f}</b> · BytePlus "
        "${byteplus:.2f} excl. VAT · Runware ${runware:.2f} · PiAPI ${piapi:.2f}",
    "🔑  Créer ma clé →": "🔑  Create my key →",
    "Colle ici ta clé BytePlus ModelArk": "Paste your BytePlus ModelArk key here",
    "Colle ici ta clé Runware": "Paste your Runware key here",
    "Colle ici ta clé PiAPI": "Paste your PiAPI key here",
    "🖼️  Images de référence (personnages, moods) : BytePlus et Runware les reçoivent "
    "directement. PiAPI exige son abonnement Creator, ou un compte fal.ai approvisionné qui "
    "sert de relais — sinon les plans avec images passent au distributeur suivant, ou "
    "s'arrêtent avant d'être payés.":
        "🖼️  Reference images (characters, moods): BytePlus and Runware receive them "
        "directly. PiAPI needs its Creator plan, or a funded fal.ai account acting as a "
        "relay — otherwise shots with images move to the next distributor, or stop before "
        "being paid.",
    "✅  Clé enregistrée — {name} passe en tête pour Seedance (modifiable dans Paramètres → "
    "Distribution des vidéos).":
        "✅  Key saved — {name} now comes first for Seedance (editable in Settings → Video "
        "distribution).",
    "✅  Distributeur(s) : {names} — en tête pour Seedance : {first}":
        "✅  Distributor(s): {names} — first for Seedance: {first}",
    "○  Aucun distributeur low cost (facultatif — étape 5)":
        "○  No low-cost distributor (optional — step 5)",
    "Sur la page d'accueil, clique sur <b>« Get started »</b> en haut à droite — connexion avec <b>Google</b> ou <b>GitHub</b>, 30 secondes.":
        "On the home page, click <b>\"Get started\"</b> (top right) — sign in with <b>Google</b> or <b>GitHub</b>, 30 seconds.",
    "Sur la page <b>Keys</b> : clique <b>« + Add key »</b> → nomme-la <b>PANDORA</b> → <b>« Create »</b> → copie la clé <b>fal_key_…</b>":
        "On the <b>Keys</b> page: click <b>\"+ Add key\"</b> → name it <b>PANDORA</b> → <b>\"Create\"</b> → copy the <b>fal_key_…</b> key",
    "Sur la page <b>Billing</b> : clique <b>« Add credits »</b> — <b>$10</b> permettent "
    "quelques essais : environ <b>3 vidéos</b> Seedance 2.0 de 10 s en 720p (≈ $3 la vidéo "
    "chez fal.ai). L'étape suivante montre comment payer moins cher.":
        "On the <b>Billing</b> page: click <b>\"Add credits\"</b> — <b>$10</b> allows a few "
        "tries: about <b>3 videos</b> with Seedance 2.0, 10 s in 720p (≈ $3 per video on "
        "fal.ai). The next step shows how to pay less.",
    "Sur <b>platform.claude.com</b> : clique <b>« Continuer avec Google »</b> (ou avec ton adresse e-mail) — la page est en français.":
        "On <b>platform.claude.com</b>: click <b>\"Continue with Google\"</b> (or with your email address).",
    "Sur la page <b>API Keys</b> : clique <b>« Create Key »</b> → nomme-la <b>PANDORA</b> → <b>« Create Key »</b> → copie la clé <b>sk-ant-…</b>":
        "On the <b>API Keys</b> page: click <b>\"Create Key\"</b> → name it <b>PANDORA</b> → <b>\"Create Key\"</b> → copy the <b>sk-ant-…</b> key",
    "Sur la page <b>Billing</b> : clique <b>« Add to credit balance »</b> — <b>$5</b> suffisent largement : des <b>centaines d'opérations</b> (scénario, storyboard — $0.01 à $0.05 l'opération).":
        "On the <b>Billing</b> page: click <b>\"Add to credit balance\"</b> — <b>$5</b> is more than enough: <b>hundreds of operations</b> (screenplay, storyboard — $0.01 to $0.05 each).",
    "✅  Tu pourras rouvrir ce guide à tout moment depuis <b>Paramètres → Aide API</b>. Et sans clés, PANDORA reste entièrement explorable en mode simulation.":
        "✅  You can reopen this guide at any time from <b>Settings → API Help</b>. And without keys, PANDORA remains fully explorable in simulation mode.",
    "💡  <b>Aucune clé requise pour essayer</b> — PANDORA fonctionne en mode simulation sans clé. Tu peux tout explorer et revenir configurer les clés plus tard depuis <b>Paramètres</b>.":
        "💡  <b>No key required to try</b> — PANDORA runs in simulation mode without keys. You can explore everything and come back to set up the keys later from <b>Settings</b>.",
    "⚠️  La clé ne s'affiche qu'une seule fois — copie-la tout de suite.":
        "⚠️  The key is shown only once — copy it right away.",
    "🔒  Si Claude ne répond pas : désactive ton VPN — certains serveurs VPN sont bloqués par l'API.":
        "🔒  If Claude doesn't respond: disable your VPN — some VPN servers are blocked by the API.",
    "Commencer la configuration →":              "Start the setup →",
    "Aller aux Paramètres →":                    "Go to Settings →",
    "▶  Tutoriel vidéo":                         "▶  Video tutorial",
    "🌐  Ouvrir fal.ai →":                       "🌐  Open fal.ai →",
    "🔑  Ouvrir la page Keys →":                 "🔑  Open the Keys page →",
    "💳  Ouvrir la page Billing →":              "💳  Open the Billing page →",
    "🌐  Ouvrir platform.claude.com →":          "🌐  Open platform.claude.com →",
    "🔑  Ouvrir la page API Keys →":             "🔑  Open the API Keys page →",
    "Guide de démarrage - PANDORA":              "Getting Started - PANDORA",
    "Passer":                                    "Skip",
    "Ne plus afficher ce message":               "Don't show this again",

    # ── Splash / Projet ───────────────────────────────────────────────────────
    "PROJETS RÉCENTS - CINÉMA":                  "RECENT PROJECTS - CINEMA",
    "Nouveau projet PANDORA":                    "New PANDORA project",
    "Mon Film":                                  "My Film",
    "Choisir...":                                "Choose...",
    "Créer le projet":                           "Create project",

    # ── Mise à jour ───────────────────────────────────────────────────────────
    "Mise à jour":                               "Update",
    "PANDORA est à jour.":                       "PANDORA is up to date.",
    "Vérifier les mises à jour":                 "Check for updates",

    # ── Financement ───────────────────────────────────────────────────────────
    "Finance le developpement":                  "Fund development",
    "Financer le développement":                 "Fund development",
    "Choisissez votre moyen de soutenir le developpement de PANDORA :":
        "Choose how to support PANDORA's development:",
    "Cryptomonnaie":                             "Cryptocurrency",
    "Bientôt disponible...":                     "Coming soon...",
    "Bientôt disponible… (Prochaine version)":   "Coming soon… (Next version)",

    # ── Page Scénario — manquants ─────────────────────────────────────────────
    "Proposer un arrangement":                   "Propose an arrangement",
    "Mise en page PANDORA":                      "PANDORA Layout",
    "Session de co-écriture":                    "Co-writing session",
    "Appliquer les suggestions":                 "Apply suggestions",
    "DIALOGUE AVEC CLAUDE":                      "DIALOGUE WITH CLAUDE",
    "VOTRE INSTRUCTION":                         "YOUR INSTRUCTION",
    "Envoyer à Claude":                          "Send to Claude",
    "Mise en page PANDORA — Aperçu":             "PANDORA Layout — Preview",
    "Mise en page PANDORA terminée":             "PANDORA layout complete",
    "Aucun scénario détecté.":                   "No screenplay detected.",
    "Remplacer le texte":                        "Replace text",
    "Comment souhaitez-vous procéder ?":         "How would you like to proceed?",
    "Identifier les personnages":                "Identify characters",
    "Identifier les décors":                     "Identify locations",
    "Identifier les accessoires":                "Identify props",
    "Identifier les véhicules":                  "Identify vehicles",
    "Identifier la HMC":                         "Identify HMC",
    "Identifier et générer les images":          "Identify and generate images",
    "Claude analyse le scénario...":             "Claude is analyzing the screenplay...",
    "Aucun élément détecté dans le scénario.":   "No elements detected in the screenplay.",
    "Générer — Personnages depuis le scénario":  "Generate — Characters from screenplay",
    "Générer — Décors depuis le scénario":       "Generate — Locations from screenplay",
    "Générer — Accessoires depuis le scénario":  "Generate — Props from screenplay",
    "Générer — HMC depuis le scénario":          "Generate — HMC from screenplay",
    "Générer — Véhicules depuis le scénario":    "Generate — Vehicles from screenplay",
    "Générer — Découpage Storyboard":            "Generate — Storyboard Breakdown",
    "Générer characters":                        "Generate characters",
    "Générer les décors":                        "Generate locations",
    "Générer les accessoires":                   "Generate props",
    "Générer la HMC":                            "Generate HMC",
    "Générer les véhicules":                     "Generate vehicles",
    "Générer le storyboard":                     "Generate storyboard",
    "Construit le storyboard depuis le découpage — ou le scénario":
        "Builds the storyboard from the breakdown — or the screenplay",
    "Analyse en cours...":                       "Analyzing...",
    "L'analyse apparaît ici au fil de la génération...":
        "Analysis will appear here as it generates...",
    "Arrangement — Analyse":                     "Arrangement — Analysis",
    "Studio de Création — Co-écriture avec Claude":
        "Creation Studio — Co-writing with Claude",
    "Glissez-déposez des images ou cliquez pour en ajouter":
        "Drag and drop images or click to add",
    "Soumettez un scénario avec scènes, personnages et dialogues pour que j'en génère la mise en page PANDORA.":
        "Submit a screenplay with scenes, characters and dialogue so I can generate the PANDORA layout.",

    # ── Page Storyboard — manquants ───────────────────────────────────────────
    "Storyboard — Planification plan par plan":  "Storyboard — Shot-by-shot planning",
    "Aucun découpage pour ce projet.":           "No breakdown for this project.",
    "Génère un découpage depuis l'onglet Scénario.":
        "Generate a breakdown from the Screenplay tab.",
    "Aucun découpage pour ce projet.\n\nGénère un découpage depuis le Conducteur.":
        "No breakdown for this project.\n\nGenerate a breakdown from the Rundown.",
    "Aucun plan dans ce découpage.\n\nClique ＋ Ajouter un plan pour créer un plan manuellement.":
        "No shot in this breakdown.\n\nClick ＋ Add a shot to create one manually.",

    # ── Page Castings — manquants ─────────────────────────────────────────────
    "Aucun personnage.":                         "No characters.",
    "Cliquez sur Créer un personnage pour commencer.":
        "Click Create a character to get started.",
    "Inspiration — Claude enrichit le prompt":   "Inspiration — Claude enriches the prompt",
    "Génération d'idées":                        "Idea generation",
    "Générer portrait":                          "Generate portrait",
    "Supprimer le fond":                         "Remove background",
    "Avertissement de prompt":                   "Prompt warning",

    # ── Pages éléments — manquants ────────────────────────────────────────────
    "Catégories : Toutes":                       "Categories: All",
    "Aucun décor.":                              "No locations.",
    "Aucun accessoire.":                         "No props.",
    "Cliquez sur Créer un décor pour commencer.":
        "Click Create a location to get started.",
    "Cliquez sur Créer un accessoire pour commencer.":
        "Click Create a prop to get started.",
    "HMC — Habillage - Maquillage - Coiffure":   "HMC — Costume - Makeup - Hair",
    "Véhicule — Parc automobile":                "Vehicles — Fleet",
    "Véhicule — Parc automobile _transport":     "Vehicles — Fleet",

    # ── Page Image & Son — manquants ──────────────────────────────────────────
    "Réglages techniques":                       "Technical settings",

    # ── Page Doublage — manquants ─────────────────────────────────────────────
    "Doublage & Synthèse vocale IA":             "Dubbing & AI Voice Synthesis",
    "Prochainement — Intégration audio multi-personnages":
        "Coming soon — Multi-character audio integration",
    "TEXTE À SYNTHÉTISER":                       "TEXT TO SYNTHESIZE",
    "VOIX DISPONIBLES":                          "AVAILABLE VOICES",
    "VOIX ASSIGNÉES AUX PERSONNAGES":            "VOICES ASSIGNED TO CHARACTERS",
    "Clonage de voix — FS-TTS":                  "Voice cloning — FS-TTS",
    "Générer des voix à partir d'échantillons personnalisés...":
        "Generate voices from custom samples...",
    "Aucun fichier généré.":                     "No files generated.",

    # ── AI Studio — manquants ─────────────────────────────────────────────────
    "Générer depuis Storyboard":                 "Generate from Storyboard",
    "Modifier des clips":                        "Edit clips",
    "Vidéothèque":                               "Video Library",

    # ── Studio IA — Musique IA + Image IA (2026-06-15) ────────────────────────
    "Musique IA":                                "AI Music",
    "Image IA":                                  "AI Image",
    "Compose la musique de tes scènes : score instrumental ou chanson "
    "avec paroles, via les meilleurs moteurs de fal.ai.":
        "Compose the music for your scenes: instrumental score or song with "
        "lyrics, via the best fal.ai engines.",
    "MOTEUR DE GÉNÉRATION":                      "GENERATION ENGINE",
    "STYLE / DESCRIPTION":                       "STYLE / DESCRIPTION",
    "PAROLES (optionnel)":                       "LYRICS (optional)",
    "Décris la musique (en anglais de préférence). "
    "Ex. « epic orchestral score, slow build, strings and brass, cinematic, tense »":
        "Describe the music (preferably in English). "
        "E.g. « epic orchestral score, slow build, strings and brass, cinematic, tense »",
    "Paroles à chanter. Laisse vide pour un morceau instrumental.":
        "Lyrics to sing. Leave empty for an instrumental track.",
    "Générer la musique":                        "Generate music",
    "Décris d'abord la musique à générer.":      "Describe the music to generate first.",
    "Ouvre le dossier des musiques générées.":   "Opens the generated music folder.",

    # ── Plan des décors (vue de dessus, Mise en scène / Plan de feu) ───────────
    "Plan des décors":                           "Set floor plans",
    "— vus de dessus, synchronisés avec Mise en scène et Plan de feu":
        "— top-down, synced with Staging and Lighting plan",
    "Générer les plans manquants":               "Generate missing plans",
    "à générer":                                 "to generate",
    "Génération…":                               "Generating…",
    "Cliquer pour agrandir et modifier le plan": "Click to enlarge and edit the plan",
    "Créer une variation (calée sur l'ensemble)": "Create a variation (matched to the overview)",
    "Importer une image":                        "Import an image",
    "Importer un plan d'architecte":             "Import a floor plan",
    "Variation du plan":                         "Floor plan variation",
    "Variation du plan…":                        "Floor plan variation…",
    "Configure ta clé fal.ai dans Paramètres pour générer une variation.":
        "Set your fal.ai key in Settings to generate a variation.",
    "La variation n'a pas pu être générée (clé fal.ai ? réseau ?).":
        "The variation could not be generated (fal.ai key? network?).",
    # Bouton « Créer le plan du décor » (fiche décor) + clic direct sur une
    # vignette « à générer » (2026-07-31).
    "▦  Créer le plan du décor":                 "▦  Create the set floor plan",
    "Créer le plan du décor":                    "Create the set floor plan",
    "Plan en cours…":                            "Generating plan…",
    "Générer le plan d'architecte du décor (vu de dessus) — utilisé par la Mise en scène et le Plan de feu":
        "Generate the set's architect floor plan (top-down view) — used by Staging and the Lighting plan",
    "Décris d'abord le décor pour générer son plan.":
        "Describe the set first to generate its floor plan.",
    "Génération du plan vu de dessus…":          "Generating the top-down floor plan…",
    "Mode mock : aucun plan généré (clé fal.ai absente)":
        "Mock mode: no floor plan generated (fal.ai key missing)",
    "Plan du décor généré ✓ — visible dans « Plan des décors » (page Décors)":
        "Set floor plan generated ✓ — shown in “Set floor plans” (Sets page)",
    "Cliquer pour générer le plan d'architecte (vu de dessus)":
        "Click to generate the architect floor plan (top-down view)",
    "génération…":                               "generating…",
    "Configure ta clé fal.ai dans Paramètres pour générer le plan.":
        "Set your fal.ai key in Settings to generate the floor plan.",
    "Le plan n'a pas pu être généré (clé fal.ai ? réseau ?).":
        "The floor plan could not be generated (fal.ai key? network?).",

    # ── Fenêtre « Générer depuis le scénario » : validation explicite ─────────
    "✓  OK":                                     "✓  OK",
    "✕  Arrêter":                                "✕  Stop",

    # ── Sections repliables des fiches d'élément (2026-07-31) ────────────────
    "🖼  Références visuelles":                  "🖼  Visual references",
    "⚙  Réglages de génération":                 "⚙  Generation settings",
    "🎨  Contrôles créatifs":                    "🎨  Creative controls",

    # ── Style repris de la note de réalisation (2026-07-31) ───────────────────
    "📝  Style de la note de réalisation":       "📝  Style from the director's note",
    "Reprend le STYLE VISUEL écrit dans la note de réalisation (page Scénario). Relu à chaque génération : modifier la note change le style.":
        "Uses the VISUAL STYLE written in the director's note (Screenplay page). "
        "Re-read at every generation: editing the note changes the style.",
    "Aucun style visuel dans la note de réalisation — écris-le dans la page Scénario.":
        "No visual style in the director's note — write it in the Screenplay page.",

    # ── Atelier 7 vues (onglet « 7 vues » de la partie Décors, 2026-07-31) ─────
    "7 vues":                                    "7 views",
    "Atelier 7 vues":                            "7-view workshop",
    "Vraies rotations de caméra autour d'un décor : les six vues sont recalculées depuis l'image d'ensemble, puis écrites sur les vues de la pièce (page Décors, storyboard, Mise en scène).":
        "True camera rotations around a set: the six views are recomputed from the master image, then written to the room's views (Sets page, storyboard, Staging).",
    "Pièce / décor":                             "Room / set",
    "Moteur":                                    "Engine",
    "Multi-angles (Qwen)":                       "Multi-angle (Qwen)",
    "Orbite 360° (Seedance)":                    "360° orbit (Seedance)",
    "Panorama 360° (Hunyuan World)":             "360° panorama (Hunyuan World)",
    "6 vues par angles caméra numériques · ~0,04 $/vue · plafond approché (contre-plongée)":
        "6 views from numeric camera angles · ~$0.04/view · ceiling approximated (low-angle)",
    "1 vidéo orbitale 720p × 8 s (~2,40 $) → 4 faces murales · Sol/Plafond non couverts":
        "1 orbital video 720p × 8 s (~$2.40) → 4 wall faces · Floor/Ceiling not covered",
    "1 panorama (~0,10 $) → 6 vues reprojetées en LOCAL, géométrie garantie":
        "1 panorama (~$0.10) → 6 views reprojected LOCALLY, guaranteed geometry",
    "Zoom":                                      "Zoom",
    "0 = très large (tout le mur) · 5 = moyen · 10 = serré":
        "0 = very wide (whole wall) · 5 = medium · 10 = tight",
    "Générer les vues":                          "Generate views",
    "Générer les 4 faces":                       "Generate the 4 faces",
    "Plan d'ensemble (source)":                  "Master view (source)",
    "Les 6 vues dérivées":                       "The 6 derived views",
    "Aucun décor avec une image.\nGénère d'abord un décor dans l'onglet Standard.":
        "No set with an image.\nGenerate a set first in the Standard tab.",
    # Onglets de la partie Décors + visualiseur plein écran (2026-07-31)
    "Standard":                                  "Standard",
    "Avancé":                                    "Advanced",
    "Cliquer pour voir en grand":                "Click to view full size",
    "Plan d'ensemble":                           "Master view",
    "Panorama 360°":                             "360° panorama",
    "Aucune image à afficher":                   "No image to display",
    "Image illisible":                           "Unreadable image",
    "Avant":                                     "Front",
    "Arrière":                                   "Back",
    "Gauche":                                    "Left",
    "Droite":                                    "Right",
    "Sol":                                       "Floor",
    "Plafond":                                   "Ceiling",
    "Mode mock : configure ta clé fal.ai dans Paramètres pour générer les vues.":
        "Mock mode: set your fal.ai key in Settings to generate the views.",
    "Génération des vues…":                      "Generating views…",
    "Mode mock : aucune vue générée (clé fal.ai absente)":
        "Mock mode: no view generated (fal.ai key missing)",
    "panorama 360° conservé sur la pièce":       "360° panorama kept on the room",
    "vidéo d'orbite conservée sur la pièce":     "orbit video kept on the room",
    "✓ {n} vue(s) écrite(s) sur la pièce.":      "✓ {n} view(s) written to the room.",
    "Les vues manquantes gardent leur image actuelle.":
        "Missing views keep their current image.",

    # ── Mise en scène / Plan de feu — outils & projecteurs (2026-06-16) ────────
    "Déplacer":                                  "Move",
    "Rotation":                                  "Rotate",
    "Tout supprimer":                            "Delete all",
    "Tout supprimer du plan ? Cette action est irréversible.":
        "Clear everything from the plan? This cannot be undone.",
    "Rien à supprimer sur ce plan.":             "Nothing to delete on this plan.",
    "Raccourci : R":                             "Shortcut: R",
    "Choisir un projecteur":                     "Choose a fixture",
    "Famille":                                   "Family",
    "Modèle":                                    "Model",
    "Rôle :":                                    "Role:",
    "Nom affiché (laisser vide = modèle)":       "Display name (empty = model)",
    "Valider":                                   "Confirm",
    "Synchroniser la mise en scène":             "Sync staging",
    "Synchroniser le plan de feu":               "Sync lighting plan",
    # ── Mise en scène / Plan de feu — sélecteur de plan + synchro (2026-06-17) ─
    "Plan du décor :":                           "Set plan:",
    "Auto (décor du plan)":                      "Auto (shot's set)",
    "Aucun plan (vide)":                         "No plan (empty)",
    "(décor sans nom)":                          "(unnamed set)",
    "Modifier le projecteur":                    "Edit fixture",
    # ── Réglages du projecteur (intensité, température, teinte…) ───────────────
    "Réglages du projecteur":                    "Fixture settings",
    "Projecteur":                                "Fixture",
    "Intensité":                                 "Intensity",
    "Température":                               "Color temperature",
    "Teinte":                                    "Hue",
    "Saturation":                                "Saturation",
    "Correction vert / magenta":                 "Green / magenta correction",
    "Gélatine":                                  "Gel",
    "Faisceau":                                  "Beam",
    "fixe":                                      "fixed",
    # ── Réglages projecteur : hauteur, inclinaison, louver, on/off, effets ─────
    "Hauteur":                                   "Height",
    "Hauteur caméra":                            "Camera height",
    "Hauteur (ex : 1,7 m) :":                    "Height (e.g. 1.7 m):",
    "Configure ta clé fal.ai dans Paramètres pour générer les moods.":
        "Set your fal.ai key in Settings to generate moods.",
    "Inclinaison":                               "Tilt",
    "Louver / nid d'abeille (faisceau resserré)": "Louver / egg-crate (tighter beam)",
    "Effet dynamique":                           "Dynamic effect",
    "Éteindre le projecteur":                    "Turn fixture off",
    "Allumer le projecteur":                     "Turn fixture on",
    "Hauteur de la caméra":                      "Camera height",
    "Hauteur (m) :":                             "Height (m):",
    # ── Copier la mise en scène / le plan de feu d'un autre plan ──────────────
    "Copier le plan de feu d'un autre plan":     "Copy the lighting plan from another shot",
    "Copier la mise en scène d'un autre plan":   "Copy the staging from another shot",
    "(aucun autre plan)":                        "(no other shot)",
    "Copier":                                    "Copy",
    "Mise en scène copiée":                      "Staging copied",
    "Plan de feu copié":                         "Lighting plan copied",
    "Dupliquer le plan":                         "Duplicate shot",
    "Changer le plan du décor":                  "Change the set plan",
    "Cliquer pour agrandir":                     "Click to enlarge",
    "Cliquer pour fermer":                       "Click to close",
    "Aucun effet":                               "No effect",
    "Bougie":                                    "Candle",
    "Feu / flammes":                             "Fire / flames",
    "Téléviseur":                                "Television",
    "Orage / éclairs":                           "Storm / lightning",
    "Gyrophare":                                 "Police beacon",
    "Paparazzi":                                 "Paparazzi",
    "Pulsation":                                 "Pulse",
    "Club / disco":                              "Club / disco",
    "Stroboscope":                               "Strobe",
    "Feux d'artifice":                           "Fireworks",
    "Enregistré ✓":                              "Saved ✓",
    "Sauvegarder le scénario":                   "Save the screenplay",
    "Ouvrir un scénario":                        "Open a screenplay",
    "Police":                                    "Font",
    "Gras":                                      "Bold",
    "Italique":                                  "Italic",
    "Souligner":                                 "Underline",
    "Aligner à gauche":                          "Align left",
    "Centrer":                                   "Center",
    "Aligner à droite":                          "Align right",
    "Plein écran":                               "Full screen",
    "Sauvegarder le storyboard":                 "Save the storyboard",
    "Ouvrir un storyboard":                      "Open a storyboard",
    "Ajouter acteur":                            "Add actor",
    "Ajouter un acteur":                         "Add an actor",
    "Placer la caméra ici":                      "Place camera here",
    "Placer ou déplacer la caméra":              "Place or move the camera",
    "Créer un projecteur":                       "Create a light",
    "Hauteur cam.":                              "Cam. height",
    "RÉGLAGES":                                  "SETTINGS",
    "Ouvrir ou fermer les réglages du plateau":  "Open or close the stage settings",
    "Mode couleur":                              "Color mode",
    "Vert / Magenta":                            "Green / magenta",
    "Optique / accessoire":                      "Optic / accessory",
    "Angle effectif":                            "Effective angle",
    "Groupes de pixels":                         "Pixel groups",
    "Effet":                                     "Effect",
    # ── Doublage : dialogues depuis le storyboard ─────────────────────────────
    "Depuis le storyboard — dialogues à doubler": "From the storyboard — lines to dub",
    "Charger les dialogues":                     "Load dialogue lines",
    "Sélectionne des plans puis « Charger les dialogues ».":
        "Select shots then « Load dialogue lines ».",
    "Charge cette réplique dans le champ texte pour la doubler.":
        "Load this line into the text field to dub it.",
    # ── Modifier des clips : message de conversion vidéo ──────────────────────
    "Conversion avant envoi":                    "Conversion before sending",
    "Ce(s) clip(s) seront convertis en H.264 PROGRESSIF (1080p max) avant l'envoi au moteur — désentrelacés si besoin, pour éviter les problèmes de trames :":
        "This/these clip(s) will be converted to PROGRESSIVE H.264 (1080p max) before sending to the engine — deinterlaced if needed, to avoid field/frame issues:",
    "Pour la MEILLEURE qualité, exporte plutôt tes clips depuis ton logiciel de montage en H.264 progressif, 1080p maximum — c'est le format adapté à tous les moteurs de génération.":
        "For BEST quality, export your clips from your editing software in progressive H.264, 1080p maximum — that is the format suited to every generation engine.",
    "Continuer avec la conversion automatique (FFmpeg) ?":
        "Continue with automatic conversion (FFmpeg)?",
    "Élément":                                   "Element",
    "Élément du décor":                          "Set element",
    "Nom :":                                     "Name:",
    "Pivoter à gauche":                          "Rotate left",
    "Pivoter à droite":                          "Rotate right",
    "Supprimer la sélection":                    "Delete selection",
    "Synchronisation":                           "Synchronize",
    "Synchroniser les décors (storyboard → plans)":
        "Sync sets (storyboard → plans)",
    "Synchroniser les décors (storyboard → plateau)":
        "Sync sets (storyboard → stage)",
    "Synchroniser le plateau complet → storyboard":
        "Sync the complete stage → storyboard",
    "Reconstruire caméra et acteurs depuis le storyboard":
        "Rebuild camera and actors from the storyboard",
    "Synchroniser la mise en scène → storyboard":
        "Sync staging → storyboard",
    "Synchroniser le storyboard → mise en scène":
        "Sync storyboard → staging",
    "Synchroniser le plan de feu → storyboard":
        "Sync lighting plan → storyboard",
    "Aucun plan dans le storyboard.":            "No shot in the storyboard.",
    "Reconstruire la mise en scène de tous les plans depuis le storyboard ?\n"
    "Les placements actuels (acteurs, caméra) seront remplacés.":
        "Rebuild the staging of every shot from the storyboard?\n"
        "The current placements (actors, camera) will be replaced.",
    "Mise en scène reconstruite depuis le storyboard.":
        "Staging rebuilt from the storyboard.",
    "Décors synchronisés depuis le storyboard.":
        "Sets synced from the storyboard.",
    "Mise en scène synchronisée vers le storyboard.":
        "Staging synced to the storyboard.",
    "Plan de feu synchronisé vers le storyboard.":
        "Lighting plan synced to the storyboard.",
    "Plateau synchronisé vers le storyboard.":
        "Stage synced to the storyboard.",
    "Nom du plan":                               "Shot name",
    # Profondeur de champ (colonne Storyboard, 2026-07-25)
    "P. de champ":                               "DoF",
    "Profondeur de champ":                       "Depth of field",
    "Très courte":                               "Very shallow",
    "Courte":                                    "Shallow",
    "Moyenne":                                   "Moderate",
    "Grande":                                    "Deep",
    "Hyperfocale":                               "Hyperfocal",
    # Menu contextuel des vignettes de projet (clic droit)
    "Renommer":                                  "Rename",
    "Dupliquer":                                 "Duplicate",
    "Dupliquer le projet":                       "Duplicate project",
    "Nom de la copie :":                         "Name of the copy:",
    "Duplication impossible":                    "Duplication failed",
    "La copie du dossier du projet a échoué.":   "Copying the project folder failed.",
    "Projet ouvert":                             "Project open",
    "Ce projet est actuellement ouvert. Ouvrez un autre projet avant de le supprimer.":
        "This project is currently open. Open another project before deleting it.",
    "Supprimer le projet":                       "Delete project",
    "Par défaut, le projet est seulement retiré de la liste : son dossier reste sur le disque et peut être rouvert.":
        "By default the project is only removed from the list: its folder stays on "
        "disk and can be reopened.",
    "Supprimer aussi les fichiers du disque (irréversible)":
        "Also delete the files from disk (irreversible)",
    "Confirmation définitive":                   "Final confirmation",
    "Le dossier du projet et TOUT son contenu (scénario, storyboard, images, clips) seront définitivement supprimés. Confirmer ?":
        "The project folder and ALL its contents (screenplay, storyboard, images, "
        "clips) will be permanently deleted. Confirm?",
    "Suppression incomplète":                    "Incomplete deletion",
    "Le projet a été retiré de la liste, mais son dossier n'a pas pu être supprimé.":
        "The project was removed from the list, but its folder could not be deleted.",
    "Fermez ou changez de projet pour le supprimer":
        "Close or switch project to delete it",
    "Modifier le prompt":                        "Edit the prompt",
    "Ce prompt est automatiquement traduit en anglais avant la génération de la vidéo. "
    "Vous pouvez l'éditer ici dans votre langue de travail.":
        "This prompt is automatically translated to English before the video is generated. "
        "You can edit it here in your working language.",
    "Générer les décors + plan":                 "Generate sets + plan",
    "Mise en page PANDORA":                      "PANDORA layout",
    "◈  Mettre dans « Mise en page PANDORA »":    "◈  Put into « PANDORA layout »",

    # ── Draw-to-Video (Modifier des clips) ─────────────────────────────────────
    "Dessiner sur la vidéo":                     "Draw on the video",
    "Dessiner sur la vidéo — Draw-to-Video":     "Draw on the video — Draw-to-Video",
    "Dessin Draw-to-Video":                      "Draw-to-Video sketch",
    "Dessin Draw-to-Video — interprété par l'IA, jamais envoyé tel quel au modèle":
        "Draw-to-Video sketch — interpreted by the AI, never sent as-is to the model",
    "Time Code :":                               "Timecode:",
    "Comment ça marche : choisis l'instant, puis dessine des repères (flèches, "
    "cercles…) pour indiquer CE QUI change et OÙ. À la validation, l'IA (Claude "
    "Vision) lit ton dessin ET ton texte, puis traduit ton intention en consigne "
    "précise pour le moteur vidéo. Le clip part PROPRE : tes traits ne sont "
    "jamais envoyés et n'apparaîtront pas dans la vidéo. Dans le prompt, décris "
    "simplement ton intention en t'appuyant sur tes repères (ex. « les flèches "
    "indiquent la nouvelle position des personnages »).":
        "How it works: pick the moment, then draw markers (arrows, circles…) to show "
        "WHAT changes and WHERE. On confirm, the AI (Claude Vision) reads your sketch "
        "AND your text, then turns your intent into a precise instruction for the video "
        "engine. The clip is sent CLEAN: your strokes are never sent and won't appear "
        "in the video. In the prompt, simply describe your intent using your markers "
        "(e.g. \"the arrows show the characters' new positions\").",
    "Gomme":                                     "Eraser",
    "Effacer":                                   "Clear",
    "Choisir une référence visuelle":            "Choose a visual reference",
    "Ajouter des images de référence":           "Add reference images",
    "Générer depuis les images de référence":    "Generate from reference images",
    "Notice audio":                              "Audio notice",
    "Prise de vue réelle":                       "Real footage",
    "Action de la caméra":                       "Camera action",
    "Améliorer le prompt":                       "Improve prompt",
    "Analyser le prompt":                        "Analyze prompt",
    "Vidéothèque — Bibliothèque des vidéos générées":
        "Video Library — Generated videos library",
    "Aucune vidéo générée dans ce projet.":      "No videos generated in this project.",
    "Lancez une génération depuis l'onglet Storyboard ou « Modifier des clips ».":
        "Start a generation from the Storyboard tab or 'Edit clips'.",
    "COHÉRENCE VISUELLE — maintenu":             "VISUAL CONSISTENCY — maintained",
    "Importer des fichiers vidéo":               "Import video files",
    "Décris la modification souhaitée...":       "Describe the desired edit...",
    "Décrivez précisément la scène à générer...": "Describe the scene to generate precisely...",
    "Sélection 2.0 (recommandé)":                "Selection 2.0 (recommended)",
    "Activer le rendu réaliste (ex: 8k, IMAX, grain argentique, ultra-réaliste, photo, etc.). Utile pour le rendu cinéma.":
        "Enable realistic rendering (e.g. 8K, IMAX, film grain, ultra-realistic, photo). Useful for cinema rendering.",

    # ── Page Paramètres — manquants ───────────────────────────────────────────
    "APPARENCE":                                 "APPEARANCE",
    "Sombre":                                    "Dark",
    "Clair":                                     "Light",
    "Test ffal.ai API":                          "Test fal.ai API",

    # ── Dialog Contact — manquants ────────────────────────────────────────────
    "Contactez-nous":                            "Contact us",
    "Communauté WhatsApp":                       "WhatsApp Community",
    "Rejoindre":                                 "Join",
    "Avis / suggestion — objet : Avis":          "Feedback — subject: Feedback",
    "Donnez votre avis, partagez vos idées et impressions.":
        "Share your feedback, ideas and impressions.",
    "Charte d'utilisation":                      "Terms of use",

    # ── Chips créatifs (creative_panel.py) ───────────────────────────────────
    "Éclairage":                    "Lighting",
    "Météo":                        "Weather",
    "Époque":                       "Era",
    "Photoréaliste":                "Photorealistic",
    "Néon":                         "Neon",
    "Héroïque":                     "Heroic",
    "Mystérieux":                   "Mysterious",
    "Épique":                       "Epic",
    "Crépuscule":                   "Dusk",
    "Ensoleillé":                   "Sunny",
    "Abandonné":                    "Abandoned",
    "Animé":                        "Animated",
    "Métal":                        "Metal",
    "Abîmé":                        "Worn",
    "Détail":                       "Detail",
    "Années 80":                    "80s",
    "Années 70":                    "70s",
    "Médiéval":                     "Medieval",
    "Endommagé":                    "Damaged",
    "Modifié":                      "Modified",
    "Chromé":                       "Chrome",
    "Rouillé":                      "Rusty",
    "Cinématique":                  "Cinematic",
    "Émotionnel":                   "Emotional",
    "↺  Réinitialiser":             "↺  Reset",

    # ── Sliders créatifs ─────────────────────────────────────────────────────
    "RÉALISATION":                  "EXECUTION",
    "Interprétation":               "Interpretation",
    "Littéral":                     "Literal",
    "Lumière":                      "Light",
    "Contrastée":                   "Contrasted",
    "FIDÉLITÉ":                     "FIDELITY",
    "Cohérence":                    "Consistency",
    "ESTHÉTIQUE":                   "AESTHETIC",
    "Stylisé":                      "Stylized",
    "Épurée":                       "Minimalist",
    "Désaturé":                     "Desaturated",
    "Éclatant":                     "Vibrant",
    "Tolérance":                    "Tolerance",
    "  Contrôles créatifs":         "  Creative controls",
    "  Liberté créative":           "  Creative freedom",
    "⚙  Contrôles créatifs    ":    "⚙  Creative controls    ",
    "Expérimental  —  Liberté créative maximale":
        "Experimental  —  Maximum creative freedom",
    "Très libre  —  Interprétation artistique affirmée":
        "Very free  —  Expressive artistic interpretation",
    "Libre  —  Grande liberté créative":
        "Free  —  Great creative freedom",
    "Créatif  —  Interprétation libre du prompt":
        "Creative  —  Free prompt interpretation",
    "Souple  —  Interprétation nuancée du prompt":
        "Flexible  —  Nuanced prompt interpretation",
    "Équilibré  —  Latitude artistique raisonnable":
        "Balanced  —  Reasonable artistic latitude",
    "Fidèle  —  Légère latitude sur les détails mineurs":
        "Faithful  —  Slight latitude on minor details",
    "Précis  —  Respecte strictement le prompt":
        "Precise  —  Strictly follows the prompt",
    "Strict  —  Composition précise et contrôlée":
        "Strict  —  Precise and controlled composition",
    "Très strict  —  Reproduction fidèle, sans interprétation":
        "Very strict  —  Faithful reproduction, no interpretation",

    # ── Panneau DaVinci ───────────────────────────────────────────────────────
    "— Non connecté":               "— Not connected",
    "Bridge installé ✓":            "Bridge installed ✓",
    "Échec installation":           "Installation failed",
    "Connecté":                     "Connected",
    "✓ Connecté":                   "✓ Connected",
    "Non connecté":                 "Not connected",
    "DaVinci non connecté":         "DaVinci not connected",

    # ── Dialog Mood / Aperçu ─────────────────────────────────────────────────
    "Recharger le prompt depuis les données du plan":
        "Reload prompt from shot data",
    "✦  Générer une variation":     "✦  Generate a variation",
    "Génération du Mood…":          "Generating Mood…",
    "Aucun Mood disponible\n\nCliquez sur  ✦  Générer une variation  pour créer le premier":
        "No Mood available\n\nClick  ✦  Generate a variation  to create the first one",

    # ── Dialog arrangement (session) ─────────────────────────────────────────
    "Minimal — uniquement ce qui est demandé, rien d'autre":
        "Minimal — only what is asked, nothing more",
    "Précis — modifie exactement les zones indiquées":
        "Precise — modifies exactly the indicated areas",
    "Ciblé — suit l'instruction, affine légèrement le style dans la zone":
        "Targeted — follows the instruction, slightly refines the style in the area",
    "Créatif — enrichit et reformule, retouche les passages adjacents":
        "Creative — enriches and rephrases, touches up adjacent passages",
    "Libre — réécrit dans son style, transforme le rythme et l'écriture":
        "Free — rewrites in its own style, transforms the rhythm and writing",
    "☁  Studio de Création — Co-écriture avec Claude":
        "☁  Creation Studio — Co-writing with Claude",
    "Remplace le scénario de l'éditeur par la version co-écrite avec Claude":
        "Replace the editor's screenplay with the co-written version",
    "Remplace le conducteur de l'éditeur par la version co-écrite avec Claude":
        "Replace the editor's rundown with the co-written version",
    "Copier le scénario remanié dans le presse-papier":
        "Copy the revised screenplay to clipboard",
    "Copier le conducteur remanié dans le presse-papier":
        "Copy the revised rundown to clipboard",
    "✏  Édition manuelle active":   "✏  Manual editing active",
    "✦  Scénario remanié":          "✦  Revised screenplay",
    "✦  Conducteur remanié":        "✦  Revised rundown",
    "Envoyer à Claude  ☁":          "Send to Claude  ☁",
    "Ajouter des images de référence (max 4)":
        "Add reference images (max 4)",
    "Sélectionner des images de référence":
        "Select reference images",
    "Rédaction en cours…":          "Writing in progress…",

    # ── Dialog contact ────────────────────────────────────────────────────────
    "Communauté WhatsApp\nPANDORA | Cinéma":
        "WhatsApp Community\nPANDORA | Cinema",
    "Communauté WhatsApp\nPANDORA | Live":
        "WhatsApp Community\nPANDORA | Live",
    "Rejoignez les utilisateurs de PANDORA pour signaler des bugs, suivre les nouveautés et échanger avec la communauté.":
        "Join PANDORA users to report bugs, follow updates and connect with the community.",

    # ── Dialog extraction + génération ───────────────────────────────────────
    "⟳  Génération image…":         "⟳  Generating image…",
    "✓  Image générée":             "✓  Image generated",
    "✓  Sauvegardé":                "✓  Saved",
    "Choisir une option pour démarrer":
        "Choose an option to start",
    "Extrait et sauvegarde les éléments — sans générer d'images":
        "Extract and save elements — without generating images",
    "Extrait, sauvegarde, puis génère une image via Nano Banana pour chaque élément":
        "Extract, save, then generate an image via Nano Banana for each element",
    "Claude analyse le scénario…":  "Claude is analyzing the screenplay…",
    "Générer — ":                   "Generate — ",
    "  Identifier et générer les images":
        "  Identify and generate images",
    "Aucun élément identifié dans le scénario.":
        "No elements identified in the screenplay.",
    "Génération des images via Nano Banana…":
        "Generating images via Nano Banana…",
    " élément(s) sauvegardé(s) — sans image":
        " element(s) saved — without image",
    "✓  Terminé — ":                "✓  Done — ",
    " image(s) générée(s)":         " image(s) generated",
    " élément(s) sauvegardé(s) · ": " element(s) saved · ",
    "Personnages depuis le scénario":
        "Characters from screenplay",
    "Décors depuis le scénario":    "Locations from screenplay",
    "décors":                       "locations",
    "Accessoires depuis le scénario":
        "Props from screenplay",
    "HMC depuis le scénario":       "HMC from screenplay",
    "éléments HMC":                 "HMC items",
    "Véhicules depuis le scénario": "Vehicles from screenplay",
    "véhicules":                    "vehicles",
    " élément(s) identifié(s) — génération des images…":
        " element(s) identified — generating images…",
    "Voir les Décors":              "View Locations",
    "Voir les Véhicules":           "View Vehicles",

    # ── Dialog onboarding — étapes ────────────────────────────────────────────
    "fal.ai — Vidéos & Images IA":  "fal.ai — AI Videos & Images",
    "ÉTAPE 1 — CRÉER UN COMPTE":    "STEP 1 — CREATE AN ACCOUNT",
    "👆  Clique sur  [ Create account ]  puis vérifie ton e-mail":
        "👆  Click on  [ Create account ]  then check your email",
    "ÉTAPE 2 — CRÉER UNE CLÉ API":  "STEP 2 — CREATE AN API KEY",
    "👆  Clique sur l'icône  📋  pour copier ta clé  fal_key_xxxx…":
        "👆  Click the  📋  icon to copy your key  fal_key_xxxx…",
    "ÉTAPE 3 — AJOUTER DES CRÉDITS":
        "STEP 3 — ADD CREDITS",
    "👆  Clique sur  [ Add credits ]  →  Recommandé : $10 minimum":
        "👆  Click  [ Add credits ]  →  Recommended: $10 minimum",
    "👆  Clique sur l'icône  📋  pour copier ta clé  sk-ant-api03-xxxx…":
        "👆  Click the  📋  icon to copy your key  sk-ant-api03-xxxx…",
    "👆  Clique sur  [ Add to credit balance ]  →  Recommandé : $5 minimum":
        "👆  Click  [ Add to credit balance ]  →  Recommended: $5 minimum",
    "DANS PANDORA — PAGE PARAMÈTRES":
        "IN PANDORA — SETTINGS PAGE",
    "PANDORA  ›  Paramètres":       "PANDORA  ›  Settings",
    "👆  Colle tes clés ici et clique  [ Enregistrer ]":
        "👆  Paste your keys here and click  [ Save ]",
    "Guide de démarrage — PANDORA": "Getting Started — PANDORA",
    "← Précédent":                  "← Previous",
    "Crédits à la consommation — commence avec $10":
        "Pay-as-you-go — start with $10",
    "Crédits à la consommation — commence avec $5":
        "Pay-as-you-go — start with $5",
    "Assiste la rédaction du scénario, génère le storyboard et optimise les prompts vidéo":
        "Assists screenplay writing, generates storyboard and optimizes video prompts",
    "Découvrez toutes les fonctionnalités en vidéo — YouTube":
        "Discover all features on video — YouTube",
    "Scénario  ·  Storyboard  ·  Prompts  ·  Extraction d'éléments":
        "Screenplay  ·  Storyboard  ·  Prompts  ·  Element extraction",
    "⚙  Aller aux Paramètres →":    "⚙  Go to Settings →",

    # ── Dialog génération storyboard ─────────────────────────────────────────
    "Générer le Storyboard":        "Generate Storyboard",
    "Découpage Storyboard":         "Storyboard Breakdown",
    "Claude génère le découpage technique…":
        "Claude is generating the technical breakdown…",
    "Analyse du scénario via Claude Sonnet…":
        "Analyzing screenplay via Claude Sonnet…",
    "Aucun plan généré — le scénario est peut-être trop court.":
        "No shots generated — the screenplay may be too short.",
    " générés":                     " generated",
    " · durée totale ":             " · total duration ",

    # ── Dialog sync storyboard ────────────────────────────────────────────────
    " plan(s) analysé(s)":          " shot(s) analyzed",
    "Vérification des prompts  —  Claude Haiku":
        "Prompt verification  —  Claude Haiku",
    "inchangé":                     "unchanged",
    "après : ":                     "after: ",
    " plan(s) à mettre à jour":     " shot(s) to update",
    " prompt(s) réécrit(s) · ":     " prompt(s) rewritten · ",
    " ré-assignation(s) sur ":      " reassignment(s) on ",
    " plans modifiés · ":           " shots modified · ",
    "Aucune mise à jour nécessaire — ":
        "No update needed — ",
    " plan(s) analysé(s), tout est cohérent.":
        " shot(s) analyzed, everything is consistent.",
    " plans analysés — storyboard déjà synchronisé":
        " shots analyzed — storyboard already synchronized",
    "✓  Aucune modification n'est appliquée sans votre confirmation finale.":
        "✓  No changes are applied without your final confirmation.",
    "Détecte et réassigne les personnages, décors et accessoires dont\nle nom a légèrement changé (accents, articles, casse…).":
        "Detects and reassigns characters, locations and props whose\nname has slightly changed (accents, articles, case…).",

    # ── Dialog galerie de styles ──────────────────────────────────────────────
    "＋  Nouvelle catégorie":        "＋  New category",
    "Sélectionne un style à gauche": "Select a style on the left",
    "Ajoutez vos propres images de référence pour ce style :":
        "Add your own reference images for this style:",
    "Choisir des images de référence":
        "Choose reference images",
    "Nouvelle catégorie":           "New category",
    "Nom de la catégorie :":        "Category name:",
    "Sélectionnée : ":              "Selected: ",

    # ── Page Doublage ─────────────────────────────────────────────────────────
    "Écouter":                      "Listen",
    "Ouvrir le fichier audio dans le lecteur par défaut":
        "Open audio file in default player",
    "🔜  Prochainement — Intégration audio multi-personnages":
        "🔜  Coming soon — Multi-character audio integration",
    "🎙  Générer l'audio":          "🎙  Generate audio",
    "0 caractères":                 "0 characters",
    "Aucun échantillon chargé":     "No sample loaded",
    "FICHIERS GÉNÉRÉS":             "GENERATED FILES",
    "Charger un échantillon vocal": "Load a voice sample",
    "Texte à synthétiser":          "Text to synthesize",
    "Échantillon vocal de référence":
        "Reference voice sample",
    "✓  Audio généré avec succès":  "✓  Audio successfully generated",
    "✓  Terminé (mode mock)":       "✓  Done (mock mode)",
    "Aucune voix assignée":         "No voice assigned",
    "Retirer la voix assignée":     "Remove assigned voice",
    "Assigner une voix à ":         "Assign a voice to ",
    " caractères  ~$":              " characters  ~$",
    " caractères":                  " characters",
    "Échantillon vocal requis":     "Voice sample required",
    # ── Doublage : voix IA multi-moteurs + moteur de clonage ──────────────────
    "Voix IA — multi-moteurs":      "AI Voices — multi-engine",
    "11 moteurs · Inworld (4 voix FR natives) · MiniMax · Qwen Audio 3 · Seed Speech\nChoix de la voix ET de la langue":
        "11 engines · Inworld (4 native FR voices) · MiniMax · Qwen Audio 3 · Seed Speech\nPick the voice AND the language",
    "Clonage de voix":              "Voice cloning",
    "F5-TTS ou Index TTS 2 (FR) · clone depuis un échantillon\nLangue détectée / choisie selon le moteur":
        "F5-TTS or Index TTS 2 (FR) · clone from a sample\nLanguage auto-detected / chosen per engine",
    "Moteur de voix IA":            "AI voice engine",
    "Moteur de clonage":            "Cloning engine",
    # ── Doublage : Voice Changer (votre voix, un autre timbre) ────────────────
    "Voice Changer":                "Voice Changer",
    "Vous dites la réplique, le modèle change le timbre\nLa prononciation française reste la vôtre":
        "You speak the line, the model swaps the timbre\nThe French pronunciation stays yours",
    "Voix":                         "Voice",
    "Votre enregistrement":         "Your recording",
    "Timbre cible":                 "Target timbre",
    "Format de sortie":             "Output format",
    "Aucun enregistrement chargé":  "No recording loaded",
    "📂  Charger un enregistrement": "📂  Load a recording",
    "Charger votre enregistrement": "Load your recording",
    "🎛  Convertir le timbre":       "🎛  Convert the timbre",
    "Retirer le bruit de fond de mon enregistrement":
        "Remove background noise from my recording",
    "Enregistrement requis":        "Recording required",
    "Chargez votre enregistrement : le Voice Changer transforme une voix existante, il n'en fabrique pas une depuis du texte.":
        "Load your recording: Voice Changer transforms an existing voice, it does not build one from text.",
    "MP3 44,1 kHz · 128 kbps  (défaut)":  "MP3 44.1 kHz · 128 kbps  (default)",
    "MP3 44,1 kHz · 192 kbps  (qualité)": "MP3 44.1 kHz · 192 kbps  (quality)",
    "PCM 48 kHz  (montage)":              "PCM 48 kHz  (editing)",
    "PCM 44,1 kHz":                       "PCM 44.1 kHz",
    "Le texte saisi plus haut n'est pas utilisé dans ce mode : c'est votre enregistrement qui porte les mots ET l'interprétation. Le modèle ne remplace que le grain de la voix — d'où une prononciation française qui ne peut pas être fausse.\nFormats acceptés : MP3 · WAV · M4A · AAC · OGG   ·   tarif fal non relevé":
        "The text above is unused in this mode: your recording carries both the words AND the delivery. The model only replaces the grain of the voice — which is why the French pronunciation cannot come out wrong.\nAccepted formats: MP3 · WAV · M4A · AAC · OGG   ·   fal pricing not published",
    "Aucune voix française dédiée : le français est imposé par le réglage de langue du moteur.":
        "No dedicated French voice: French is enforced through the engine's language setting.",
    "Ce moteur déduit la langue du texte saisi.":
        "This engine infers the language from the text you type.",
    "Ce moteur n'expose aucun choix de voix":
        "This engine exposes no voice selection",
    " voix française(s) native(s) — en tête de liste.":
        " native French voice(s) — listed first.",
    # ── Découpage : avertissement de taille + file de lots ────────────────────
    "Scénario volumineux":          "Large screenplay",
    "Ce découpage ne peut pas aboutir d'une seule traite":
        "This breakdown cannot complete in a single pass",
    "Ce découpage va être long et coûteux":
        "This breakdown will be long and expensive",
    "Estimation":                   "Estimate",
    "Longueur du scénario":         "Screenplay length",
    "caractères":                   "characters",
    "Plans attendus":               "Expected shots",
    "Reprises nécessaires":         "Continuations needed",
    "maximum":                      "maximum",
    "Coût estimé du découpage":     "Estimated breakdown cost",
    "Le découpage produit environ six fois la longueur du scénario. Au-delà d'environ 58 000 caractères, il dépasse ce que le moteur peut écrire en une fois, même avec ses reprises automatiques : il s'arrêterait en cours de route et rien ne serait enregistré.":
        "A breakdown runs about six times the length of the screenplay. Past roughly 58,000 characters it exceeds what the engine can write in one go, even with its automatic continuations: it would stop midway and nothing would be saved.",
    "Le découpage produit environ six fois la longueur du scénario. À cette taille, le moteur devra s'y reprendre à plusieurs fois, et chaque reprise relit tout ce qu'il a déjà écrit — c'est ce qui fait grimper le coût.":
        "A breakdown runs about six times the length of the screenplay. At this size the engine will need several passes, and each pass re-reads everything it has already written — which is what drives the cost up.",
    "Le découpage par lots traite le scénario tranche par tranche et reprend là où il s'est arrêté. C'est plus sûr, moins cher, et vous pouvez l'interrompre puis le reprendre.":
        "Batch mode works through the screenplay slice by slice and picks up where it left off. It is safer, cheaper, and you can stop and resume it.",
    "lots prévus":                  "batches planned",
    "Chiffres estimés à partir de deux découpages réels — un ordre de grandeur, pas une facture.":
        "Figures estimated from two real breakdowns — an order of magnitude, not an invoice.",
    "Découper d'une traite quand même": "Break down in one pass anyway",
    "Découper par lots":            "Break down in batches",
    "Découpage par lots — préparation…": "Batch breakdown — preparing…",
    "Découpage par lots":           "Batch breakdown",
    "Découpage par lots terminé ✓":  "Batch breakdown complete ✓",
    "Découpage interrompu au lot":  "Breakdown stopped at batch",
    "les lots déjà produits sont conservés":
        "the batches already produced are kept",
    "Découpage interrompu.":        "Breakdown interrupted.",
    "Le scénario est vide.":        "The screenplay is empty.",
    # ── Storyboard par lots ───────────────────────────────────────────────────
    "Génération par lots":          "Batch generation",
    "fiches à convertir":           "cards to convert",
    "traitement par lots successifs…": "processing in successive batches…",
    "plans produits jusqu’ici":     "shots produced so far",
    "Interrompu":                   "Interrupted",
    "plans conservés":              "shots kept",
    "Génération interrompue.":      "Generation interrupted.",
    "Aucune fiche PLAN trouvée dans le découpage.":
        "No PLAN card found in the breakdown.",
    # ── MiniMax H3 : fal + serveur local (13/09/2026) ─────────────────────────
    "MiniMax H3 en local":          "MiniMax H3 on this machine",
    "Adresse du serveur H3 local (défaut : ": "Local H3 server address (default: ",
    "Tester":                       "Test",
    "Non vérifié — cliquez sur « Tester ».": "Not checked — click “Test”.",
    "Installez le projet communautaire minimax-h3-local (stable-diffusion.cpp, fonctionne sur une carte 8 Go), lancez start_server.ps1, puis testez. PANDORA n'embarque ni les poids ni le moteur.":
        "Install the community project minimax-h3-local (stable-diffusion.cpp, runs on an 8 GB card), launch start_server.ps1, then test. PANDORA ships neither the weights nor the engine.",
    "Les poids MiniMax H3 sont publiés sous la « MiniMax H3 Community License », qui exclut l'Union européenne, le Royaume-Uni, la Corée du Sud et les États-Unis : y faire tourner le modèle — ou en utiliser les sorties — n'est pas autorisé sans accord écrit de MiniMax. PANDORA ne distribue ni les poids ni le moteur ; il se connecte au serveur que vous installez. L'installer et l'utiliser relève de votre seule responsabilité.":
        "The MiniMax H3 weights are released under the “MiniMax H3 Community License”, which excludes the European Union, the United Kingdom, South Korea and the United States: running the model there — or using its outputs — is not permitted without MiniMax's written consent. PANDORA distributes neither the weights nor the engine; it connects to the server you install. Installing and using it is your sole responsibility.",
    "MiniMax H3 · 9 réfs « Image 1, Image 2 » · 21:9 possible":
        "MiniMax H3 · 9 refs “Image 1, Image 2” · 21:9 available",
    "MiniMax H3 · première / dernière image":  "MiniMax H3 · first / last frame",
    "MiniMax H3 Max · réécriture du prompt côté fal": "MiniMax H3 Max · prompt rewritten on fal's side",
    "MiniMax H3 Max · première / dernière image": "MiniMax H3 Max · first / last frame",
    "MiniMax H3 Max Turbo · moitié prix du Max": "MiniMax H3 Max Turbo · half the Max price",
    "MiniMax H3 Max Turbo · première / dernière image": "MiniMax H3 Max Turbo · first / last frame",
    "H3 local · 0 $ · le Format oriente le cadre · serveur minimax-h3-local (Paramètres)":
        "Local H3 · $0 · Format sets the orientation · minimax-h3-local server (Settings)",
    "H3 local · première / dernière image · 0 $": "Local H3 · first / last frame · $0",
    "Rapide — 384×672 · ~1,5 min pour 2,3 s":   "Fast — 384×672 · ~1.5 min per 2.3 s",
    "Qualité — 768×1344 · ~28 min pour 2,3 s":  "Quality — 768×1344 · ~28 min per 2.3 s",
    "2K  (agrandi · ~$0.13/s)": "2K  (upscaled · ~$0.13/s)",
    "4K  (agrandi · ~$0.16/s)": "4K  (upscaled · ~$0.16/s)",
    # ── ComfyUI (13/09/2026) ──────────────────────────────────────────────────
    "ComfyUI":                      "ComfyUI",
    "ComfyUI — installation":       "ComfyUI — setup",
    "ComfyUI est installé mais ne répond pas": "ComfyUI is installed but not responding",
    "ComfyUI n'est pas installé":   "ComfyUI is not installed",
    "ComfyUI est un moteur de rendu local à construction nodale — le même principe que Fusion dans DaVinci Resolve ou Nuke. PANDORA s'y connecte pour faire tourner MiniMax H3 et tout workflow que vous y assemblez, sur votre propre carte graphique, sans facture.":
        "ComfyUI is a local, node-based render engine — the same idea as Fusion in DaVinci Resolve or Nuke. PANDORA connects to it to run MiniMax H3 and any workflow you build there, on your own GPU, with no bill.",
    "Étapes":                       "Steps",
    "1.  Lancez ComfyUI Desktop et attendez que sa fenêtre affiche l'éditeur.":
        "1.  Launch ComfyUI Desktop and wait for its window to show the editor.",
    "1.  Téléchargez ComfyUI Desktop (site officiel) et installez-le.":
        "1.  Download ComfyUI Desktop (official site) and install it.",
    "2.  Lancez-le une première fois : il prépare son environnement (plusieurs minutes).":
        "2.  Launch it once: it prepares its environment (several minutes).",
    "•  Pour MiniMax H3 : dans ComfyUI, Bibliothèque de gabarits › Vidéo › MiniMax H3. Le gabarit télécharge les modèles (plusieurs dizaines de Go).":
        "•  For MiniMax H3: in ComfyUI, Template Library › Video › MiniMax H3. The template downloads the models (tens of GB).",
    "•  Revenez ici et cliquez « Vérifier ». L'adresse se détecte seule ; ne la changez que si ComfyUI écoute ailleurs.":
        "•  Come back here and click “Check”. The address is detected automatically; change it only if ComfyUI listens elsewhere.",
    "Adresse (détection automatique : ": "Address (auto-detected: ",
    "Vérifier":                     "Check",
    "Plus tard":                    "Later",
    "Guide H3 (docs.comfy.org)":    "H3 guide (docs.comfy.org)",
    "Télécharger ComfyUI Desktop":  "Download ComfyUI Desktop",
    # ── Modules externes (24/09/2026) ──────────────────────────────────────
    "Modules externes": "External modules",
    "installation": "installation",
    "Installer automatiquement": "Install automatically",
    "Télécharger les modèles H3": "Download the H3 models",
    "Télécharger le modèle": "Download the model",
    "Lancer": "Launch",
    "Lancement…": "Launching…",
    "Annuler le téléchargement": "Cancel the download",
    "Page de téléchargement": "Download page",
    "Guide": "Guide",
    "Vérifier à nouveau": "Check again",
    "Vérification…": "Checking…",
    "Non vérifié": "Not checked",
    "Ouvrir…": "Open…",
    "Installer / Guide…": "Install / Guide…",
    "Lancer / Guide…": "Launch / Guide…",
    "Télécharger / Guide…": "Download / Guide…",
    "Adresse du serveur": "Server address",
    "vide = détection automatique": "empty = automatic detection",
    "PANDORA peut l'installer.": "PANDORA can install it.",
    "n'est pas installé sur cet ordinateur": "is not installed on this computer",
    "est installé mais ne tourne pas": "is installed but not running",
    "tourne — il manque des fichiers de modèle": "is running — model files are missing",
    "est prêt": "is ready",
    "Téléchargement en cours — vous pouvez fermer cette fenêtre, il reprendra là où il s'est arrêté.":
        "Download in progress — you can close this window, it will resume where it stopped.",
    "Annulé — le téléchargement reprendra là où il s'est arrêté.":
        "Cancelled — the download will resume where it stopped.",
    "Ce que PANDORA utilise mais n'embarque pas : installé chez vous, sous vos yeux. Rien n'est téléchargé ni lancé sans un clic.":
        "What PANDORA uses but does not ship: installed on your machine, in plain sight. Nothing is downloaded or launched without a click.",
    "Le rendu vidéo LOCAL par défaut de PANDORA : MiniMax H3 sur votre carte graphique, et tout workflow ComfyUI personnalisé. 0 $ par clip.":
        "PANDORA's default LOCAL video renderer: MiniMax H3 on your own graphics card, and any custom ComfyUI workflow. $0 per clip.",
    "MiniMax H3 sans ComfyUI, sur une carte de 8 Go : un binaire CUDA et des poids GGUF, servis sur le port 1234 (projet communautaire minimax-h3-local). 0 $ par clip.":
        "MiniMax H3 without ComfyUI, on an 8 GB card: one CUDA binary and GGUF weights served on port 1234 (community project minimax-h3-local). $0 per clip.",
    "Une IA texte qui tourne sur votre machine (assistant, analyses) : aucune clé, aucun crédit, vos textes ne quittent pas l'ordinateur.":
        "A text AI running on your machine (assistant, analyses): no key, no credits, your texts never leave the computer.",
    "Installer ComfyUI Desktop (installeur officiel, ~180 Mo) et le lancer une première fois jusqu'à ce que son interface s'affiche.":
        "Install ComfyUI Desktop (official installer, ~180 MB) and launch it once, until its interface shows up.",
    "Laisser ComfyUI Desktop ouvert pendant les rendus, puis « Tester » ici.":
        "Keep ComfyUI Desktop open during renders, then « Test » here.",
    "PANDORA télécharge les scripts du projet dans son dossier de modules.":
        "PANDORA downloads the project's scripts into its modules folder.",
    "« Lancer le serveur » démarre start_server.ps1 (port 1234) ; puis « Tester ».":
        "« Launch the server » starts start_server.ps1 (port 1234); then « Test ».",
    "Installer Ollama (installeur officiel) — il démarre ensuite tout seul.":
        "Install Ollama (official installer) — it then starts on its own.",
    "Choisir « Ollama local » dans l'Assistant IA des Paramètres.":
        "Pick « Ollama local » in the AI Assistant settings.",
    "ComfyUI Desktop n'est pas installé sur cet ordinateur.": "ComfyUI Desktop is not installed on this computer.",
    "ComfyUI Desktop est installé mais ne tourne pas.": "ComfyUI Desktop is installed but not running.",
    "Serveur MiniMax H3 local en marche.": "Local MiniMax H3 server running.",
    "Projet installé, serveur arrêté — « Lancer le serveur ».": "Project installed, server stopped — « Launch the server ».",
    "Ollama n'est pas installé sur cet ordinateur.": "Ollama is not installed on this computer.",
    "Ollama est installé mais ne tourne pas.": "Ollama is installed but not running.",
    "Télécharger les modèles de ce gabarit": "Download this template's models",
    "Moteurs d'images ComfyUI": "ComfyUI image engines",
    "Modèles du gabarit en place.": "Template models in place.",
    # ── IA locales « comme Claude » (24/09/2026) ───────────────────────────
    "Local — sur votre machine": "Local — on your machine",
    "Serveur IA local (LM Studio, llama.cpp, vLLM, Jan…)": "Local AI server (LM Studio, llama.cpp, vLLM, Jan…)",
    "Autre serveur OpenAI-compatible": "Other OpenAI-compatible server",
    "llama.cpp (llama-server)": "llama.cpp (llama-server)",
    "Serveur OpenAI-compatible qui tourne sur votre machine (ou sur une machine du réseau). Choisissez le logiciel, « Tester » liste les modèles qu'il a chargés.":
        "OpenAI-compatible server running on your machine (or on a machine of your network). Pick the software; « Test » lists the models it has loaded.",
    "Identifiant du modèle chargé (« Tester » les liste)": "Identifier of the loaded model (« Test » lists them)",
    "Clé (vide pour un serveur local)": "Key (empty for a local server)",
    "Adresse": "Address",
    "Le serveur refuse la clé.": "The server rejects the key.",
    "Serveur joignable": "Server reachable",
    "modèles chargés": "loaded models",
    "Serveur joignable, mais aucun modèle chargé — chargez-en un dans l'application.":
        "Server reachable, but no model loaded — load one in the application.",
    "Serveur injoignable sur": "Server unreachable on",
    "lancez-le, ou installez-le (« Installer / Guide… »).": "launch it, or install it (« Install / Guide… »).",
    "⬇  Modèles Ollama recommandés…": "⬇  Recommended Ollama models…",
    "⬇  Modèles recommandés…": "⬇  Recommended models…",
    "Modèles recommandés": "Recommended models",
    "Modèle GGUF à servir": "GGUF model to serve",
    "Télécharger ce modèle": "Download this model",
    "Utiliser ce modèle": "Use this model",
    "Modèle Ollama de PANDORA :": "PANDORA's Ollama model:",
    "Fenêtre de contexte maxi (jetons)": "Max context window (tokens)",
    "PANDORA dimensionne la fenêtre sur chaque appel (scénario + sortie) sans dépasser ce plafond.":
        "PANDORA sizes the window on each call (screenplay + output) without exceeding this ceiling.",
    "Télécharger un modèle : PANDORA en propose une liste (Qwen, Gemma, Mistral, gpt-oss, Llama… de 5 Go aux plus lourds) et le télécharge pour vous.":
        "Download a model: PANDORA offers a list (Qwen, Gemma, Mistral, gpt-oss, Llama… from 5 GB to the heaviest) and downloads it for you.",
    "IA texte locale avec une interface : catalogue de modèles GGUF, chargement en un clic, serveur OpenAI-compatible (port 1234). PANDORA s'y connecte comme à un fournisseur en ligne. Aucune clé, aucun crédit.":
        "Local text AI with an interface: GGUF model catalogue, one-click loading, OpenAI-compatible server (port 1234). PANDORA connects to it like to an online provider. No key, no credits.",
    "Démarrer automatiquement les serveurs locaux": "Start local servers automatically",
    "Au moment de générer : ComfyUI Desktop, MiniMax H3 local, Ollama, LM Studio… sont lancés par PANDORA s'ils sont installés mais arrêtés. Décoché : la fenêtre du module s'ouvre et vous cliquez « Lancer ».":
        "When generating: ComfyUI Desktop, local MiniMax H3, Ollama, LM Studio… are launched by PANDORA when installed but stopped. Unchecked: the module window opens and you click « Launch ».",
    "Installer LM Studio (installeur officiel) et télécharger un modèle dans son onglet Découvrir (Qwen3, Gemma 3, Mistral Small… selon votre carte).":
        "Install LM Studio (official installer) and download a model in its Discover tab (Qwen3, Gemma 3, Mistral Small… depending on your card).",
    "Charger le modèle avec une fenêtre de contexte d'au moins 32 000 jetons (réglage du chargement), puis démarrer le serveur local (onglet Développeur).":
        "Load the model with a context window of at least 32,000 tokens (load settings), then start the local server (Developer tab).",
    "Dans PANDORA : Assistant IA → « Serveur IA local », préréglage LM Studio, « Tester » liste les modèles chargés.":
        "In PANDORA: AI Assistant → « Local AI server », LM Studio preset, « Test » lists the loaded models.",
    "Le moteur de référence des modèles GGUF, sans interface : un exécutable, un modèle pris sur Hugging Face, un port (8080). Le plus léger et le plus rapide sur une carte NVIDIA.":
        "The reference engine for GGUF models, no interface: one executable, a model from Hugging Face, one port (8080). The lightest and fastest on an NVIDIA card.",
    "PANDORA télécharge la dernière version Windows (CUDA si une carte NVIDIA est détectée, sinon CPU) dans son dossier de modules.":
        "PANDORA downloads the latest Windows build (CUDA if an NVIDIA card is detected, CPU otherwise) into its modules folder.",
    "« Lancer » ouvre une console : llama-server télécharge le modèle GGUF choisi (Hugging Face) au premier démarrage, puis sert le port 8080.":
        "« Launch » opens a console: llama-server downloads the chosen GGUF model (Hugging Face) on first start, then serves port 8080.",
    "Dans PANDORA : Assistant IA → « Serveur IA local », préréglage llama.cpp.":
        "In PANDORA: AI Assistant → « Local AI server », llama.cpp preset.",
    "Serveur haute performance pour les GROS modèles, sur une ou plusieurs cartes (Linux ou WSL sous Windows). Port 8000, API OpenAI-compatible.":
        "High-performance server for BIG models, on one or several cards (Linux, or WSL on Windows). Port 8000, OpenAI-compatible API.",
    "Installer vLLM sur une machine Linux (ou WSL) : « pip install vllm » dans un environnement Python avec CUDA — voir le guide.":
        "Install vLLM on a Linux machine (or WSL): « pip install vllm » in a Python environment with CUDA — see the guide.",
    "Démarrer « vllm serve <modèle> --port 8000 » ; le serveur télécharge le modèle depuis Hugging Face.":
        "Start « vllm serve <model> --port 8000 »; the server downloads the model from Hugging Face.",
    "Dans PANDORA : Assistant IA → « Serveur IA local », préréglage vLLM, adresse de la machine si elle n'est pas celle-ci.":
        "In PANDORA: AI Assistant → « Local AI server », vLLM preset, the machine's address if it is not this one.",
    "Application open source : catalogue de modèles, interface de chat et serveur OpenAI-compatible local (port 1337).":
        "Open-source application: model catalogue, chat interface and local OpenAI-compatible server (port 1337).",
    "Installer Jan (installeur officiel) et télécharger un modèle dans son Hub.":
        "Install Jan (official installer) and download a model in its Hub.",
    "Activer le serveur local dans Jan (Paramètres → Serveur local, port 1337).":
        "Enable the local server in Jan (Settings → Local server, port 1337).",
    "Dans PANDORA : Assistant IA → « Serveur IA local », préréglage Jan.":
        "In PANDORA: AI Assistant → « Local AI server », Jan preset.",
    # ── Démarrage automatique des serveurs locaux (24/09/2026) ────────────────
    "démarrage": "startup",
    "Démarrage de": "Starting",
    "Vérification du module…": "Checking the module…",
    "Le serveur répond.": "The server answers.",
    "Le serveur n'a pas répondu dans le délai.": "The server did not answer in time.",
    "Lancement de": "Launching",
    "Ouvrir le guide…": "Open the guide…",
    "écoulé :": "elapsed:",
    "délai maxi": "max wait",
    "PANDORA le lancera au moment de générer.": "PANDORA will launch it when you generate.",
    "Lancer maintenant": "Launch now",
    "Démarrer automatiquement les serveurs locaux au moment de générer (ComfyUI, MiniMax H3 local, Ollama, LM Studio…)":
        "Start local servers automatically when generating (ComfyUI, local MiniMax H3, Ollama, LM Studio…)",
    # ── Modifier un clip : éditeurs cloud (24/09/2026) ────────────────────────
    "Éditeur vidéo cloud :": "Cloud video editor:",
    "balises @Video1 / @Image1 comprises (comme Seedance)": "@Video1 / @Image1 tags understood (like Seedance)",
    "décrivez la modification en clair (les balises @Video1 sont retirées)": "describe the change plainly (@Video1 tags are removed)",
    "images de référence :": "reference images:",
    "sans image de référence": "no reference image",
    "le clip garde sa durée.": "the clip keeps its duration.",
    "SeedVR2 sur votre GPU  (ComfyUI · 0 $)": "SeedVR2 on your GPU  (ComfyUI · $0)",
    # ── Modifier un clip : gabarits ComfyUI + audit (24/09/2026) ──────────────
    "Gabarit ComfyUI sur votre machine (0 $) :": "ComfyUI template on your machine ($0):",
    "consigne texte prise en compte": "text instruction used",
    "sans consigne texte (outil automatique)": "no text instruction (automatic tool)",
    "image de référence requise": "reference image required",
    "ComfyUI Desktop doit tourner ; les modèles se téléchargent depuis sa fenêtre (Paramètres → Modules externes).":
        "ComfyUI Desktop must be running; models download from its window (Settings → External modules).",
    "Définition du clip source": "Source clip definition",
    "Génération en cours": "Generation in progress",
    "La liste des clips ne peut pas changer pendant la file — attendez la fin ou annulez.":
        "The clip list cannot change while the queue runs — wait for the end or cancel.",
    "Liste figée pendant la file — attendez la fin.": "List frozen while the queue runs — wait for the end.",
    "échec(s)": "failure(s)",
    "File terminée (simulation — aucun fichier créé).": "Queue finished (simulation — no file created).",
    "téléchargement raté": "download failed",
    "Serveur IA injoignable — lancez le serveur local (Ollama, LM Studio, llama.cpp…) ou vérifiez son adresse dans Paramètres → Assistant IA, puis relancez.":
        "AI server unreachable — start the local server (Ollama, LM Studio, llama.cpp…) or check its address in Settings → AI Assistant, then retry.",
    "version trop ancienne pour H3 (0.30.0 minimum) — mettez ComfyUI à jour":
        "too old for H3 (0.30.0 minimum) — update ComfyUI",
    "trop ancien pour H3 (0.30.0 minimum)": "too old for H3 (0.30.0 minimum)",
    "Toujours injoignable. ComfyUI Desktop doit être lancé ET avoir fini de démarrer son serveur (la fenêtre affiche l'éditeur de nœuds).":
        "Still unreachable. ComfyUI Desktop must be running AND have finished starting its server (the window shows the node editor).",
    "Les poids MiniMax H3 sont publiés sous une licence qui exclut l'Union européenne, le Royaume-Uni, la Corée du Sud et les États-Unis. PANDORA ne distribue ni les poids ni le moteur : les installer et les utiliser relève de votre seule responsabilité.":
        "The MiniMax H3 weights are released under a license that excludes the European Union, the United Kingdom, South Korea and the United States. PANDORA distributes neither the weights nor the engine: installing and using them is your sole responsibility.",
    "Adresse du serveur (vide = détection automatique sur ": "Server address (empty = auto-detect on ",
    "Aucun ComfyUI trouvé sur les adresses usuelles.": "No ComfyUI found on the usual addresses.",
    "Workflow personnalisé (.json exporté de ComfyUI) — pour le moteur « ComfyUI · Workflow personnalisé »":
        "Custom workflow (.json exported from ComfyUI) — for the “ComfyUI · Custom workflow” engine",
    "Choisir un workflow ComfyUI":  "Choose a ComfyUI workflow",
    "ComfyUI Desktop s'installe depuis comfy.org ; PANDORA n'embarque ni le moteur ni les modèles. Les gabarits MiniMax H3 fournis avec ComfyUI (Bibliothèque › Vidéo) téléchargent eux-mêmes leurs modèles.":
        "ComfyUI Desktop installs from comfy.org; PANDORA ships neither the engine nor the models. The MiniMax H3 templates bundled with ComfyUI (Library › Video) download their own models.",
    "ComfyUI · MiniMax H3 — T2V  (local par défaut · nodal · 0 $)":
        "ComfyUI · MiniMax H3 — T2V  (default local · node-based · $0)",
    "ComfyUI · MiniMax H3 — I2V  (first/last frame · 0 $)":
        "ComfyUI · MiniMax H3 — I2V  (first/last frame · $0)",
    "ComfyUI · Workflow personnalisé  (votre graphe · 0 $)":
        "ComfyUI · Custom workflow  (your graph · $0)",
    "ComfyUI · MiniMax H3 · gabarit officiel · le Format oriente le cadre":
        "ComfyUI · MiniMax H3 · official template · Format sets the orientation",
    "ComfyUI · MiniMax H3 · première / dernière image": "ComfyUI · MiniMax H3 · first / last frame",
    "480p  (défaut officiel · 8 Go)": "480p  (official default · 8 GB)",
    "768p  (natif · plus de VRAM)": "768p  (native · more VRAM)",
    "ComfyUI · votre workflow (Paramètres › ComfyUI) · le prompt remplace le premier nœud texte":
        "ComfyUI · your workflow (Settings › ComfyUI) · the prompt replaces the first text node",
    # ── Doublage : écouter une voix avant de la choisir ───────────────────────
    "▶  Écouter":                   "▶  Listen",
    "Fait dire une phrase française à cette voix. Le premier essai coûte quelques centimes ; l'extrait est ensuite conservé et réécouté gratuitement.":
        "Has this voice read a French sentence. The first try costs a few cents; the sample is then kept and replayed for free.",
    "Ce moteur n'expose aucune voix : il n'y a rien à écouter.":
        "This engine exposes no voice: there is nothing to listen to.",
    "Préparation de l'extrait…":    "Preparing the sample…",
    "▶  Lecture de l'extrait":      "▶  Playing the sample",
    "▶  Lecture (extrait déjà en cache)":
        "▶  Playing (sample already cached)",
    "▶  Extrait ouvert dans le lecteur du système":
        "▶  Sample opened in the system player",
    "Extrait déjà généré — lecture immédiate":
        "Sample already generated — playing straight away",
    "Téléchargement de l'extrait…": "Downloading the sample…",
    "Extrait prêt ✓":               "Sample ready ✓",
    "Aucune clé fal.ai : impossible de générer un extrait. Renseignez la clé dans les Paramètres.":
        "No fal.ai key: a sample cannot be generated. Enter the key in Settings.",
    # ── Doublage : libellés des 11 moteurs de voix (core/speech_engines) ──────
    "Inworld TTS-1.5 Max  ·  4 voix FR natives  ·  $0.01/1000c":
        "Inworld TTS-1.5 Max  ·  4 native FR voices  ·  $0.01/1000c",
    "ElevenLabs Eleven v3  ·  voix FR/EN  ·  $0.10/1000c":
        "ElevenLabs Eleven v3  ·  FR/EN voices  ·  $0.10/1000c",
    "MiniMax Speech 2.8 HD  ·  renfort FR  ·  $0.10/1000c":
        "MiniMax Speech 2.8 HD  ·  FR boost  ·  $0.10/1000c",
    "MiniMax Speech 2.8 Turbo  ·  renfort FR  ·  $0.06/1000c":
        "MiniMax Speech 2.8 Turbo  ·  FR boost  ·  $0.06/1000c",
    "Qwen Audio 3.0 TTS  ·  45 voix · FR explicite  ·  ~$0.05/1000c":
        "Qwen Audio 3.0 TTS  ·  45 voices · explicit FR  ·  ~$0.05/1000c",
    "ByteDance Seed Speech v2  ·  1 voix FR native  ·  tarif non relevé":
        "ByteDance Seed Speech v2  ·  1 native FR voice  ·  pricing not published",
    "Async TTS Pro  ·  6 langues dont FR · 100 voix  ·  $0.01/1000c":
        "Async TTS Pro  ·  6 languages incl. FR · 100 voices  ·  $0.01/1000c",
    "Gemini 3.1 Flash TTS  ·  FR (France)  ·  tarif non relevé":
        "Gemini 3.1 Flash TTS  ·  FR (France)  ·  pricing not published",
    "xAI TTS  ·  FR · balises expressives  ·  $0.015/1000c":
        "xAI TTS  ·  FR · expressive tags  ·  $0.015/1000c",
    "Qwen3-TTS 1.7B  ·  FR · open source  ·  tarif non relevé":
        "Qwen3-TTS 1.7B  ·  FR · open source  ·  pricing not published",
    "Maya1  ·  voix expressive · sans réglage":
        "Maya1  ·  expressive voice · no settings",
    # ── Doublage : notes explicatives par moteur ──────────────────────────────
    "Alain, Hélène, Mathieu et Étienne sont des voix françaises natives — pas des voix anglaises lisant du français.":
        "Alain, Hélène, Mathieu and Étienne are native French voices — not English voices reading French.",
    "Le moteur retombe sur « Rachel » (voix américaine) si aucune voix n'est transmise — c'était le cas jusqu'ici.":
        "The engine falls back to “Rachel” (an American voice) when no voice is sent — which is what happened until now.",
    "Attend « prompt » et non « text ». Les voix sont neutres : c'est language_boost qui impose le français.":
        "Expects “prompt”, not “text”. Its voices carry no language: language_boost is what enforces French.",
    "Attend « prompt » et non « text ».":
        "Expects “prompt”, not “text”.",
    "Le plus récent du catalogue fal (29/07/2026). La couverture linguistique voix par voix n'est pas publiée par fal — essayer plusieurs voix avec la langue forcée sur French.":
        "The newest of the fal catalogue (2026-07-29). Per-voice language coverage is not published by fal — try several voices with the language forced to French.",
    "Accepte une consigne de jeu en langage naturel (voice_instruction) : « d'une voix lasse, plus lentement ».":
        "Accepts a plain-language delivery note (voice_instruction): “in a weary voice, slower”.",
    "Moteur restreint à 6 langues européennes : le français y est traité comme une langue principale, pas comme la trentième.":
        "Limited to 6 European languages: French is treated as a primary language here, not as the thirtieth.",
    "Accepte des balises dans le texte : [laugh], [pause], <whisper>…</whisper>. Cinq voix seulement.":
        "Accepts inline tags: [laugh], [pause], <whisper>…</whisper>. Five voices only.",
    "N'expose ni voix ni langue : la langue est déduite du texte.":
        "Exposes neither voice nor language: the language is inferred from the text.",
    "F5-TTS  ·  EN/ZH (FR expérimental)":   "F5-TTS  ·  EN/ZH (FR experimental)",
    "Index TTS 2  ·  clonage multilingue FR":   "Index TTS 2  ·  multilingual FR cloning",
    # ── Sound Design : moteur vidéo→son ───────────────────────────────────────
    "Moteur":                       "Engine",
    "SFX 1.6 (Mirelo)  ·  bande-son auto":  "SFX 1.6 (Mirelo)  ·  auto soundtrack",
    "Foley Control  ·  SFX synchronisés (~$0.002/s)":
        "Foley Control  ·  synced SFX (~$0.002/s)",
    "MMAudio V2  ·  réf vidéo (~$0.001/s)": "MMAudio V2  ·  video ref (~$0.001/s)",
    "Durée maximale du moteur : ":          "Engine max duration: ",
    "ElevenLabs SFX V2  ·  texte → SFX (~$0.002/s)":
        "ElevenLabs SFX V2  ·  text → SFX (~$0.002/s)",
    "MMAudio V2  ·  texte → SFX (~$0.001/s)":
        "MMAudio V2  ·  text → SFX (~$0.001/s)",
    "SFX 1.6 (Mirelo)  ·  texte → SFX (~$0.01/s)":
        "SFX 1.6 (Mirelo)  ·  text → SFX (~$0.01/s)",
    # ── Sound Design Cinéma : file d'attente « Depuis le storyboard » ──────────
    "Depuis le storyboard — file d'attente":  "From the storyboard — queue",
    "Charge les plans en file d'attente — la sélection du storyboard\nsi tu en as une (clic / Ctrl+clic / lasso), sinon tout le storyboard.":
        "Loads shots into the queue — the storyboard selection\nif you have one (click / Ctrl+click / lasso), otherwise the whole storyboard.",
    "À la fin de la file : une seule piste calée sur la vidéo — chaque plan garde sa durée exacte, micro-fondus aux jonctions (pas de coupes nettes).":
        "At the end of the queue: a single track aligned to the video — each shot keeps its exact duration, micro-fades at the joins (no hard cuts).",
    "Aucun plan avec prompt son dans ce storyboard — génère le découpage ou renseigne la section 🎵 SOUND DESIGN des plans.":
        "No shot has a sound prompt in this storyboard — generate the breakdown or fill the 🎵 SOUND DESIGN section of the shots.",
    "⚠ pas de prompt son sur ce plan (section 🎵 SOUND DESIGN)":
        "⚠ no sound prompt on this shot (🎵 SOUND DESIGN section)",
    "Chargez un fichier audio de référence pour utiliser le clonage de voix.":
        "Load a reference audio file to use voice cloning.",
    "La langue est détectée automatiquement depuis le texte saisi — écris en français, le rendu sera en français.":
        "Language is automatically detected from the text — write in French, the result will be in French.",
    "Écris ici le dialogue à synthétiser…\nex: « Bienvenue dans PANDORA, l'outil de pré-production cinéma IA. »":
        "Write the dialogue to synthesize here…\nex: 'Welcome to PANDORA, the AI cinema pre-production tool.'",

    # ── Page Paramètres ───────────────────────────────────────────────────────
    "Le changement de thème est appliqué au prochain démarrage.":
        "The theme change will be applied on the next startup.",
    "🖥  Ouvrir une 2ᵉ fenêtre (2 écrans)":
        "🖥  Open a 2nd window (dual screen)",
    "Ouvre une copie de PANDORA sur le même projet, à déplacer sur un 2ᵉ écran. "
    "Chaque fenêtre a sa propre navigation (ex. Storyboard à droite pendant "
    "l'écriture du Scénario à gauche). Évitez de modifier la même page dans les "
    "deux fenêtres en même temps.":
        "Opens a copy of PANDORA on the same project, to move onto a 2nd screen. "
        "Each window has its own navigation (e.g. Storyboard on the right while "
        "writing the Screenplay on the left). Avoid editing the same page in both "
        "windows at the same time.",
    "La 2ᵉ fenêtre ne peut être ouverte que depuis la fenêtre principale.":
        "The 2nd window can only be opened from the main window.",
    "Indisponible":                 "Unavailable",
    "Ouvre une copie de PANDORA | Live sur le même projet, à déplacer sur un "
    "2ᵉ écran (ex. contrôleur d'un côté, mapping/preview de l'autre). Navigation "
    "indépendante ; évitez de modifier la même page dans les deux fenêtres.":
        "Opens a copy of PANDORA | Live on the same project, to move onto a 2nd "
        "screen (e.g. controller on one side, mapping/preview on the other). "
        "Independent navigation; avoid editing the same page in both windows.",
    "AFFICHAGE":                    "DISPLAY",
    # P2 — storyboard : fusion de plans déclarée
    "fusionné":                     "merged",
    "Ce plan regroupe plusieurs moments du scénario.":
        "This shot merges several moments of the screenplay.",
    "Plans fusionnés":              "Merged shots",
    "L'IA a regroupé plusieurs moments du scénario en":
        "The AI grouped several moments of the screenplay into",
    "plan(s) fusionné(s)":          "merged shot(s)",
    "plans au total":               "shots total",
    "Voulez-vous garder ce découpage fusionné, ou séparer chaque moment en "
    "plans distincts ?":
        "Do you want to keep this merged breakdown, or split each moment into "
        "separate shots?",
    "Garder fusionné":              "Keep merged",
    "Séparer en plans distincts":   "Split into separate shots",
    "Nouveau découpage — sans fusion…": "New breakdown — no merging…",
    "Séparation des plans en cours…":   "Splitting shots…",
    # L2 — export pitch deck
    "🎬  Pitch deck":               "🎬  Pitch deck",
    "Pitch deck":                   "Pitch deck",
    "Exporter le pitch deck":       "Export the pitch deck",
    'texte seul': 'text only',  # AIODOS natif / distributeurs 30/11/2026
    "MAGI-2 · Sand AI · audio synchronisé · jusqu'à 30 s d'un bloc": 'MAGI-2 · Sand AI · synced audio · up to 30 s in one take',  # MAGI-2 10/12/2026
    'MAGI-2 · première / dernière image · 4-30 s': 'MAGI-2 · first / last frame · 4-30 s',  # MAGI-2 10/12/2026
    'AIODOS — calcul en cours · {time} écoulées': 'AIODOS — computing · {time} elapsed',  # progression AIODOS 10/12/2026
    'fixée par le modèle': 'set by the model',  # AIODOS natif 03/12/2026
    'image → vidéo': 'image → video',  # moteurs AIODOS / ComfyUI 04/12/2026
    'texte → vidéo': 'text → video',  # moteurs AIODOS / ComfyUI 04/12/2026
    'gabarit ComfyUI sur mes machines': 'ComfyUI template on my machines',  # moteurs AIODOS / ComfyUI 04/12/2026
    'ComfyUI ce PC': 'ComfyUI this PC',  # moteurs AIODOS / ComfyUI 04/12/2026
    'modèles à télécharger': 'models to download',  # moteurs AIODOS / ComfyUI 04/12/2026
    'AIODOS pas encore prêt': 'AIODOS not ready yet',  # moteurs AIODOS / ComfyUI 04/12/2026
    "AIODOS n'est pas installé sur cet ordinateur": 'AIODOS is not installed on this computer',  # moteurs AIODOS / ComfyUI 04/12/2026
    'il calcule ces moteurs gratuitement, sur ce PC et tes machines.': 'it runs these engines for free, on this PC and your machines.',  # moteurs AIODOS / ComfyUI 04/12/2026
    'AIODOS est installé mais ne tourne pas.': 'AIODOS is installed but not running.',  # moteurs AIODOS / ComfyUI 04/12/2026
    "Cette version d'AIODOS est trop ancienne pour PANDORA : mettez-la à jour.": 'This version of AIODOS is too old for PANDORA: please update it.',  # moteurs AIODOS / ComfyUI 04/12/2026
    "PANDORA n'a pas encore accès à AIODOS.": 'PANDORA does not have access to AIODOS yet.',  # moteurs AIODOS / ComfyUI 04/12/2026
    "La demande d'accès de PANDORA attend votre accord dans AIODOS.": "PANDORA's access request is waiting for your approval in AIODOS.",  # moteurs AIODOS / ComfyUI 04/12/2026
    "Cette version d'AIODOS ne calcule pas encore ce moteur : mettez-la à jour.": 'This version of AIODOS cannot run this engine yet: please update it.',  # moteurs AIODOS / ComfyUI 04/12/2026
    "PANDORA n'a pas encore le droit d'utiliser ce moteur dans AIODOS.": 'PANDORA is not yet allowed to use this engine in AIODOS.',  # moteurs AIODOS / ComfyUI 04/12/2026
    'La licence de {name} est à accepter dans AIODOS.': 'The {name} licence must be accepted in AIODOS.',  # moteurs AIODOS / ComfyUI 04/12/2026
    "{name} n'est pas encore téléchargé dans AIODOS.": '{name} is not downloaded in AIODOS yet.',  # moteurs AIODOS / ComfyUI 04/12/2026
    'Installer AIODOS…': 'Install AIODOS…',  # moteurs AIODOS / ComfyUI 04/12/2026
    'Mettre à jour AIODOS…': 'Update AIODOS…',  # moteurs AIODOS / ComfyUI 04/12/2026
    "Demander l'accès…": 'Request access…',  # moteurs AIODOS / ComfyUI 04/12/2026
    'Ouvrir dans AIODOS': 'Open in AIODOS',  # moteurs AIODOS / ComfyUI 04/12/2026
    "{name} n'est pas encore installé sur ce PC : {n} fichier(s) de modèle à télécharger.": '{name} is not installed on this PC yet: {n} model file(s) to download.',  # moteurs AIODOS / ComfyUI 04/12/2026
    'Télécharger les modèles…': 'Download the models…',  # moteurs AIODOS / ComfyUI 04/12/2026
    'AIODOS · mes machines (0 $)': 'AIODOS · my machines ($0)',  # AIODOS natif / distributeurs 30/11/2026
    'ComfyUI · ce PC (0 $)': 'ComfyUI · this PC ($0)',  # AIODOS natif / distributeurs 30/11/2026
    'MiniMax H3 · gabarit ComfyUI sur mes machines  (0 $)': 'MiniMax H3 · ComfyUI template on my machines  ($0)',  # AIODOS natif / distributeurs 30/11/2026
    'licence à accepter dans AIODOS': 'licence to accept in AIODOS',  # AIODOS natif / distributeurs 30/11/2026
    'à télécharger dans AIODOS': 'to download in AIODOS',  # AIODOS natif / distributeurs 30/11/2026
    'AIODOS calcule sur ce PC et tes machines : ses propres modèles (Wan, MiniMax H3…), et les gabarits ComfyUI. 0 $.': 'AIODOS computes on this PC and your machines: its own models (Wan, MiniMax H3…), and ComfyUI templates. $0.',  # AIODOS natif / distributeurs 30/11/2026
    'ComfyUI calcule sur ce PC, avec les gabarits installés. 0 $.': 'ComfyUI computes on this PC, with the installed templates. $0.',  # AIODOS natif / distributeurs 30/11/2026
    "Cette version d'AIODOS ne prête pas encore ses modèles aux applications : laissez-la se mettre à jour.": 'This version of AIODOS does not lend its models to applications yet: let it update.',  # AIODOS natif / distributeurs 30/11/2026
    "PANDORA n'a pas le droit d'utiliser les modèles d'AIODOS : Paramètres → AIODOS → « Demander l'accès manquant ».": "PANDORA is not allowed to use AIODOS's models: Settings → AIODOS → “Request missing access”.",  # AIODOS natif / distributeurs 30/11/2026
    'AIODOS ne connaît pas ce modèle ({model}) : mettez AIODOS à jour.': 'AIODOS does not know this model ({model}): update AIODOS.',  # AIODOS natif / distributeurs 30/11/2026
    "La licence de {name} n'est pas encore acceptée dans AIODOS : lisez-la et acceptez-la dans AIODOS (Images et vidéos → Modèles).": 'The licence of {name} has not been accepted in AIODOS yet: read and accept it in AIODOS (Images and videos → Models).',  # AIODOS natif / distributeurs 30/11/2026
    'Échec côté AIODOS : {reason}': 'AIODOS failed: {reason}',  # AIODOS natif / distributeurs 30/11/2026
    "AIODOS n'a rendu aucun fichier.": 'AIODOS returned no file.',  # AIODOS natif / distributeurs 30/11/2026
    "vidéos avec les modèles d'AIODOS (Wan, MiniMax H3…)": "videos with AIODOS's models (Wan, MiniMax H3…)",  # AIODOS natif / distributeurs 30/11/2026
    "GÉNÉRATION": "GENERATION",  # fenêtres Éditer harmonisées 19/11/2026
    "✎  Suffixe de style (modifiable)": "✎  Style suffix (editable)",  # idem
    'Raccord': 'Continuity',  # Raccord IA 19/11/2026
    'Raccord IA (assistant réalisateur)': 'AI continuity (assistant director)',  # Raccord IA 19/11/2026
    '🎬  Raccord IA — vérifier la continuité avec le mood du plan précédent': "🎬  AI continuity — check continuity with the previous shot's mood",  # Raccord IA 19/11/2026
    "Avant chaque plan, l'IA relit le mood du plan précédent. S'il y a continuité (même séquence, pas d'ellipse), elle relève la lumière, la météo, le décor, l'état des costumes et le côté des personnages, et l'ajoute au prompt. Un appel d'analyse par plan.": "Before each shot, the AI reviews the previous shot's mood. If there is continuity (same sequence, no time jump), it notes the light, weather, set, state of the costumes and which side the characters are on, and adds it to the prompt. One analysis call per shot.",  # Raccord IA 19/11/2026
    'Appliquer la correction automatiquement (sinon : proposée dans la fenêtre Mood)': 'Apply the correction automatically (otherwise: suggested in the Mood window)',  # Raccord IA 19/11/2026
    'Joindre aussi le mood du plan précédent en image au moteur': "Also send the previous shot's mood to the engine as an image",  # Raccord IA 19/11/2026
    'Plus fidèle pour la lumière et le décor, mais peut figer la composition. Sans cette case, seul le texte du raccord est envoyé.': 'More faithful for light and set, but may freeze the composition. Without this box, only the continuity text is sent.',  # Raccord IA 19/11/2026
    'Opus 5.5 — le plus fin (recommandé)': 'Opus 5.5 — the finest (recommended)',  # Raccord IA 19/11/2026
    'Sonnet 5.5 — bon compromis': 'Sonnet 5.5 — good balance',  # Raccord IA 19/11/2026
    'Haiku 4.5 — économique': 'Haiku 4.5 — budget',  # Raccord IA 19/11/2026
    'Moteur choisi dans les Paramètres': 'Engine chosen in Settings',  # Raccord IA 19/11/2026
    'Joindre le mood du plan précédent (raccord)': "Attach the previous shot's mood (continuity)",  # Raccord IA 19/11/2026
    'Envoie aussi au moteur le mood actif du plan précédent, pour garder la lumière, la météo et le décor. Peut figer la composition.': "Also sends the previous shot's active mood to the engine, to keep the light, weather and set. May freeze the composition.",  # Raccord IA 19/11/2026
    '🎬  Raccord IA': '🎬  AI continuity',  # Raccord IA 19/11/2026
    "L'assistant réalisateur relit le mood du plan précédent et ajoute au prompt ce qui doit rester raccord (lumière, météo, décor, costumes, côté des personnages). Analyse par Opus 5.5.": "The assistant director reviews the previous shot's mood and adds to the prompt what must stay consistent (light, weather, set, costumes, which side the characters are on). Analysis by Opus 5.5.",  # Raccord IA 19/11/2026
    "— proposé : clique « Raccord IA » pour l'ajouter au prompt.": '— suggested: click “AI continuity” to add it to the prompt.',  # Raccord IA 19/11/2026
    '🎬 Raccord IA — analyse du mood du plan précédent…': "🎬 AI continuity — analysing the previous shot's mood…",  # Raccord IA 19/11/2026
    "⇩  Exporter les fiches en PDF": "⇩  Export sheets as PDF",  # fiches PDF 19/11/2026
    "Exporte toutes les fiches de la page dans un PDF pour le dossier de production": "Exports every sheet on this page to a PDF for the production file",  # fiches PDF 19/11/2026
    "Exporter les fiches": "Export sheets",  # fiches PDF 19/11/2026
    "Aucune fiche à exporter.": "No sheet to export.",  # fiches PDF 19/11/2026
    "Fiches exportées ✓": "Sheets exported ✓",  # fiches PDF 19/11/2026
    "FICHES DE PRODUCTION": "PRODUCTION SHEETS",  # fiches PDF 19/11/2026
    "fiches": "sheets",  # fiches PDF 19/11/2026
    "Personnalité": "Personality",  # fiches PDF 19/11/2026
    "Description visuelle détaillée": "Detailed visual description",  # fiches PDF 19/11/2026
    "personnage": "character",  # fiches PDF 19/11/2026
    "personnages": "characters",  # fiches PDF 19/11/2026
    "accessoire": "prop",  # fiches PDF 19/11/2026
    "accessoires": "props",  # fiches PDF 19/11/2026
    "élément HMC": "HMC item",  # fiches PDF 19/11/2026
    "Aucun plan à présenter — générez d'abord un storyboard.":
        "No shots to present — generate a storyboard first.",
    "Échec de l'export :":          "Export failed:",
    "Dossier de présentation exporté ✓": "Pitch deck exported ✓",
    "Images PNG (*.png)":           "PNG images (*.png)",
    "Présentation HTML (*.html)":   "HTML presentation (*.html)",
    "Ouvrir le dossier des images ?": "Open the images folder?",
    "L'ouvrir ?":                   "Open it?",
    "↑  Vérifier les mises à jour": "↑  Check for updates",
    "Vérification…":                "Checking…",
    "Mise à jour disponible":       "Update available",
    "À jour":                       "Up to date",
    "Vérification impossible":      "Cannot check",
    "Impossible de contacter le serveur.\nVérifiez votre connexion internet.":
        "Unable to reach the server.\nCheck your internet connection.",
    "Thème enregistré":             "Theme saved",
    "Le nouveau thème sera appliqué au prochain démarrage de PANDORA.":
        "The new theme will be applied on the next startup of PANDORA.",
    " est la dernière version disponible ✓":
        " is the latest available version ✓",
    "Script installé":              "Script installed",
    "Entre ta clé API fal.ai d'abord !":
        "Enter your fal.ai API key first!",
    "Clé fal.ai valide !":          "fal.ai key valid!",
    "La clé API fal.ai est incorrecte.":
        "The fal.ai API key is incorrect.",

    # ── Page Stub ─────────────────────────────────────────────────────────────
    "BIENTÔT DISPONIBLE":           "COMING SOON",
    "Cette section est en cours de développement.":
        "This section is under development.",

    # ── Fenêtre principale (mises à jour) ─────────────────────────────────────
    "↑  Mises à jour":              "↑  Updates",
    "Vérifier les mises à jour de PANDORA":
        "Check for PANDORA updates",
    "Les données du storyboard et des fiches sont sauvegardées automatiquement.":
        "Storyboard data and cards are saved automatically.",
    "❤  PANDORA est gratuit. Il fonctionne grâce au soutien de la communauté.":
        "❤  PANDORA is free. It runs thanks to community support.",
    "Si ce logiciel vous est utile, un don — même modeste — nous aide à continuer à le développer.":
        "If this software is useful to you, a donation — even modest — helps us keep developing it.",
    "Télécharger  →":               "Download  →",
    "Mises à jour":                 "Updates",
    " — Mettez à jour PANDORA pour bénéficier des dernières améliorations.":
        " — Update PANDORA to benefit from the latest improvements.",
    "Français":                     "French",

    # ── Studio IA (seedance_widget) ───────────────────────────────────────────
    "Génération vidéo IA — fal.ai": "AI Video Generation — fal.ai",
    "Studio IA — Générer un clip vidéo IA":
        "AI Studio — Generate an AI video clip",

    # ── Onglet DaVinci Edit ───────────────────────────────────────────────────
    "Ajouter une image de référence":
        "Add a reference image",
    "Choisir une image de référence":
        "Choose a reference image",
    "Image de référence globale (appliquée à tous les clips)":
        "Global reference image (applied to all clips)",
    "Image de référence pour ce clip uniquement":
        "Reference image for this clip only",
    "ffmpeg non détecté — installez ffmpeg et ajoutez-le au PATH pour activer LatentSync.":
        "ffmpeg not detected — install ffmpeg and add it to PATH to activate LatentSync.",
    "Mode simulation — aucune clé fal.ai":
        "Simulation mode — no fal.ai key",
    " génération(s)  —  traitement séquentiel, 1 clip à la fois":
        " generation(s)  —  sequential processing, 1 clip at a time",
    "Clé API invalide ou expirée":  "Invalid or expired API key",
    "Délai d'attente dépassé":      "Timeout exceeded",
    "Erreur de connexion réseau":   "Network connection error",
    "Durée du clip trop courte":    "Clip duration too short",
    "File terminée — ":             "Queue complete — ",
    " génération(s) complétée(s).": " generation(s) completed.",
    " génération(s) échouée(s)":    " generation(s) failed",
    "Simulation — aucun fichier créé":
        "Simulation — no file created",
    " ✓ sauvegardé":                " ✓ saved",
    " ↷ ✓ sauvegardé":              " ↷ ✓ saved",
    " génération(s) sur ":          " generation(s) out of ",
    " génération(s) — ":            " generation(s) — ",
    " terminée(s)":                 " completed",
    " clip(s) n'ont pas pu être générés :\n\n":
        " clip(s) could not be generated:\n\n",
    " génération(s) sur ":          " generation(s) out of ",

    # ── Onglet Extension ─────────────────────────────────────────────────────
    "Clique pour choisir un clip vidéo":
        "Click to choose a video clip",
    "Aucun clip sélectionné dans DaVinci Resolve":
        "No clip selected in DaVinci Resolve",
    "Générer un début":             "Generate a start",
    "Générer une suite":            "Generate a continuation",
    "Photo d'acteur, style, décor… · max 3":
        "Actor photo, style, location… · max 3",
    "Si vide → même prompt original · Si rempli → remplace le prompt":
        "If empty → same original prompt · If filled → replaces the prompt",
    "Décris ce que doit contenir l'extension… ex: la caméra continue son travelling, le personnage sort du cadre":
        "Describe what the extension should contain… ex: the camera continues its tracking shot, the character exits the frame",
    "Après génération terminée":    "After generation complete",
    "Ajouter des images de référence":
        "Add reference images",
    "◀  Générer un début":          "◀  Generate a start",
    "▶  Générer une suite":         "▶  Generate a continuation",
    "Extension prête !":            "Extension ready!",
    "début généré":                 "start generated",
    "suite générée":                "continuation generated",
    "✓ Modification terminée":      "✓ Edit complete",
    "Clip sélectionné":             "Selected clip",
    "Images de référence (optionnel)":
        "Reference images (optional)",
    "Impossible de récupérer le chemin du clip.\nVérifie que le média est bien présent sur le disque.":
        "Cannot retrieve clip path.\nCheck that the media is present on the disk.",
    "Sélectionne un clip vidéo à étendre !":
        "Select a video clip to extend!",
    "Laisse vide pour réutiliser le prompt original…\nOu décris les changements voulus pour cette nouvelle prise":
        "Leave empty to reuse the original prompt…\nOr describe the desired changes for this new take",
    "Clip modifié (":               "Clip edited (",
    ") !\n\nDurée ajoutée : ":      ") !\n\nDuration added: ",
    "\n\nCrédits : ":               "\n\nCredits: ",

    # ── Onglet Historique ─────────────────────────────────────────────────────
    "Générations récentes":         "Recent generations",
    "Aucune génération pour l'instant.\nLance une génération depuis T2V ou I2V !":
        "No generations yet.\nStart a generation from T2V or I2V!",

    # ── Onglet I2V ────────────────────────────────────────────────────────────
    "Décris le mouvement... ex: la caméra recule lentement, le personnage tourne la tête":
        "Describe the movement... ex: camera slowly pulls back, character turns their head",
    "✓ Terminé":                    "✓ Done",
    "Écris un prompt de mouvement !":
        "Write a movement prompt!",

    # ── Onglet Référence ─────────────────────────────────────────────────────
    "Image de référence":           "Reference image",
    "Vidéo de référence":           "Reference video",
    "Audio de référence":           "Reference audio",
    "Clique sur un slot pour uploader · Insère @image @video @audio dans le prompt":
        "Click a slot to upload · Insert @image @video @audio in the prompt",
    "Vidéo prête !":                "Video ready!",
    "✓ Génération terminée":        "✓ Generation complete",
    "Références médias":            "Media references",
    "Rien à générer":               "Nothing to generate",
    "Ajoute au moins une référence média ou un prompt !":
        "Add at least one media reference or a prompt!",
    "Clip généré depuis références !\n\nDurée : ":
        "Clip generated from references!\n\nDuration: ",
    "\nCrédits : ":                 "\nCredits: ",

    # ── Onglet Paramètres Studio ──────────────────────────────────────────────
    "Clé API Anthropic (bouton Améliorer)":
        "Anthropic API key (Improve button)",
    "Paramètres par défaut":        "Default settings",
    "Durée (s)":                    "Duration (s)",
    "Par défaut : ":                "Default: ",
    "Clé fal.ai valide !\nMode réel activé.":
        "fal.ai key valid!\nReal mode activated.",

    # ── Onglet T2V ────────────────────────────────────────────────────────────
    "Exclure les images de personnages des références visuelles":
        "Exclude character images from visual references",
    "Exclure les images d'accessoires des références visuelles":
        "Exclude prop images from visual references",
    "Exclure les images de véhicules des références visuelles":
        "Exclude vehicle images from visual references",
    "Exclure l'image de décor des références visuelles":
        "Exclude location image from visual references",
    "Sélectionne un personnage pour voir ses accessoires.":
        "Select a character to see their props.",
    "Entité absente du plan":       "Entity absent from shot",
    "Continuer depuis la dernière frame du plan précédent (I2V)":
        "Continue from the last frame of the previous shot (I2V)",
    "Verrouiller la graine visuelle — même apparence pour tous les plans":
        "Lock visual seed — same appearance for all shots",
    "Aléatoire — résultats variables à chaque génération":
        "Random — variable results with each generation",
    "Verrouillée — même ADN visuel pour tous les plans":
        "Locked — same visual DNA for all shots",
    "Verrouiller l'ADN visuel — même empreinte visuelle pour tous les plans":
        "Lock visual DNA — same visual fingerprint for all shots",
    "🔒  ADN visuel verrouillé — cohérence visuelle activée":
        "🔒  Visual DNA locked — visual consistency enabled",
    "⊘  Ne pas envoyer les images de référence":
        "⊘  Do not send reference images",
    "▦  Verrouiller les clips au masque de façade (noir hors silhouette)":
        "▦  Lock clips to the facade mask (black outside the silhouette)",
    "Après chaque génération Mapping : tout ce qui dépasse la silhouette du bâtiment est rendu noir pur dans le clip final (garanti à 100 %). Nécessite une façade isolée sur fond noir (BiRefNet).":
        "After every Mapping generation: anything beyond the building silhouette is rendered pure black in the final clip (100% guaranteed). Requires a facade isolated on a black background (BiRefNet).",
    "▦ Verrouillé au masque de façade": "▦ Locked to the facade mask",
    # ── Confinement façade débrayable + annonce d'indisponibilité (2026-07-30) ──
    "▦  Confiner les keyframes au masque de façade (noir hors silhouette)":
        "▦  Confine keyframes to the facade mask (black outside the silhouette)",
    "Avant chaque envoi Mapping : le Mood servant d'image-clé est masqué à la silhouette du bâtiment (copie en cache, le Mood reste intact à l'écran). Nécessite une façade isolée sur fond noir ou transparent (BiRefNet).":
        "Before every Mapping send: the Mood used as keyframe is masked to the building silhouette (cached copy, the Mood stays intact on screen). Requires a facade isolated on a black or transparent background (BiRefNet).",
    "⚠ Masque de façade indisponible — keyframes et clips partent SANS confinement : isole la façade sur fond noir ou transparent":
        "⚠ Facade mask unavailable — keyframes and clips are sent WITHOUT confinement: isolate the facade on a black or transparent background",
    "du cadre éclairé":                 "of the frame lit",
    "⚠ Confinement façade demandé mais aucune façade de bâtiment n'est choisie":
        "⚠ Facade confinement requested but no building facade is chosen",
    "▦ Confinement façade : keyframes masquées avant l'envoi (noir pur hors silhouette)":
        "▦ Facade confinement: keyframes masked before sending (pure black outside the silhouette)",
    "Durée :":                      "Duration:",
    "0 plans sélectionnés":         "0 shots selected",
    " plans sélectionnés":          " shots selected",
    "Vous allez générer plusieurs plans en file d'attente.":
        "You are about to generate multiple shots in a queue.",
    "Décris ta scène... ex: plan cinématique d'une forêt brumeuse au lever du soleil":
        "Describe your scene... ex: cinematic shot of a misty forest at sunrise",
    "Coché → piste musicale présente · Décoché → « no background music » injecté":
        "Checked → music track present · Unchecked → 'no background music' injected",
    "Coché → sous-titres incrustés · Décoché → « no subtitles » injecté":
        "Checked → subtitles embedded · Unchecked → 'no subtitles' injected",
    "🔒 Paramètres propres à chaque plan":
        "🔒 Settings per shot",
    "🔒 Durée définie par le storyboard":
        "🔒 Duration set by storyboard",
    "🔒 Paramètres propres à chaque plan":
        "🔒 Settings per shot",
    "Vérification du solde…":       "Checking balance…",
    "Génération en série":          "Series generation",
    "▶  Générer quand même":        "▶  Generate anyway",
    "Aucun personnage — crée-en un dans Castings.":
        "No characters — create one in Cast.",
    "Aucun véhicule — crée-en un dans Véhicules.":
        "No vehicles — create one in Vehicles.",
    "Aucun décor — crée-en un dans Décors.":
        "No locations — create one in Locations.",
    "Aucun plan — crée-en un dans le Storyboard.":
        "No shots — create one in Storyboard.",
    "Génération en série terminée !\n\n":
        "Series generation complete!\n\n",
    " clips générés avec succès.":  " clips generated successfully.",
    "Clip généré avec succès !\n\nModèle : ":
        "Clip generated successfully!\n\nModel: ",
    "Répétition ":                  "Repetition ",
    " généré":                      " generated",
    " avec succès !\n\nModèle : ":  " successfully!\n\nModel: ",
    "\n\n◈ Sauvegardé + importé dans le Media Pool ✓\n":
        "\n\n◈ Saved + imported into Media Pool ✓\n",
    "\n\n◈ Vidéo sauvegardée :\n":  "\n\n◈ Video saved:\n",
    "\n\n◈ Téléchargement échoué : ":
        "\n\n◈ Download failed: ",
    "\n\n◈ Import DaVinci : simulé (mode mock)":
        "\n\n◈ DaVinci import: simulated (mock mode)",
    "Erreur — génération en série interrompue":
        "Error — series generation interrupted",
    "Images de référence partiellement transmises (":
        "Reference images partially transmitted (",
    " clips générés":               " clips generated",
    "Décor : ":                     "Location: ",
    "Véhicules : ":                 "Vehicles: ",
    "Caméra : ":                    "Camera: ",
    "Créatifs : ":                  "Creative: ",
    "━━━ IMAGES ENVOYÉES ━━━":      "━━━ IMAGES SENT ━━━",
    "━━━ PARAMÈTRES ━━━":           "━━━ PARAMETERS ━━━",
    "◈ MODE RÉFÉRENCE ACTIF — ":    "◈ REFERENCE MODE ACTIVE — ",
    "Certaines images de référence n'ont pas pu être uploadées — la génération a été lancée avec les images disponibles.":
        "Some reference images could not be uploaded — generation was started with available images.",
    "Vous n'êtes pas connecté à DaVinci Resolve.\n\nVoulez-vous tenter la connexion avant de générer ?":
        "You are not connected to DaVinci Resolve.\n\nWould you like to try connecting before generating?",

    # ── Onglet Moteurs vidéo ──────────────────────────────────────────────────
    "Image de départ (requis)":     "Starting image (required)",
    "Décrivez le mouvement et l'action de la scène… (FR accepté, traduit auto)":
        "Describe the movement and action of the scene… (FR accepted, auto-translated)",
    "Prompt négatif (optionnel) :": "Negative prompt (optional):",
    "Générer l'audio (recommandé)": "Generate audio (recommended)",
    "Image de départ requise pour Kling I2V.":
        "Starting image required for Kling I2V.",
    "Décrivez la scène complète… (FR accepté, traduit automatiquement en anglais)":
        "Describe the full scene… (FR accepted, auto-translated to English)",
    "Résolution :":                 "Resolution:",
    "1:1 — Carré":                  "1:1 — Square",
    "Coût":                         "Cost",
    "Durée : ":                     "Duration: ",
    "Durée : 5 s  (~$0.56)":        "Duration: 5 s  (~$0.56)",
    "Durée : 5 s  (~$0.84)":        "Duration: 5 s  (~$0.84)",
    "Durée : 5 s (fixe)":           "Duration: 5 s (fixed)",
    "Durée : 5 s  (~$1.40)":        "Duration: 5 s  (~$1.40)",
    "Durée : 5 s  (~$2.10)":        "Duration: 5 s  (~$2.10)",
    "Durée : 5 s  (~$0.58)":        "Duration: 5 s  (~$0.58)",
    "Durée : 5 s  (~$0.70)":        "Duration: 5 s  (~$0.70)",
    "Durée : 5 s":                  "Duration: 5 s",
    "Sans audio natif · Idéal pour itérations rapides":
        "No native audio · Ideal for quick iterations",
    "Décrivez librement la scène à générer…\n(FR accepté, traduit automatiquement en anglais)":
        "Freely describe the scene to generate…\n(FR accepted, auto-translated to English)",
    "Décrivez la scène… (FR accepté, traduit automatiquement en anglais)":
        "Describe the scene… (FR accepted, auto-translated to English)",
    "Image de départ requise pour Happy Horse I2V.":
        "Starting image required for Happy Horse I2V.",
    "Image de départ requise pour Kling O3 I2V.":
        "Starting image required for Kling O3 I2V.",
    "Améliorer le prompt avec Claude":
        "Improve prompt with Claude",
    "Aucune vidéo générée.":        "No video generated.",
    "▸ Génération vidéo sans storyboard — idéal pour expérimenter rapidement avec différents modèles.":
        "▸ Video generation without storyboard — ideal for quickly experimenting with different models.",
    "▸ Les prompts en français sont traduits automatiquement en anglais avant envoi.":
        "▸ French prompts are automatically translated to English before sending.",
    "Génération Directe — Multi-moteurs IA":
        "Direct Generation — Multi-engine AI",
    "Paramètre manquant":           "Missing parameter",
    "✓  Terminé (mode mock — aucune clé fal.ai)":
        "✓  Done (mock mode — no fal.ai key)",

    # ── Vidéothèque ───────────────────────────────────────────────────────────
    "Date (récent → ancien)":       "Date (recent → old)",
    "Date (ancien → récent)":       "Date (old → recent)",
    "Aucune vidéo générée dans ce projet.\nLancez une génération depuis « Générer depuis Storyboard » ou « Modifier des clips ».":
        "No videos generated for this project.\nStart a generation from 'Generate from Storyboard' or 'Edit clips'.",
    "aperçu indisponible":          "preview unavailable",
    " vidéo":                       " video",
    "Aucun log d'erreur trouvé.":   "No error log found.",
    "▸ Retrouvez ici toutes les vidéos générées pour ce projet.":
        "▸ Find all videos generated for this project here.",
    "▸ Cliquez sur ▶ Lire pour ouvrir dans votre lecteur vidéo par défaut.":
        "▸ Click ▶ Play to open in your default video player.",

    # ── Widgets ───────────────────────────────────────────────────────────────
    "Crédits insuffisants":         "Insufficient credits",
    "Crédits fal.ai insuffisants":  "Insufficient fal.ai credits",
    "GÉNÉRATION EN COURS":          "GENERATION IN PROGRESS",
    "✓  VIDÉO GÉNÉRÉE":             "✓  VIDEO GENERATED",

    # ── Panneau assistant ─────────────────────────────────────────────────────
    "Logiciel de pré-production cinéma pour DaVinci Resolve.":
        "Cinema pre-production software for DaVinci Resolve.",
    "Gestion des projets de pré-production cinéma.":
        "Cinema pre-production project management.",
    "Éditeur de scénario avec Claude IA — mise en page, co-écriture, extraction d'éléments.":
        "Screenplay editor with Claude AI — layout, co-writing, element extraction.",
    "Découpage plan par plan avec génération IA intégrée.":
        "Shot-by-shot breakdown with integrated AI generation.",
    "Props et objets — références visuelles pour la production.":
        "Props and objects — visual references for production.",
    "Habillage, Maquillage, Coiffure — cohérence visuelle.":
        "Costume, Makeup, Hair — visual consistency.",
    "Véhicules du film — références visuelles pour la production.":
        "Film vehicles — visual references for production.",
    "Préférences caméra, optiques et chaîne son du projet.":
        "Camera, lens and sound chain preferences for the project.",
    "Synthèse vocale et clonage vocal pour la post-production.":
        "Voice synthesis and voice cloning for post-production.",
    "Clés API et préférences globales de PANDORA.":
        "API keys and global PANDORA preferences.",
    "Naviguez entre les sections depuis la barre latérale gauche.":
        "Navigate between sections from the left sidebar.",
    "Les données sont sauvegardées automatiquement.":
        "Data is saved automatically.",
    "Chaque projet a son propre dossier de données isolé.":
        "Each project has its own isolated data folder.",
    "Injectez des références visuelles — Claude les analyse et enrichit votre scénario.":
        "Inject visual references — Claude analyzes them and enriches your screenplay.",
    "'Analyse & co-écriture' ouvre le Studio de co-écriture interactif avec Claude.":
        "'Analysis & co-writing' opens the interactive co-writing Studio with Claude.",
    "'Tout Générer' crée personnages, décors, accessoires, HMC, véhicules en une passe.":
        "'Generate All' creates characters, locations, props, HMC, vehicles in one pass.",
    "Double-cliquez sur un plan pour éditer : Caméra, Éléments, Mise en scène, Prompt.":
        "Double-click a shot to edit: Camera, Elements, Scene, Prompt.",
    "'✦ Générer les Moods' génère un aperçu visuel pour chaque plan en batch.":
        "'✦ Generate Moods' generates a visual preview for each shot in batch.",
    "Glissez-déposez les plans pour réorganiser le découpage.":
        "Drag and drop shots to reorder the breakdown.",
    "Générez un portrait via Nano Banana depuis la fiche personnage.":
        "Generate a portrait via Nano Banana from the character card.",
    "Assignez un personnage à un plan depuis le storyboard pour l'inclure dans la génération.":
        "Assign a character to a shot from the storyboard to include them in generation.",
    "Générez une image de référence du décor via Nano Banana.":
        "Generate a location reference image via Nano Banana.",
    "Chaque décor peut avoir son propre style visuel.":
        "Each location can have its own visual style.",
    "'Sheet 4 vues' génère quatre angles différents du même lieu.":
        "'4-view sheet' generates four different angles of the same location.",
    "Associez un style visuel spécifique à chaque accessoire.":
        "Assign a specific visual style to each prop.",
    "'Générer une variation' crée une alternative de l'image existante.":
        "'Generate a variation' creates an alternative to the existing image.",
    "Décrivez précisément matière, couleur et état (neuf, abîmé, vintage).":
        "Describe precisely the material, color and condition (new, worn, vintage).",
    "Associez des éléments HMC à des personnages ou séquences.":
        "Associate HMC items with characters or sequences.",
    "Générez une image de référence pour chaque élément.":
        "Generate a reference image for each item.",
    "Renseignez marque, modèle, année et couleur pour chaque véhicule.":
        "Fill in brand, model, year and color for each vehicle.",
    "Générez une image de référence via Nano Banana.":
        "Generate a reference image via Nano Banana.",
    "Précisez l'état (neuf, accidenté, modifié) dans la description.":
        "Specify the condition (new, damaged, modified) in the description.",
    "Définissez la caméra principale, les optiques et le format d'image.":
        "Define the main camera, lenses and image format.",
    "Ces paramètres pré-remplissent les champs techniques du storyboard.":
        "These settings pre-fill the technical fields in the storyboard.",
    "Renseignez le micro et la chaîne son pour préparer le tournage.":
        "Fill in the microphone and sound chain to prepare for the shoot.",
    "Le ratio d'image (1.85:1, 2.39:1) s'applique à tous les plans.":
        "The aspect ratio (1.85:1, 2.39:1) applies to all shots.",
    "ElevenLabs génère des voix naturalistes multilingues depuis votre texte.":
        "ElevenLabs generates naturalistic multilingual voices from your text.",
    "F5-TTS clone n'importe quelle voix depuis un court échantillon audio.":
        "F5-TTS clones any voice from a short audio sample.",
    "Le français est pris en charge par ElevenLabs ; F5-TTS fonctionne mieux en anglais.":
        "French is supported by ElevenLabs; F5-TTS works best in English.",
    "Les fichiers audio générés s'importent directement dans DaVinci Resolve.":
        "Generated audio files import directly into DaVinci Resolve.",
    "T2V : décrivez la scène en français, la traduction est automatique.":
        "T2V: describe the scene in French, translation is automatic.",
    "Génération directe : 13 moteurs (Kling v3 Pro, Veo 3.1, Sora 2…).":
        "Direct generation: 13 engines (Kling v3 Pro, Veo 3.1, Sora 2…).",
    "La vidéothèque centralise tous les clips avec prévisualisation.":
        "The video library centralizes all clips with preview.",
    "Clé Anthropic : assistant IA, scénario, traduction des prompts.":
        "Anthropic key: AI assistant, screenplay, prompt translation.",
    "Clé Nano Banana : portraits et images d'éléments.":
        "Nano Banana key: portraits and element images.",
    "Le dossier de sortie définit où les vidéos sont enregistrées.":
        "The output folder defines where videos are saved.",
    "Activer l'assistant IA — utilise des crédits Anthropic\n(désactivé par défaut)":
        "Enable AI assistant — uses Anthropic credits\n(disabled by default)",
    "L'assistant IA est désactivé.\nActivez-le via « IA ○ » pour poser des questions.\n(Utilise des crédits Anthropic)":
        "The AI assistant is disabled.\nEnable it via 'AI ○' to ask questions.\n(Uses Anthropic credits)",

    # ── API mock — messages de progression ───────────────────────────────────
    "Initialisation de la requête...":  "Initializing request...",
    "Génération des frames clés...":    "Generating key frames...",
    "Rendu intermédiaire...":           "Intermediate rendering...",
    "Encodage vidéo...":                "Encoding video...",

    # ── API aperçu / Mood ─────────────────────────────────────────────────────
    "Travelling arrière":           "Track out",
    "Travelling latéral":           "Lateral tracking",
    "Zoom arrière":                 "Zoom out",
    "Caméra portée":                "Handheld camera",
    "Drone FPV":                    "FPV Drone",
    "Enchaîner les moods (image de début → fin)":
        "Chain moods (start → end frame)",
    "Plan i : le mood du plan en image de début, le mood du plan SUIVANT en "
    "image de fin → transitions fluides entre plans. ⚠ Fonctionne uniquement "
    "avec les moteurs gérant l'image de fin (Seedance 2.0 / 1.5 Pro, Kling v3 Pro).":
        "Shot i: the shot's mood as the start frame, the NEXT shot's mood as the "
        "end frame → smooth transitions between shots. ⚠ Works only with engines "
        "that support an end frame (Seedance 2.0 / 1.5 Pro, Kling v3 Pro).",
    "Génération du Mood via Flux…": "Generating Mood via Flux…",
    "Téléchargement de l'image…":   "Downloading image…",
    "Simulation (pas de clé fal.ai)…":
        "Simulation (no fal.ai key)…",

    # ── API enhance ───────────────────────────────────────────────────────────
    "Clé API Anthropic manquante.\nConfigure-la dans l'onglet Config → Clé API Anthropic.":
        "Anthropic API key missing.\nConfigure it in the Config tab → Anthropic API key.",

    # ── API lipsync ───────────────────────────────────────────────────────────
    "Téléchargement vidéo lip-synced…":
        "Downloading lip-synced video…",
    "Terminé.":                     "Done.",
    "Clé fal.ai non configurée (page Paramètres).":
        "fal.ai key not configured (Settings page).",

    # ── Page Live ─────────────────────────────────────────────────────────────
    "BIBLIOTHÈQUE PANDORA":         "PANDORA LIBRARY",
    "Déconnecté":                   "Disconnected",
    "Déconnecter":                  "Disconnect",
    "Connecté : ":                  "Connected: ",
    "Paramètres Live":              "Live Settings",
    "Aucune couche détectée dans Resolume.":
        "No layer detected in Resolume.",
    "Clip sélectionné : ":          "Selected clip: ",
    "Sélectionnez d'abord un clip dans la bibliothèque gauche.":
        "Select a clip in the left library first.",
    "✗  Connexion à Resolume requise pour déclencher un clip.":
        "✗  Connection to Resolume required to trigger a clip.",
    "CLÉ API FAL.AI":               "FAL.AI API KEY",
    "Clé fal.ai :":                 "fal.ai key:",
    "✓  Paramètres enregistrés.":   "✓  Settings saved.",

    # ── Chips créatifs — labels manquants ─────────────────────────────────────
    "État":                         "Condition",
    "Créatif":                      "Creative",
    "éléments":                     "elements",
    "véhicule":                     "vehicle",
    "décor":                        "location",

    # ── Dialog arrangement — placeholders visibles ────────────────────────────
    "Entrez votre instruction ici…\nEx : « Ne change pas le flashback de la scène 4 »":
        "Enter your instruction here…\nEx: 'Don't change the flashback in scene 4'",
    "Entrez votre instruction ici…\nEx : « Ne change pas le final de l'acte 2 »":
        "Enter your instruction here…\nEx: 'Don't change the finale of act 2'",
    "💬  Dites à Claude ce que vous voulez changer.\nEx : « Garde la scène 3 intacte », « Rends les dialogues plus percutants »,\n« Développe le personnage secondaire du plan 5 »":
        "💬  Tell Claude what you want to change.\nEx: 'Keep scene 3 intact', 'Make the dialogues punchier',\n'Develop the secondary character in shot 5'",

    # ── Dialog génération storyboard — texte visible ──────────────────────────
    "⏳  La génération peut prendre du temps selon la longueur du scénario.\nSi vous utilisez un VPN, désactivez-le — il peut bloquer les connexions API.":
        "⏳  Generation may take time depending on the screenplay length.\nIf you use a VPN, disable it — it may block API connections.",

    # ── Dialog sync storyboard — descriptions visibles ────────────────────────
    "La synchronisation va comparer votre storyboard avec le casting,\nles décors et les accessoires actuels. Elle se déroule en deux passes :":
        "Synchronization will compare your storyboard with the current cast,\nlocations and props. It runs in two passes:",
    "Analyse si les prompts reflètent encore les descriptions actuelles\ndes éléments assignés. Réécrit uniquement ce qui est incohérent.":
        "Checks if prompts still reflect the current descriptions\nof assigned elements. Rewrites only what is inconsistent.",

    # ── Onglet DaVinci Edit — strings visibles restants ───────────────────────
    "📁  Importer des fichiers vidéo":
        "📁  Import video files",
    "Image de référence (ce clip)": "Reference image (this clip)",
    "⚠  Ce moteur ne supporte pas les images de référence nativement. Vos personnages, décors et accessoires seront convertis en mots-clés descriptifs dans le prompt.":
        "⚠  This engine does not natively support reference images. Your characters, locations and props will be converted to descriptive keywords in the prompt.",
    "▸ Sélectionner des clips spécifiques : clic droit sur chaque clip → Flag → n'importe quelle couleur.":
        "▸ Select specific clips: right-click each clip → Flag → any color.",
    "  pandora_send n'envoie que les clips flaggés (toutes couleurs). Sans flag = toute la timeline.":
        "  pandora_send only sends flagged clips (all colors). No flag = entire timeline.",
    "  • Résolution : 1080p maximum":
        "  • Resolution: 1080p maximum",
    "  → Depuis DaVinci : Fichier → Exporter → sélectionner H.264 Master à 1080p":
        "  → From DaVinci: File → Export → select H.264 Master at 1080p",
    "Décris la modification souhaitée…\nex: same scene but background replaced by a futuristic city at night, cinematic lighting":
        "Describe the desired edit…\nex: same scene but background replaced by a futuristic city at night, cinematic lighting",
    "Prompt spécifique à ce clip…\nex: same scene but background replaced by a futuristic city at night":
        "Prompt for this clip…\nex: same scene but background replaced by a futuristic city at night",

    # ── Onglet I2V ────────────────────────────────────────────────────────────
    "Image animée avec succès !":   "Image animated successfully!",
    "\n\n◈ Vidéo sauvegardée localement :\n":
        "\n\n◈ Video saved locally:\n",

    # ── Onglet Référence — placeholder visible ────────────────────────────────
    "Décris ta scène... Utilise @image, @video, @audio pour référencer tes uploads.\nEx: génère une scène où @image marche dans la forêt":
        "Describe your scene... Use @image, @video, @audio to reference your uploads.\nEx: generate a scene where @image walks in the forest",

    # ── Onglet T2V — strings manquants ────────────────────────────────────────
    "Aucun accessoire assigné aux personnages sélectionnés.":
        "No props assigned to the selected characters.",
    "Écris un prompt avant de générer !":
        "Write a prompt before generating!",
    "Vous avez sélectionné ":       "You have selected ",
    " plans.\n\nLa génération sera lancée en file d'attente — un clip après l'autre.\n\n⚠  Chaque plan consomme des crédits fal.ai":
        " shots.\n\nGeneration will be queued — one clip at a time.\n\n⚠  Each shot consumes fal.ai credits",
    "(prompt vide — aucun style ni caméra configurés)":
        "(empty prompt — no style or camera configured)",
    "(prompt vide — éléments qui seront ajoutés à votre texte :)":
        "(empty prompt — elements that will be added to your text:)",
    "\nDurée : ":                    "\nDuration: ",
    "\nCrédits : ":                  "\nCredits: ",
    "] → analysé par Claude Vision": "] → analyzed by Claude Vision",
    "Détail : ":                     "Detail: ",
    "+ Caméra : ":                   "+ Camera: ",
    "✗ → no background music injecté":
        "✗ → no background music injected",
    "✗ → no subtitles injecté":     "✗ → no subtitles injected",
    " clip(s) généré(s) avant l'erreur. ":
        " clip(s) generated before the error. ",
    " plan(s) annulé(s).":          " shot(s) cancelled.",

    # ── Page Paramètres — strings restants ───────────────────────────────────
    "L'application est optimisée pour une apparence sombre.  Si vous constatez des problèmes d'affichage en mode clair, contactez 22eme.arkane@gmail.com":
        "The application is optimized for a dark appearance.  If you notice display issues in light mode, contact 22eme.arkane@gmail.com",

    # ── Panneau DaVinci — texte visible ───────────────────────────────────────
    "Fichier copié dans :\n":       "File copied to:\n",
    "Le bridge TCP est actif mais le scripting DaVinci ne répond pas.\n\nCette fonctionnalité nécessite DaVinci Resolve Studio.\n\nLa version gratuite de DaVinci Resolve ne supporte pas le scripting Python.":
        "The TCP bridge is active but DaVinci scripting is not responding.\n\nThis feature requires DaVinci Resolve Studio.\n\nThe free version of DaVinci Resolve does not support Python scripting.",

    # ── Strings doublage — restants ───────────────────────────────────────────
    "Formats acceptés : MP3 · WAV · M4A · AAC · OGG  —  durée recommandée : 5–30 s  ·  Langue détectée automatiquement depuis le texte":
        "Accepted formats: MP3 · WAV · M4A · AAC · OGG  —  recommended duration: 5–30 s  ·  Language detected automatically from text",

    # ── Rendu & Audio (tab_t2v.py) ───────────────────────────────────────────
    "RENDU & AUDIO":                    "RENDER & AUDIO",

    # ── Ajouts i18n (audit 2026-06) ─────────────────────────────────────────
    "Effacer la conversation": "Clear conversation",
    "Posez une question sur cette page…": "Ask a question about this page…",
    "Ouvrir / fermer l'assistant pédagogique": "Open / close the learning assistant",
    "Choisissez votre espace de travail": "Choose your workspace",
    "Installer le bridge PANDORA dans DaVinci →": "Install the PANDORA bridge in DaVinci →",
    "2.  Dans DaVinci : Espace de travail → Scripts → seedance_bridge": "2.  In DaVinci: Workspace → Scripts → seedance_bridge",
    "3.  Revenez ici et cliquez sur « Connecter » →": "3.  Come back here and click « Connect » →",
    "DaVinci — Studio requis pour le scripting": "DaVinci — Studio required for scripting",
    "Le bridge TCP est actif mais le scripting DaVinci ne répond pas.\n\nCette fonctionnalité nécessite DaVinci Resolve Studio.\n\nLa génération de clips fonctionne normalement.\nL'import automatique dans le Media Pool et la lecture\ndes clips DaVinci seront actifs avec la version Studio.": "The TCP bridge is active but DaVinci scripting is not responding.\n\nThis feature requires DaVinci Resolve Studio.\n\nClip generation works normally.\nAutomatic import into the Media Pool and playback\nof DaVinci clips will be available with the Studio version.",
    "▶  Qu'est-ce qu'un Mood ?": "▶  What is a Mood?",
    "Teste le prompt et l'ambiance du plan avant de lancer Seedance 2.0. L'image est générée à partir du prompt Seedance, de la valeur de plan, la focale, l'axe caméra, le mouvement, le lieu, l'heure et le style visuel du film. Ce n'est pas une pré-visualisation fidèle — c'est un outil pour valider l'atmosphère, l'éclairage et le prompt. Une fois validée, l'image active pourra être injectée comme référence dans Seedance 2.0.": "Test the shot's prompt and mood before launching Seedance 2.0. The image is generated from the Seedance prompt, the shot size, focal length, camera axis, movement, location, time and the film's visual style. It is not an exact preview — it's a tool to validate the atmosphere, lighting and prompt. Once validated, the active image can be injected as a reference in Seedance 2.0.",
    "Le scénario remanié apparaîtra ici après votre première instruction à Claude…\n\nUtilisez la zone de dialogue à droite pour co-écrire avec Claude.": "The reworked screenplay will appear here after your first instruction to Claude…\n\nUse the chat area on the right to co-write with Claude.",
    "Le conducteur remanié apparaîtra ici après votre première instruction à Claude…\n\nUtilisez la zone de dialogue à droite pour co-écrire avec Claude.": "The reworked rundown will appear here after your first instruction to Claude…\n\nUse the chat area on the right to co-write with Claude.",
    "💬  Dites à Claude ce que vous voulez changer.\nEx : « Garde la scène 3 intacte », « Rends les dialogues plus percutants »,\n« Développe l'acte 2 », « Coupe toutes les voix off »…": "💬  Tell Claude what you want to change.\nE.g.: « Keep scene 3 intact », « Make the dialogue punchier »,\n« Develop act 2 », « Cut all the voice-overs »…",
    "💬  Dites à Claude ce que vous voulez changer.\nEx : « Garde l'acte 3 intact », « Rends le drop plus percutant »,\n« Développe la montée de l'acte 2 », « Coupe les stroboscopes »…": "💬  Tell Claude what you want to change.\nE.g.: « Keep act 3 intact », « Make the drop punchier »,\n« Develop the build-up of act 2 », « Cut the strobes »…",
    "📎  Joindre des images pour enrichir les descriptions — max 4": "📎  Attach images to enrich the descriptions — max 4",
    "Efface le champ de saisie": "Clear the input field",
    "Ctrl+↵ pour envoyer": "Ctrl+↵ to send",
    "Vous devez accepter la charte pour utiliser PANDORA.": "You must accept the agreement to use PANDORA.",
    "✕  Annuler": "✕  Cancel",
    "Génère les vidéos (Seedance, Kling, Veo…) et les images de référence (portraits, décors…)": "Generates videos (Seedance, Kling, Veo…) and reference images (portraits, locations…)",
    "▶  Voir le tutoriel →": "▶  Watch the tutorial →",
    "⏳  La génération peut prendre du temps selon la longueur du scénario.\nSi vous utilisez un VPN, désactivez-le — il peut bloquer la connexion avec Claude.": "⏳  Generation may take a while depending on the screenplay length.\nIf you use a VPN, disable it — it may block the connection to Claude.",
    "Importer dans le Storyboard": "Import into the Storyboard",
    "La synchronisation va comparer votre storyboard avec le casting,\nles décors et les accessoires actuels. Elle se déroule en deux phases :": "Synchronization will compare your storyboard with the current cast,\nlocations and props. It runs in two phases:",
    "Choisir un template de style": "Choose a style template",
    "L'image sera envoyée à Seedance comme 4ᵉ référence visuelle (style)": "The image will be sent to Seedance as a 4th visual reference (style)",
    "＋  Ajouter un template…": "＋  Add a template…",
    "✕  Retirer le template": "✕  Remove template",
    "Ouvrir le dossier contenant le fichier audio": "Open the folder containing the audio file",
    "Les moteurs de génération vidéo (Seedance, Kling, Veo…) ne permettent pas encore d'incorporer un audio personnalisé par personnage directement dans la génération. L'injection multi-personnages avec timecodes — \"personnage A parle de T1 à T2, personnage B de T3 à T4\" — est prévue dans une prochaine version de PANDORA.\n\nEn attendant : les outils de synthèse vocale ci-dessous restent pleinement fonctionnels pour générer et prévisualiser les voix de vos personnages. L'audio produit peut ensuite être appliqué manuellement via LatentSync (onglet Modifier depuis DaVinci Resolve) ou intégré dans DaVinci Resolve.": "Video generation engines (Seedance, Kling, Veo…) do not yet allow embedding custom per-character audio directly into the generation. Multi-character injection with timecodes — \"character A speaks from T1 to T2, character B from T3 to T4\" — is planned for an upcoming version of PANDORA.\n\nIn the meantime: the voice synthesis tools below remain fully functional to generate and preview your characters' voices. The audio produced can then be applied manually via LatentSync (Edit from DaVinci Resolve tab) or integrated in DaVinci Resolve.",
    "FR/EN = voix disponibles en français · EN = anglais uniquement · résultats variables selon la voix": "FR/EN = voices available in French · EN = English only · results vary by voice",
    "Formats acceptés : MP3 · WAV · M4A · AAC · OGG  —  durée recommandée : 5–30 s  ·  Langue détectée automatiquement depuis le texte (FR, EN, ES, ZH…)": "Accepted formats: MP3 · WAV · M4A · AAC · OGG  —  recommended length: 5–30 s  ·  Language detected automatically from the text (FR, EN, ES, ZH…)",
    "Aucun personnage dans ce projet.": "No character in this project.",
    "Déconnecté · Clic gauche sur un slot = charger le clip sélectionné · Clic droit = déclencher (nécessite connexion)": "Disconnected · Left-click a slot = load the selected clip · Right-click = trigger (requires connection)",
    "Aucun clip trouvé\ndans ~/Videos/PANDORA/": "No clip found\nin ~/Videos/PANDORA/",
    "Configuration de la connexion Resolume et des clés API.": "Resolume connection and API keys configuration.",
    "Resolume Arena ou Avenue doit être lancé avec le serveur web activé :\nPréférences → Webserver → « Enable Webserver & REST API »  (port : 8080)": "Resolume Arena or Avenue must be running with the web server enabled:\nPreferences → Webserver → \"Enable Webserver & REST API\"  (port: 8080)",
    "Port Webserver :": "Webserver port:",
    "Toute la bibliothèque": "Whole library",
    "clip(s) reçus de la Vidéothèque": "clip(s) received from the Video library",
    "Régler le BPM de la composition": "Set the composition BPM",
    "Analyse d'abord le set dans le Conducteur (« Analyser le set »).":
        "Analyze the set first in the Conductor (« Analyze the set »).",
    "Envoyer vers Resolume": "Send to Resolume",
    "Mode show (enchaînement auto, calé mesure)": "Show mode (auto-chain, bar-snapped)",
    "Actualiser la bibliothèque": "Refresh library",
    "Re-scanne les clips du projet.": "Re-scans the project's clips.",
    "Affichage :": "View:",
    "Détails": "Details",
    "Grandes vignettes": "Large thumbnails",
    "Vider la couche": "Clear layer",
    "Vider TOUS les slots de la couche": "Clear ALL slots of layer",
    "Vide TOUS les slots de la couche choisie\n(spin « Couche » de l'envoi en file).":
        "Clears ALL slots of the chosen layer\n(the queue's « Layer » spin).",
    "Une couche par acte (SQ1 → couche 1…)": "One layer per act (SQ1 → layer 1…)",
    "Répartit les clips par acte : tous les SQ1 sur la 1re couche,\nles SQ2 sur la suivante, etc. (colonnes redémarrent à 1 par couche).\nDécoché : tout sur la couche choisie, colonnes consécutives.":
        "Distributes clips by act: all SQ1 on the 1st layer,\nSQ2 on the next, etc. (columns restart at 1 per layer).\nUnchecked: everything on the chosen layer, consecutive columns.",
    "Envoi : le clip sélectionné": "Sending: the selected clip",
    "Envoi :": "Sending:",
    "clips sélectionnés": "clips selected",
    "glisser un clip sur un slot · clic droit : déclencher · Maj+clic : vider":
        "drag a clip onto a slot · right click: trigger · Shift+click: clear",
    "Annuler la file": "Cancel queue",
    "Lancer la file d'attente": "Launch queue",
    "Ouvre le dossier de destination des upscales.": "Opens the upscales destination folder.",
    "Ouvre le dossier de destination du sound design.": "Opens the sound design destination folder.",
    "Ouvre le dossier de destination des clips.": "Opens the clips destination folder.",
    "Langues":                                   "Languages",
    "📦  Les 6 vues de la pièce  (sol · plafond · gauche · droite · avant · arrière)":
        "📦  The 6 views of the room  (floor · ceiling · left · right · front · back)",
    "Génération des 6 vues de la pièce…":        "Generating the 6 room views…",
    "Anglais  (recommandé)":                     "English  (recommended)",
    "Langue des dialogues — traduite automatiquement à l'envoi vers Seedance.\nAnglais recommandé (meilleur lipsync). Le prompt à l'écran n'est pas modifié.":
        "Dialogue language — translated automatically when sent to Seedance.\nEnglish recommended (best lipsync). The on-screen prompt is left unchanged.",
    "▸  Choisir les références": "▸  Choose references",
    "▾  Choisir les références": "▾  Choose references",
    "▸  Éléments récurrents  ·  casting · accessoires · véhicules":
        "▸  Recurring elements  ·  cast · props · vehicles",
    "▾  Éléments récurrents  ·  casting · accessoires · véhicules":
        "▾  Recurring elements  ·  cast · props · vehicles",

    # ── Studio IA Cinéma : onglets Sound Design + Upscaling (portés du Live) ──
    "Upscaling de vos clips": "Upscale your clips",
    "▸ La sortie garde le MÊME NOM que la source → Relink Media direct dans DaVinci.":
        "▸ The output keeps the SAME NAME as the source → direct Relink Media in DaVinci.",
    "Sonorise tes plans : un prompt son → SFX/ambiance, ou un clip vidéo → bande-son synchronisée (Mirelo SFX 1.6, ~$0.01/s).":
        "Add sound to your shots: a sound prompt → SFX/ambience, or a video clip → synchronized soundtrack (Mirelo SFX 1.6, ~$0.01/s).",
    "Vidéo → bande-son": "Video → soundtrack",
    "📁  Choisir un clip vidéo…": "📁  Choose a video clip…",
    "Aucun clip sélectionné": "No clip selected",
    "Choisir un clip vidéo": "Choose a video clip",
    "Choisis d'abord un clip vidéo.": "Choose a video clip first.",
    "Prompt son optionnel (anglais) pour orienter la bande-son. Laisse vide pour une sonorisation automatique du clip.":
        "Optional sound prompt (English) to guide the soundtrack. Leave empty for automatic clip scoring.",
    "Décris l'ambiance / les effets sonores (en anglais de préférence). Ex. « rain on a tin roof, distant thunder, no music, no vocals »":
        "Describe the ambience / sound effects (preferably in English). E.g. \"rain on a tin roof, distant thunder, no music, no vocals\"",
    "Statut": "Status",
    "Double-clic : lire le clip upscalé": "Double-click: play the upscaled clip",
    "Clic droit : retirer de la file": "Right click: remove from queue",
    "Annuler l'envoi": "Cancel sending",
    "Calage Resolume": "Resolume calibration",
    "CONTRÔLEUR RESOLUME": "RESOLUME CONTROLLER",
    "Connexion :": "Connection:",
    "couches × colonnes — clic gauche : charger le clip sélectionné · clic droit : déclencher":
        "layers × columns — left click: load selected clip · right click: trigger",
    "Extrait automatiquement le polygone de la façade et génère :\n• un preset Advanced Output (menu Presets de Resolume)\n• une mire de calage PNG spécifique au bâtiment.\nLe calage manuel des points devient une simple vérification.":
        "Automatically extracts the facade polygon and generates:\n• an Advanced Output preset (Resolume's Presets menu)\n• a building-specific PNG calibration card.\nManual point calibration becomes a simple check.",
    "Choisis d'abord la façade du bâtiment.": "Pick the building facade first.",
    "Choisis d'abord la façade du bâtiment (Conducteur → Référence bâtiment).":
        "Pick the building facade first (Conductor → Building reference).",
    "Façade non détectée — utilise « Isoler (fond noir) » d'abord.":
        "Facade not detected — use « Isolate (black background) » first.",
    "Calage généré": "Calibration generated",
    "preset": "preset",
    "mire": "calibration card",
    "Resolume : Advanced Output → Presets": "Resolume: Advanced Output → Presets",
    "Proteus  (polyvalent — recommandé)": "Proteus  (all-round — recommended)",
    "Artemis HQ  (footage propre)": "Artemis HQ  (clean footage)",
    "Artemis MQ  (footage moyen)": "Artemis MQ  (average footage)",
    "Gaia HQ  (rendu naturel)": "Gaia HQ  (natural render)",
    "Gaia CG  (rendu 3D / CG)": "Gaia CG  (3D / CG render)",
    "Nyx  (réduction de bruit)": "Nyx  (noise reduction)",
    "Starlight Mini  (qualité max, lent)": "Starlight Mini  (max quality, slow)",
    "Arrête la file : le plan en cours est abandonné,\nles plans restants sont conservés en attente.":
        "Stops the queue: the current shot is abandoned,\nremaining shots stay pending.",
    "Arrête la file : le clip en cours est abandonné,\nles clips restants sont conservés en attente.":
        "Stops the queue: the current clip is abandoned,\nremaining clips stay pending.",
    "File annulée": "Queue cancelled",
    "en attente": "pending",
    "Chaque clip est réglé : Play Once & Hold (joue une fois, tient sa\ndernière frame), Beat Snap 1 mesure, Autopilot « clip suivant ».\nDéclenche le 1er clip : toute la séquence se joue seule, au tempo.":
        "Each clip is set to: Play Once & Hold (plays once, holds its\nlast frame), Beat Snap 1 bar, Autopilot \"next clip\".\nTrigger the 1st clip: the whole sequence plays itself, on tempo.",
    "◈  Tester la connexion": "◈  Test connection",
    "La clé fal.ai est partagée avec PANDORA | Cinéma.\nElle est utilisée pour la génération de clips IA dans le module Live.": "The fal.ai key is shared with PANDORA | Cinéma.\nIt is used for AI clip generation in the Live module.",
    "Fonctionnalité optionnelle — ne fonctionne pas avec DaVinci Resolve (version gratuite/Lite). Requiert DaVinci Resolve Studio (version payante).": "Optional feature — does not work with DaVinci Resolve (free/Lite version). Requires DaVinci Resolve Studio (paid version).",
    "⚙  Installer le script PANDORA dans DaVinci Resolve Studio": "⚙  Install the PANDORA script in DaVinci Resolve Studio",
    "Installe le script pandora_send dans DaVinci Resolve Studio\n(Fusion/Scripts/Utility).\nPermet d'envoyer des clips vers AI Studio\n→ Modifier depuis DaVinci Resolve\nvia Espace de travail → Scripts → pandora_send.\n\nPour configurer un raccourci clavier dans DaVinci Resolve Studio :\nEspace de travail → Personnalisation du clavier\n→ Rechercher « pandora_send »\n→ Assigner votre raccourci (ex. Ctrl+Shift+P)": "Installs the pandora_send script in DaVinci Resolve Studio\n(Fusion/Scripts/Utility).\nLets you send clips to AI Studio\n→ Edit from DaVinci Resolve\nvia Workspace → Scripts → pandora_send.\n\nTo set a keyboard shortcut in DaVinci Resolve Studio:\nWorkspace → Keyboard Customization\n→ Search « pandora_send »\n→ Assign your shortcut (e.g. Ctrl+Shift+P)",
    "Installe le client :\n\npip install fal-client": "Install the client:\n\npip install fal-client",
    "Voulez-vous vraiment quitter le programme ?": "Are you sure you want to quit?",
    "Quitter sans sauvegarder": "Quit without saving",
    "DaVinci Resolve Studio requis — connectez le bridge pour activer cette option": "DaVinci Resolve Studio required — connect the bridge to enable this option",
    "💰  Génération facturée via fal.ai (Seedance 2.0)  ·  Tarifs détaillés dans le Manuel d'utilisation": "💰  Generation billed via fal.ai (Seedance 2.0)  ·  Detailed pricing in the User Manual",
    "● Étape 2/3 — Synchronisation LatentSync…": "● Step 2/3 — LatentSync synchronization…",
    "● Étape 3/3 — Import DaVinci…": "● Step 3/3 — DaVinci import…",
    "Après génération Seedance, resynchronise les lèvres de l'acteur\navec l'audio source du clip DaVinci (fal-ai/latentsync).\n⚠ Réencode via LatentSync → qualité moindre que le clip Seedance brut.\nImporte la vidéo lip-synced + la piste audio séparément dans DaVinci.\nDécoche pour garder le clip Seedance brut (un seul fichier, pleine qualité).": "After Seedance generation, resync the actor's lips\nwith the source audio of the DaVinci clip (fal-ai/latentsync).\n⚠ Re-encodes via LatentSync → lower quality than the raw Seedance clip.\nImports the lip-synced video + the audio track separately into DaVinci.\nUncheck to keep the raw Seedance clip (single file, full quality).",
    "Aucune clé API fal.ai n'est configurée.\n\nLa génération va tourner en mode simulation :\nles vidéos seront fictives et aucun fichier ne sera créé.\n\nPour générer de vraies vidéos, ajoutez votre clé fal.ai\ndans Paramètres, puis relancez.\n\nContinuer en mode simulation ?": "No fal.ai API key is configured.\n\nGeneration will run in simulation mode:\nvideos will be fake and no file will be created.\n\nTo generate real videos, add your fal.ai key\nin Settings, then try again.\n\nContinue in simulation mode?",
    "◎  Modifier un clip existant": "◎  Edit an existing clip",
    "Cet onglet permet de travailler sur un clip vidéo existant selon 3 modes :\n  • Générer un début  —  génère un nouveau clip à placer avant le clip source\n  • Générer une suite  —  génère un nouveau clip à placer après le clip source\n  • Nouveau rush  —  génère une nouvelle prise à partir du même clip\n\nPour utiliser un clip depuis DaVinci Resolve :\n  → Sélectionne le clip dans la timeline DaVinci\n  → Clique sur « Utiliser le clip DaVinci » ci-dessous\n  → Le nom du clip apparaît dans « Clip sélectionné »": "This tab lets you work on an existing video clip in 3 modes:\n  • Generate a beginning  —  generates a new clip to place before the source clip\n  • Generate a continuation  —  generates a new clip to place after the source clip\n  • New take  —  generates a new take from the same clip\n\nTo use a clip from DaVinci Resolve:\n  → Select the clip in the DaVinci timeline\n  → Click « Use DaVinci clip » below\n  → The clip name appears in « Selected clip »",
    "Connecte DaVinci Resolve via la barre de statut en haut.": "Connect DaVinci Resolve via the status bar at the top.",
    "Sélectionne un clip dans la timeline DaVinci puis réessaie.\n\nAstuce : clique sur le clip dans la timeline DaVinci\njuste avant de cliquer ce bouton.": "Select a clip in the DaVinci timeline then try again.\n\nTip: click the clip in the DaVinci timeline\njust before clicking this button.",
    "Décris ta scène... Utilise @image, @video, @audio pour référencer tes uploads.\nEx: génère une scène où @image marche dans la forêt, avec l'ambiance de @video.": "Describe your scene... Use @image, @video, @audio to reference your uploads.\nE.g.: generate a scene where @image walks in the forest, with the mood of @video.",
    "Utilisée par le bouton ✦ Améliorer pour optimiser tes prompts via Claude.": "Used by the ✦ Enhance button to optimize your prompts via Claude.",
    "Tester la connexion API": "Test API connection",
    "⊘ Ne pas envoyer": "⊘ Don't send",
    "🏛  Mode ancré — Seedance traite le décor comme un espace 3D réel (conserve l'architecture et les angles du lieu)": "🏛  Anchored mode — Seedance treats the location as a real 3D space (preserves the architecture and angles of the place)",
    "Inclure dans le prompt": "Include in the prompt",
    "Images de référence non transmises à Seedance": "Reference images not sent to Seedance",
    "L'upload des images de référence (personnages, décors, véhicules) a échoué. Vérifie que ta clé fal.ai est correcte dans les Paramètres du plugin.": "Uploading the reference images (characters, locations, vehicles) failed. Check that your fal.ai key is correct in the plugin Settings.",
    "Quand cochée, aucune image de référence (personnages, décors, accessoires, véhicules) n'est envoyée à Seedance — génération texte uniquement.": "When checked, no reference image (characters, locations, props, vehicles) is sent to Seedance — text-only generation.",
    "Chaque plan possède ses propres paramètres prédéfinis (prompt, focale, durée, casting…). Vous ne pouvez pas modifier les paramètres individuellement lors d'une sélection multiple.": "Each shot has its own preset parameters (prompt, focal length, duration, cast…). You cannot edit parameters individually during a multiple selection.",
    "Nombre de générations (1–10)\nEn mode multi-plan, répète chaque plan N fois.": "Number of generations (1–10)\nIn multi-shot mode, repeats each shot N times.",
    "◈  PANDORA — Prompt envoyé à Seedance": "◈  PANDORA — Prompt sent to Seedance",
    "traduit auto · sans upload images": "auto-translated · no image upload",
    "🔗  Recharger sur fal.ai →": "🔗  Top up on fal.ai →",
    "Décrivez le mouvement… (FR accepté)": "Describe the movement… (French accepted)",
    "Décrivez la scène en détail — Veo 3.1 génère vidéo + audio haute qualité…\n(FR accepté, traduit automatiquement en anglais)": "Describe the scene in detail — Veo 3.1 generates high-quality video + audio…\n(French accepted, automatically translated to English)",
    "Décrivez la scène en détail — Sora 2 génère une vidéo 1080p haute qualité…\n(FR accepté, traduit automatiquement en anglais)": "Describe the scene in detail — Sora 2 generates high-quality 1080p video…\n(French accepted, automatically translated to English)",
    "▸ Happy Horse 1.0 ★ : modèle Alibaba #1 Video Arena, 720p ou 1080p, T2V + I2V ($0.14–0.28/s).": "▸ Happy Horse 1.0 ★: Alibaba's #1 Video Arena model, 720p or 1080p, T2V + I2V ($0.14–0.28/s).",
    "▸ Kling O3 : Pro ($0.112–0.14/s), Standard ($0.084–0.112/s) et 4K (~$0.42/s), T2V + I2V avec image de fin.": "▸ Kling O3: Pro ($0.112–0.14/s), Standard ($0.084–0.112/s) and 4K (~$0.42/s), T2V + I2V with end frame.",
    "▸ Kling v3 Pro : I2V + T2V ($0.112–0.168/s) · Kling v3 4K : T2V ultra-def ($0.28–0.39/s).": "▸ Kling v3 Pro: I2V + T2V ($0.112–0.168/s) · Kling v3 4K: ultra-def T2V ($0.28–0.39/s).",
    "▸ PixVerse v6 : T2V + I2V 360p–1080p, 1 à 15 s, audio optionnel ($0.025–0.115/s).": "▸ PixVerse v6: T2V + I2V 360p–1080p, 1 to 15 s, optional audio ($0.025–0.115/s).",
    "▸ Veo 3.1 : Google, audio natif, 4/6/8 s, 720p → 4K — Pro $0.20–0.60/s · Fast $0.10–0.35/s · Lite $0.03–0.08/s.": "▸ Veo 3.1: Google, native audio, 4/6/8 s, 720p → 4K — Pro $0.20–0.60/s · Fast $0.10–0.35/s · Lite $0.03–0.08/s.",
    "▸ Sora 2 : OpenAI, 4 à 20 s, $0.10/s · Sora 2 Pro : 720p → 1080p natif, $0.30–0.70/s.": "▸ Sora 2: OpenAI, 4 to 20 s, $0.10/s · Sora 2 Pro: 720p → true 1080p, $0.30–0.70/s.",
    "▸ Nouveaux (09/2026) : Wan 3.0 (2-30 s, audio), LTX-2.3 Pro, Gemini Omni Flash 1.1, Grok Imagine 1.5 — T2V + I2V.": "▸ New (09/2026): Wan 3.0 (2-30 s, audio), LTX-2.3 Pro, Gemini Omni Flash 1.1, Grok Imagine 1.5 — T2V + I2V.",
    # Formulaires de l'onglet Moteurs relus le 24/09/2026 (fiches fal).
    "Générer l'audio (facturé en plus)": "Generate audio (billed extra)",
    "LTX-2 · 6 / 8 / 10 s · audio natif": "LTX-2 · 6 / 8 / 10 s · native audio",
    "LTX-2 · image-to-video · 6 / 8 / 10 s": "LTX-2 · image-to-video · 6 / 8 / 10 s",
    "Wan 2.7 · 720p / 1080p · 2-15 s": "Wan 2.7 · 720p / 1080p · 2-15 s",
    "Veo 3.1 · Google · audio natif · 4 / 6 / 8 s · 16:9 ou 9:16": "Veo 3.1 · Google · native audio · 4 / 6 / 8 s · 16:9 or 9:16",
    "Sora 2 · OpenAI · 720p · 4 / 8 / 12 / 16 / 20 s · 16:9 ou 9:16": "Sora 2 · OpenAI · 720p · 4 / 8 / 12 / 16 / 20 s · 16:9 or 9:16",
    "Veo 3.1 · image-to-video · 4 / 6 / 8 s": "Veo 3.1 · image-to-video · 4 / 6 / 8 s",
    "Veo 3.1 Fast · Google · 4 / 6 / 8 s · 16:9 ou 9:16": "Veo 3.1 Fast · Google · 4 / 6 / 8 s · 16:9 or 9:16",
    "Veo 3.1 Fast · image-to-video": "Veo 3.1 Fast · image-to-video",
    "Veo 3.1 Lite · Google · le moins cher des Veo": "Veo 3.1 Lite · Google · the cheapest Veo",
    "Veo 3.1 Lite · image-to-video": "Veo 3.1 Lite · image-to-video",
    "Sora 2 · image-to-video · 4 / 8 / 12 / 16 / 20 s": "Sora 2 · image-to-video · 4 / 8 / 12 / 16 / 20 s",
    "Sora 2 Pro · OpenAI · 4 / 8 / 12 / 16 / 20 s · 16:9 ou 9:16": "Sora 2 Pro · OpenAI · 4 / 8 / 12 / 16 / 20 s · 16:9 or 9:16",
    "Sora 2 Pro · image-to-video": "Sora 2 Pro · image-to-video",
    "Kling O3 Pro · 16:9 · 9:16 · 1:1 · audio en option": "Kling O3 Pro · 16:9 · 9:16 · 1:1 · optional audio",
    "Kling O3 Pro · première / dernière image": "Kling O3 Pro · first / last frame",
    "Kling O3 Standard · le Kling le moins cher": "Kling O3 Standard · the cheapest Kling",
    "Kling O3 Standard · première / dernière image": "Kling O3 Standard · first / last frame",
    "Wan 3.0 · audio natif · plan-séquence jusqu'à 30 s": "Wan 3.0 · native audio · single take up to 30 s",
    "Wan 3.0 · première / dernière image · 2-30 s": "Wan 3.0 · first / last frame · 2-30 s",
    "LTX-2.3 Pro · 6 / 8 / 10 s · 16:9 ou 9:16": "LTX-2.3 Pro · 6 / 8 / 10 s · 16:9 or 9:16",
    "LTX-2.3 Pro · première / dernière image": "LTX-2.3 Pro · first / last frame",
    "Gemini Omni Flash 1.1 · son natif · 16:9 ou 9:16": "Gemini Omni Flash 1.1 · native sound · 16:9 or 9:16",
    "Gemini Omni Flash 1.1 · première / dernière image": "Gemini Omni Flash 1.1 · first / last frame",
    "Grok Imagine 1.5 · xAI · son compris": "Grok Imagine 1.5 · xAI · sound included",
    "Grok Imagine 1.5 · image-to-video (le cadre suit l'image)": "Grok Imagine 1.5 · image-to-video (frame follows the image)",
    "Topaz Astra 2  (génératif, ~$0.30/s)": "Topaz Astra 2  (generative, ~$0.30/s)",
    # Studio Images — discussion copiable (26/09/2026).
    "Ctrl+C ou clic droit : copier le message": "Ctrl+C or right-click: copy the message",
    "Copier le message": "Copy the message",
    "Copier la sélection": "Copy the selection",
    # Studio Images — « Générer avec plusieurs moteurs » (sélection mémorisée, 26/09/2026).
    "Choisis les moteurs de génération": "Choose the generation engines",
    "Un par famille": "One per family",
    "Une image est générée par moteur coché, à la suite. Le nom du moteur termine chaque fichier. ⚠ Chaque moteur est facturé séparément. Ta sélection est gardée pour la prochaine fois, dans tous les projets.":
        "One image is generated per checked engine, one after another. The engine name ends each file name. ⚠ Each engine is billed separately. Your selection is kept for next time, in every project.",
    # Lèvres dans « Modifier des clips » (25/09/2026) — moteur au choix + audio fichier.
    "Synchronisation labiale — moteur au choix ci-contre · ⚠ réencode (qualité moindre) + audio sur piste séparée":
        "Lip sync — engine of your choice opposite · ⚠ re-encodes (lower quality) + audio on a separate track",
    "Audio pour les lèvres :": "Audio for the lips:",
    "Piste audio du clip source": "Source clip's audio track",
    "Fichier audio (doublage, voix enregistrée)…": "Audio file (dubbing, recorded voice)…",
    "Audio des lèvres manquant": "Lip-sync audio missing",
    "Choisissez le fichier audio (doublage, voix) à synchroniser avec « Parcourir… », ou repassez sur « Piste audio du clip source ».":
        "Choose the audio file (dubbing, voice) to sync with « Browse… », or switch back to « Source clip's audio track ».",
    "Choisir l'audio à synchroniser (doublage, voix)": "Choose the audio to sync (dubbing, voice)",
    "Tous les fichiers (*)": "All files (*)",
    "Synchronisation labiale": "Lip sync",
    "Lèvres": "Lips",
    "lèvres ✗": "lips ✗",
    "ffmpeg non détecté — installez ffmpeg et ajoutez-le au PATH pour activer la synchronisation labiale.":
        "ffmpeg not detected — install ffmpeg and add it to PATH to enable lip sync.",
    "Après génération, resynchronise les lèvres avec l'audio choisi ci-dessous (piste du clip source, ou fichier de doublage). ⚠ Réencode → qualité moindre ; la vidéo lip-synced et sa piste audio sont enregistrées séparément.":
        "After generation, re-syncs the lips with the audio chosen below (source clip's track, or a dubbing file). ⚠ Re-encodes → lower quality; the lip-synced video and its audio track are saved separately.",
    "Sync 2 Pro · $5/min — studio, gros plans": "Sync 2 Pro · $5/min — studio, close-ups",
    "Sync-3 · $8/min — 2026 · le plus récent, image par image": "Sync-3 · $8/min — 2026 · the newest, frame-accurate",
    "VEED v2 · ~$4.20/min — polyvalent": "VEED v2 · ~$4.20/min — all-round",
    "Sync 2 · $3/min — conversationnel": "Sync 2 · $3/min — conversational",
    "Kling Lipsync · ~$0.84/min — 2026 · clips de 2 à 10 s": "Kling Lipsync · ~$0.84/min — 2026 · 2 to 10 s clips",
    "LatentSync · $0.20 / clip — éco (2025) · jusqu'à 40 s": "LatentSync · $0.20 / clip — budget (2025) · up to 40 s",
    # Messages de crédit : le BON compte est nommé (core/worker, 25/09/2026).
    "Crédits du fournisseur IA TEXTE (Anthropic/OpenAI…) épuisés — la préparation du prompt (traduction, analyse d'image, composition) a échoué. Le compte fal.ai n'est pas en cause.\nRechargez ce compte (console.anthropic.com → Plans & Billing) ou changez de fournisseur dans Paramètres → Assistant IA.":
        "Text-AI provider credits (Anthropic/OpenAI…) exhausted — preparing the prompt (translation, image analysis, composition) failed. The fal.ai account is not the cause.\nTop up that account (console.anthropic.com → Plans & Billing) or switch provider in Settings → AI Assistant.",
    # « Changer le décor · acteurs intacts » + refus des visages réels (28/09/2026).
    "Changer le décor · acteurs intacts (détourage + recomposition)":
        "Change the set · actors untouched (cut-out + compositing)",
    "CHANGER LE DÉCOR · ACTEURS INTACTS": "CHANGE THE SET · ACTORS UNTOUCHED",
    "Les acteurs sont détourés puis recomposés tels quels sur le nouveau décor : aucun modèle génératif ne touche à leurs visages, à leurs lèvres ni au son. Décrivez dans la consigne le décor seul, sans les personnages.":
        "The actors are cut out, then composited back as they are onto the new set: no generative model touches their faces, their lips or the sound. Describe the set alone in the instruction, without the characters.",
    "Image générée d'après la consigne": "Image generated from the instruction",
    "Vidéo générée d'après la consigne (Seedance 2.0, décor animé)":
        "Video generated from the instruction (Seedance 2.0, animated set)",
    "Image de référence telle quelle": "Reference image as is",
    "Fichier fourni (image ou vidéo)…": "Your own file (image or video)…",
    "Le décor est généré d'après la consigne ; l'image de référence, si vous en mettez une, lui sert de modèle.":
        "The set is generated from the instruction; the reference image, if you add one, serves as its model.",
    "Seedance 2.0 génère un décor animé SANS personne, de la durée du plan (4 à 15 s, bouclé au-delà) ; l'image de référence, si vous en mettez une, devient sa première image.":
        "Seedance 2.0 generates an animated set with NO people, as long as the shot (4 to 15 s, looped beyond); the reference image, if you add one, becomes its first frame.",
    "L'image de référence devient le décor, recadrée au format du plan (0 $).":
        "The reference image becomes the set, cropped to the shot's format ($0).",
    "Une image ou une vidéo de votre choix devient le décor, recadrée au format du plan (0 $).":
        "An image or a video of your choice becomes the set, cropped to the shot's format ($0).",
    "Moteur d'image": "Image engine",
    "Choisir le décor…": "Choose the set…",
    "Aucun fichier choisi": "No file chosen",
    "Harmoniser la couleur des acteurs avec le décor (local, gratuit)":
        "Match the actors' color to the set (local, free)",
    "Rééclairage IA des acteurs, expérimental (ID-V2V · ~0,20 $/s · sortie 720p · visages ressemblants, plus identiques au pixel)":
        "AI relighting of the actors, experimental (ID-V2V · ~$0.20/s · 720p output · faces look alike, no longer pixel-identical)",
    "Détourage VEED ~0,02 $/s · décor : image ~0,03 à 0,08 $, vidéo Seedance ~0,30 $/s, ou 0 $ avec votre image ou votre fichier. Limites : les ombres portées des acteurs disparaissent, et le décor ne suit pas un mouvement de caméra.":
        "VEED cut-out ~$0.02/s · set: image ~$0.03 to $0.08, Seedance video ~$0.30/s, or $0 with your image or file. Limits: the actors' cast shadows disappear, and the set does not follow a camera move.",
    "Choisir le décor (image ou vidéo)": "Choose the set (image or video)",
    "Images et vidéos": "Images and videos",
    "Changer le décor · acteurs intacts : décrivez le décor seul, sans les personnages. Détourage VEED puis recomposition sur votre machine : visages, lèvres et son identiques au clip source.":
        "Change the set · actors untouched: describe the set alone, without the characters. VEED cut-out, then compositing on your machine: faces, lips and sound identical to the source clip.",
    "⚠ Seedance refuse le plus souvent les clips où l'on voit des visages réalistes (filtre de ByteDance, le même chez tous les distributeurs). Pour garder vos acteurs : « Changer le décor · acteurs intacts », HappyHorse, Kling O3 ou Wan 2.7.":
        "⚠ Seedance usually refuses clips showing realistic faces (ByteDance's filter, the same at every distributor). To keep your actors: « Change the set · actors untouched », HappyHorse, Kling O3 or Wan 2.7.",
    "Décor manquant": "Set missing",
    "Choisissez le fichier du nouveau décor (image ou vidéo) avec « Choisir le décor… ».":
        "Choose the new set's file (image or video) with « Choose the set… ».",
    "Ajoutez l'image du nouveau décor en « Image de référence » :":
        "Add the new set's image as « Reference image »:",
    "changer le décor": "changing the set",
    "Refusé : visages de personnes réelles (filtre du moteur)":
        "Refused: real people's faces (engine filter)",
    "Refusé par le filtre de contenu du moteur": "Refused by the engine's content filter",
    "non lancé (file arrêtée)": "not started (queue stopped)",
    "Le moteur": "The engine",
    "a refusé ce clip : visages de personnes réelles.": "refused this clip: real people's faces.",
    "C'est le filtre du propriétaire du modèle (ByteDance pour Seedance), le même chez tous les distributeurs : fal.ai n'est pas en cause.":
        "This is the model owner's filter (ByteDance for Seedance), the same at every distributor: fal.ai is not the cause.",
    "Pour garder vos acteurs : « Changer le décor · acteurs intacts », HappyHorse, Kling O3 ou Wan 2.7.":
        "To keep your actors: « Change the set · actors untouched », HappyHorse, Kling O3 or Wan 2.7.",
    "a refusé ce clip (filtre de contenu) :": "refused this clip (content filter):",
    "Refusé : droits d'auteur (filtre du moteur)": "Refused: copyright (engine filter)",
    "a refusé la vidéo générée : ressemblance possible avec une œuvre protégée (droits d'auteur).":
        "refused the generated video: possible resemblance to a protected work (copyright).",
    "C'est le contrôle du propriétaire du modèle (ByteDance pour Seedance), appliqué à l'image produite et non au prompt ; il n'est pas déterministe.":
        "This is the model owner's check (ByteDance for Seedance), applied to the generated image rather than the prompt; it is not deterministic.",
    "Écartez ce qui évoque une œuvre connue (scène de film célèbre, personnage, marque, logo), puis relancez.":
        "Remove anything that evokes a known work (famous film scene, character, brand, logo), then try again.",
    "(refus prononcé sur la vidéo produite, après le calcul)":
        "(refused on the generated video, after rendering)",
    "Image de fin (optionnel)": "End image (optional)",
    "Le prompt est requis.": "A prompt is required.",
    "Le prompt est requis pour Kling T2V.": "A prompt is required for Kling T2V.",
    "Le prompt est requis pour Kling v3 4K.": "A prompt is required for Kling v3 4K.",
    "Le prompt est requis pour Veo 3.1.": "A prompt is required for Veo 3.1.",
    "Le prompt est requis pour Happy Horse.": "A prompt is required for Happy Horse.",
    "Le prompt est requis pour Kling O3 4K.": "A prompt is required for Kling O3 4K.",
    "Le prompt est requis pour PixVerse v6.": "A prompt is required for PixVerse v6.",
    "Le prompt est requis pour Sora 2.": "A prompt is required for Sora 2.",
    "Image requise pour PixVerse I2V.": "Image required for PixVerse I2V.",
    "⤷ Modifier": "⤷ Edit",
    "Envoyer vers « Modifier depuis DaVinci Resolve »": "Send to « Edit from DaVinci Resolve »",
    "Vidéothèque — bibliothèque des vidéos générées": "Video Library — library of generated videos",
    "▸ Cliquez sur ⤷ Modifier pour envoyer vers « Modifier depuis DaVinci Resolve ».": "▸ Click ⤷ Edit to send to « Edit from DaVinci Resolve ».",
    "▸ Le bouton 📁 ouvre directement le dossier de destination dans l'explorateur.": "▸ The 📁 button opens the destination folder directly in the file explorer.",
    "Ouvrir le log d'erreurs d'extraction dans le Bloc-notes": "Open the extraction error log in Notepad",
    "📁  Ouvrir le dossier": "📁  Open folder",
    "La génération n'a pas pu démarrer.\n\nRechargez votre compte sur fal.ai/dashboard\npour continuer à utiliser PANDORA.": "Generation could not start.\n\nTop up your account on fal.ai/dashboard\nto keep using PANDORA.",
    "Optimiser avec Claude\nAméliore le prompt via l'API Anthropic pour de meilleurs résultats.": "Optimize with Claude\nImproves the prompt via the Anthropic API for better results.",
    "Activé : l'optimisation Claude s'exécute automatiquement quand c'est pertinent.\nDésactivé : Claude n'intervient que si vous cliquez explicitement sur le bouton.": "Enabled: Claude optimization runs automatically when relevant.\nDisabled: Claude only acts when you explicitly click the button.",
    "Lectrosonics (Sans fil)": "Lectrosonics (Wireless)",
    "Zaxcom (Sans fil)": "Zaxcom (Wireless)",
    "Wisycom (Sans fil)": "Wisycom (Wireless)",
    "Lever du soleil": "Sunrise",
    "Coucher du soleil": "Sunset",
    "Traduction du prompt…": "Translating prompt…",
    "Composition du prompt vidéo (prose anglaise)…": "Composing the video prompt (English prose)…",
    "Analyse de l'image de style…": "Analyzing style image…",
    "Suppression du fond…": "Removing background…",
    "Encodage de l'image…": "Encoding image…",
    "Upload de la photo (mode mock)…": "Uploading photo (mock mode)…",
    "Analyse du visage (mode mock)…": "Analyzing face (mock mode)…",
    "Assemblage du character sheet…": "Assembling character sheet…",
    "✗  Resolve non accessible": "✗  Resolve not reachable",
    "Resolve non disponible": "Resolve unavailable",
    "Aucun projet DaVinci ouvert": "No DaVinci project open",
    "DaVinci Resolve non accessible — DaVinci Studio requis.": "DaVinci Resolve not reachable — DaVinci Studio required.",
    "Aucune timeline ouverte dans DaVinci.": "No timeline open in DaVinci.",
    "Ancre le rendu dans le filmage réel — ARRI 35mm, grain argentique, peau naturelle, no CGI, no 3D  ·  Automatiquement ignoré si le style 'Film réaliste' ou 'Photoréaliste' est actif (déjà inclus)": "Anchors the render in real footage — ARRI 35mm, film grain, natural skin, no CGI, no 3D  ·  Automatically ignored if the 'Realistic film' or 'Photorealistic' style is active (already included)",
    "Utilise la dernière frame du plan précédent comme point de départ (I2V) — enchaîne les plans comme un Extend": "Uses the last frame of the previous shot as the starting point (I2V) — chains shots together like an Extend",

    # ── Lot 1 — valeurs d'enum + menus storyboard + dialog_shot (audit 2026-06) ─
    'Fixe': 'Static',
    'Panoramique horizontal': 'Horizontal pan',
    'Panoramique vertical': 'Vertical tilt',
    'Travelling avant': 'Dolly in',
    'Zoom avant': 'Zoom in',
    'Grue / Drone': 'Crane / Drone',
    'Sphérique': 'Spherical',
    'Anamorphique': 'Anamorphic',
    'Jour': 'Day',
    'Nuit': 'Night',
    'Normale': 'Normal',
    'Ralenti': 'Slow motion',
    'Accéléré': 'Fast motion',
    'Vue subjective': 'POV (subjective)',
    'Autre': 'Other',
    'GP — Gros Plan': 'CU — Close-Up',
    'GM — Grand Médium': 'MCU — Medium Close-Up',
    'PM — Plan Moyen': 'MS — Medium Shot',
    'PP — Plan Poitrine': 'MS — Chest Shot',
    'PL — Plan Large': 'WS — Wide Shot',
    "PE — Plan d'Ensemble": 'FS — Full Shot',
    'PTG — Plan Très Général': 'EWS — Extreme Wide Shot',
    '— Aucune —': '— None —',
    'Axe Caméra': 'Camera Axis',
    'Heure précise…': 'Specific time…',
    'Heure (ex : 14h30, 07h00) :': 'Time (e.g. 14:30, 07:00):',
    '✎  Saisir une valeur…': '✎  Enter a value…',
    'Distance sujet-caméra': 'Subject-camera distance',
    'Distance (ex : 4m, 4.5m, 12m) :': 'Distance (e.g. 4m, 4.5m, 12m):',
    'Modifier la séquence': 'Edit sequence',
    'N° de séquence': 'Sequence no.',
    'Choisir un décor': 'Choose a location',
    'Sélectionner un décor': 'Select a location',
    'Aucun décor créé dans ce projet.': 'No location created in this project.',
    'Aucun élément disponible.': 'No item available.',
    'Voir / générer le Mood de ce plan': "View / generate this shot's Mood",
    'Aucun découpage': 'No breakdown',
    "Ex: La fuite, L'affrontement…": 'E.g. The escape, The showdown…',
    '✦  Améliorer': '✦  Enhance',
    'Numéro de séquence': 'Sequence number',
    'N° du plan dans la séquence — ex: 3 → Plan 1/3': 'Shot no. within the sequence — e.g. 3 → Shot 1/3',
    'Ex: Prison, Voiture Nuit, Concert…': 'E.g. Prison, Car Night, Concert…',
    'Ex: Le chanteur est assis sur la banquette…': 'E.g. The singer is sitting on the bench seat…',
    'ex : 14h30, Jour…': 'e.g. 14:30, Day…',
    'Ex: Face table côté Raoul, légère 3/4…': "E.g. Facing the table on Raoul's side, slight 3/4…",
    'Ex: PÈRE + MÈRE côté gauche, SARAH + RAOUL côté droit': 'E.g. FATHER + MOTHER on the left, SARAH + RAOUL on the right',
    'Ex: RAOUL (gros plan)': 'E.g. RAOUL (close-up)',
    'Ex: SARAH (amorce épaule), PÈRE hors-champ': 'E.g. SARAH (shoulder framing), FATHER off-screen',
    'Ex: RAOUL (perche)': 'E.g. RAOUL (boom mic)',

    # ── Lot 2 — CRUD pages, éléments, créatif, studio, assistant (audit 2026-06) ─
    '✦  Créer un personnage': '✦  Create a character',
    '✕  Supprimer tout le casting': '✕  Delete all cast',
    'Aucun personnage.\nClique sur ✦ Créer un personnage pour commencer.': 'No characters.\nClick ✦ Create a character to get started.',
    'Supprimer tout le casting': 'Delete all cast',
    'Importer des portraits': 'Import portraits',
    'Usage des références': 'Reference usage',
    'Style de génération': 'Generation style',
    '↓  Suffix de style injecté (modifiable) :': '↓  Injected style suffix (editable):',
    "Vide — sélectionnez un Style d'image ci-dessus ou définissez le Style du projet": 'Empty — select an Image style above or set the Project style',
    '🎬  Character Sheet 5 vues': '🎬  Character Sheet 5 views',
    '📷  Portrait classique': '📷  Classic portrait',
    '🌟  Inspiration  —  Claude enrichit le prompt': '🌟  Inspiration  —  Claude enriches the prompt',
    '🎨  Style pictural  —  extrait et applique le style visuel': '🎨  Pictorial style  —  extracts and applies the visual style',
    '🧑  Référence de visage  —  génère le portrait avec ce visage': '🧑  Face reference  —  generates the portrait with this face',
    # Fidélité exacte (fix 2026-07-16) : la photo part réellement au moteur
    "🎯  Fidélité exacte  —  la photo part au moteur (NB2 Edit)":
        "🎯  Exact fidelity  —  the photo is sent to the engine (NB2 Edit)",
    "1re image → envoyée au moteur (NB2 Edit)":
        "1st image → sent to the engine (NB2 Edit)",
    "Fidélité exacte — la photo sera envoyée au moteur ✓":
        "Exact fidelity — the photo will be sent to the engine ✓",
    "Voir le Manuel d'utilisation pour tous les tarifs": 'See the User Manual for all pricing',
    'Aucun portrait\ngénéré': 'No portrait\ngenerated',
    '✓  Activer': '✓  Activate',
    '🎙  Doublage': '🎙  Dubbing',
    '🔄  Générer à nouveau': '🔄  Regenerate',
    '✨  Générer avec HMC': '✨  Generate with HMC',
    'Assignés à ce personnage': 'Assigned to this character',
    'Autres éléments HMC': 'Other HMC items',
    'Catégorie :': 'Category:',
    'Toutes': 'All',
    '✦  Créer un décor': '✦  Create a location',
    '✕  Tout supprimer': '✕  Delete all',
    'Tout supprimer': 'Delete all',
    'Aucun décor.\nClique sur ✦ Créer un décor pour commencer.': 'No locations.\nClick ✦ Create a location to get started.',
    'Non assigné': 'Unassigned',
    'Supprimer tous les décors': 'Delete all locations',
    '✦  Créer un accessoire': '✦  Create a prop',
    'Aucun accessoire.\nClique sur ✦ Créer un accessoire pour commencer.': 'No props.\nClick ✦ Create a prop to get started.',
    'Supprimer tous les accessoires': 'Delete all props',
    'Ex: Château médiéval en ruines': 'E.g.: Medieval castle ruins',
    'Optimiser avec Claude\nAdapté aux décors de production cinéma.': 'Optimize with Claude\nTailored for cinema production locations.',
    'Claude enrichit le prompt': 'Claude enriches the prompt',
    '📁  Importer une image depuis le disque': '📁  Import an image from disk',
    'Ex: Montre en or victorienne': 'E.g.: Victorian gold watch',
    'Optimiser avec Claude\nAdapté aux accessoires de production cinéma.': 'Optimize with Claude\nTailored for cinema production props.',
    'Intérieur': 'Interior',
    'Extérieur': 'Exterior',
    'Urbain': 'Urban',
    'Aquatique': 'Water',
    'Aérien': 'Aerial',
    'Fantastique': 'Fantasy',
    'Industriel': 'Industrial',
    'Bijoux': 'Jewelry',
    'Armes': 'Weapons',
    'Électronique': 'Electronics',
    'Mobilier': 'Furniture',
    'Vêtement': 'Clothing',
    'Véhicule': 'Vehicle',
    'Autre…': 'Other…',
    'Habillage · Maquillage · Coiffure': 'Costume · Makeup · Hair',
    '✦  Créer un élément HMC': '✦  Create an HMC item',
    'Supprimer tout le HMC': 'Delete all HMC',
    'Aucun élément HMC.\nClique sur ✦ Créer un élément HMC pour commencer.': 'No HMC items.\nClick ✦ Create an HMC item to get started.',
    'Habit': 'Costume',
    '✦  Créer un véhicule': '✦  Create a vehicle',
    'Aucun véhicule.\nClique sur ✦ Créer un véhicule pour commencer.': 'No vehicles.\nClick ✦ Create a vehicle to get started.',
    'Supprimer tous les véhicules': 'Delete all vehicles',
    'Ex: La Citroën DS noire de Viktor': "E.g.: Viktor's black Citroën DS",
    'Tous': 'All',
    'Moto': 'Motorcycle',
    'Camion': 'Truck',
    'Bateau': 'Boat',
    'Avion': 'Plane',
    'Vélo': 'Bicycle',
    'Voiture': 'Car',
    'Heure du jour': 'Time of day',
    'Saison': 'Season',
    'Vue': 'View',
    'Palette couleurs': 'Color palette',
    'Finition': 'Finish',
    'Peinture': 'Painting',
    'Aquarelle': 'Watercolor',
    'Rendu 3D': '3D render',
    'Croquis': 'Sketch',
    'Naturel': 'Natural',
    'Dramatique': 'Dramatic',
    'Charismatique': 'Charismatic',
    'Neutre': 'Neutral',
    'Aube': 'Dawn',
    'Matin': 'Morning',
    'Midi': 'Noon',
    'Brumeux': 'Foggy',
    'Nuageux': 'Cloudy',
    'Pluvieux': 'Rainy',
    'Orageux': 'Stormy',
    'Neigeux': 'Snowy',
    'Printemps': 'Spring',
    'Été': 'Summer',
    'Automne': 'Autumn',
    'Hiver': 'Winter',
    'Cuir': 'Leather',
    'Tissu': 'Fabric',
    'Bois': 'Wood',
    'Or': 'Gold',
    'Argent': 'Silver',
    'Pierre': 'Stone',
    'Plastique': 'Plastic',
    'Neuf': 'New',
    'Usé': 'Worn',
    'Vieilli': 'Aged',
    'Poli': 'Polished',
    'Mat': 'Matte',
    'Profil': 'Profile',
    'Contemporain': 'Contemporary',
    'Victorien': 'Victorian',
    'Futuriste': 'Futuristic',
    'Haute Couture': 'Haute couture',
    'Formel': 'Formal',
    'Fantaisie': 'Fantasy',
    'Chaud': 'Warm',
    'Froid': 'Cool',
    'Vif': 'Vibrant',
    'Brillant': 'Gloss',
    'Militaire': 'Military',
    '3/4 Avant': '3/4 front',
    '3/4 Arrière': '3/4 rear',
    'Dessus': 'Top-down',
    'Zoom lent': 'Slow zoom',
    'Calme': 'Calm',
    'Contrejour': 'Backlit',
    'Libre': 'Free',
    'Rythme': 'Pace',
    'Rendu': 'Rendering',
    'Prof. de champ': 'Depth of field',
    'Dynamique': 'Dynamic',
    'Subtil': 'Subtle',
    'Lent': 'Slow',
    'Rapide': 'Fast',
    'Douce': 'Soft',
    'Riche': 'Rich',
    'Net': 'Sharp',
    'Flou': 'Blurry',
    'Corps de caméra · Optiques · Filtres · Microphone': 'Camera body · Optics · Filters · Microphone',
    'Microphone principal du tournage — injecté dans les paramètres sonores des prompts.': 'Main production microphone — injected into the sound parameters of prompts.',
    "Génération d'ambiances sonores & bruitages IA": 'AI sound atmospheres & SFX generation',
    "🎵  Générer l'ambiance": '🎵  Generate atmosphere',
    'Initialisation…': 'Initializing…',
    'Raccord automatique': 'Auto continuity',
    "Changement d'angle toutes les 2 secondes": 'Camera angle change every 2 seconds',
    'Format :': 'Format:',
    'Audio :': 'Audio:',
    'Natif': 'Native',
    'Nouveau rush': 'New take',
    'Clip source': 'Source clip',
    'Dossier de sortie des clips': 'Output folder for clips',
    '▼  CONSEILS': '▼  TIPS',
    '▼  GUIDE COMPLET': '▼  FULL GUIDE',
    '▶  CONSEILS': '▶  TIPS',
    '▶  GUIDE COMPLET': '▶  FULL GUIDE',
    '✦  Demander': '✦  Ask',
    'Renommez un projet en cliquant sur son nom dans la fiche.': 'Rename a project by clicking its name in the record.',
    'Changez de projet depuis cette page sans quitter PANDORA.': 'Switch projects from this page without leaving PANDORA.',
    "'Mise en page PANDORA' structure le texte en blocs plans optimisés pour Seedance.": "'PANDORA formatting' structures the text into shot blocks optimized for Seedance.",
    "Versions nommées (✚/✕) et undo/redo (↩/↪) pour revenir à n'importe quel état.": 'Named versions (✚/✕) and undo/redo (↩/↪) to return to any state.',
    "'⟳ Synchronisation' aligne les prompts avec les noms actuels du casting/décors.": "'⟳ Sync' aligns prompts with the current casting/location names.",
    'Assignez personnages et décors à chaque plan — ils servent de références Seedance.': 'Assign characters and locations to each shot — they serve as Seedance references.',
    'Personnages du film — portraits et références Seedance.': 'Film characters — portraits and Seedance references.',
    'Les portraits servent de références visuelles dans Seedance.': 'Portraits serve as visual references in Seedance.',
    "La 'Fiche 4 vues' génère face, 3/4, profil et dos pour plus de cohérence.": "The '4-view sheet' generates front, 3/4, profile and back for more coherence.",
    'Lieux de tournage — visuels de référence pour Seedance.': 'Shooting locations — reference visuals for Seedance.',
    "L'image du décor est envoyée automatiquement comme référence visuelle à Seedance.": 'The location image is sent automatically as a visual reference to Seedance.',
    'Les accessoires assignés à un plan sont envoyés comme références visuelles à Seedance.': 'Props assigned to a shot are sent as visual references to Seedance.',
    'HMC = Habillage, Maquillage, Coiffure.': 'HMC = Costume, Makeup, Hair.',
    "Partagez ces références avec l'équipe costume/maquillage.": 'Share these references with the costume/makeup team.',
    'Les véhicules assignés à un plan sont envoyés comme références visuelles à Seedance.': 'Vehicles assigned to a shot are sent as visual references to Seedance.',
    'Studio IA': 'AI Studio',
    'Génération vidéo IA — 13 moteurs dont Seedance, Kling, Veo 3.1.': 'AI video generation — 13 engines including Seedance, Kling, Veo 3.1.',
    "Si des personnages/décors sont assignés, le mode référence s'active.": 'If characters/locations are assigned, reference mode activates.',
    'Utilisez Ctrl+S pour une sauvegarde manuelle.': 'Use Ctrl+S for a manual save.',
    'Durée du plan': 'Shot duration',
    'Durée (1 — {max} secondes) :': 'Duration (1 — {max} seconds):',
    # Distributeurs vidéo — Studio, ordre de priorité, Paramètres (04/10/2026)
    "Distributeur": "Distributor",
    "Qui vend la génération : le moteur est le même partout, seuls le prix et les options "
    "changent. Le distributeur choisi ici passe en tête de l'ordre de priorité "
    "(Paramètres → Distribution des vidéos).":
        "Who sells the generation: the engine is the same everywhere, only the price and "
        "options change. The distributor chosen here moves to the top of the priority "
        "order (Settings → Video distribution).",
    "ne vend pas ce moteur": "does not sell this engine",
    "clé manquante (Paramètres)": "key missing (Settings)",
    "désactivé (Paramètres)": "disabled (Settings)",
    "Mono : {name} seul.": "Mono: {name} only.",
    "Ordre : {names} — pour chaque plan, le premier qui sait le faire.":
        "Order: {names} — for each shot, the first one able to do it.",
    "Aucun distributeur activé ne peut servir {engine} : {why}":
        "No enabled distributor can serve {engine}: {why}",
    "Plans sans image : {name} ({why}).": "Shots without images: {name} ({why}).",
    "Plans avec images : {name} ({why}).": "Shots with images: {name} ({why}).",
    "Aucun distributeur activé ne peut recevoir d'images ({why}) : les options qui en "
    "envoient sont désactivées. BytePlus et Runware les reçoivent directement.":
        "No enabled distributor can receive images ({why}): the options that send them "
        "are disabled. BytePlus and Runware receive them directly.",
    "Aucun distributeur activé ne peut recevoir d'images : {why}":
        "No enabled distributor can receive images: {why}",
    "Aucun distributeur activé ne propose l'image de début / fin sur ce moteur : {why}":
        "No enabled distributor offers start / end frames on this engine: {why}",
    "Aucun distributeur activé ne permet de couper le son sur ce moteur : {why}":
        "No enabled distributor can turn the sound off on this engine: {why}",
    # Recomposition du prompt à la demande / automatique (04/10/2026)
    "✦  Recomposer le prompt": "✦  Recompose the prompt",
    "Réécrit le prompt avec l'IA pour le moteur choisi (un appel payant). Votre texte "
    "retouché à la main sera remplacé.":
        "Rewrites the prompt with the AI for the chosen engine (one paid call). Your "
        "hand-edited text will be replaced.",
    "Recomposer automatiquement": "Recompose automatically",
    "Coché : le prompt est réécrit par l'IA dès que le plan s'affiche. Décoché : "
    "seulement quand vous cliquez « Recomposer » — un prompt déjà composé reste affiché "
    "sans nouvel appel. Le choix est mémorisé.":
        "Checked: the prompt is rewritten by the AI as soon as the shot is shown. "
        "Unchecked: only when you click « Recompose » — an already composed prompt stays "
        "shown without a new call. The choice is remembered.",
    "prompt du plan — non recomposé (automatique désactivé)":
        "shot prompt — not recomposed (automatic off)",
    "texte du plan — recomposition automatique désactivée (« Recomposer » pour la lancer)":
        "shot text — automatic recomposition off (« Recompose » to run it)",
    # Menu « Prompt » de la barre Storyboard (04/10/2026)
    "AFFICHAGE DE LA COLONNE": "COLUMN DISPLAY",
    "FORME DU PROMPT": "PROMPT FORM",
    "prompt final uniquement": "final prompt only",
    "structuré": "structured",
    "Vue de la colonne Prompt et forme du prompt final.":
        "Prompt column view and final prompt form.",
    # Sections repliables des Paramètres (04/10/2026)
    "Général": "General",
    "Assistant IA": "AI assistant",
    "Distribution des vidéos": "Video distribution",
    "DaVinci Resolve Studio": "DaVinci Resolve Studio",
    "Paramètres avancés": "Advanced settings",
    "thème · double écran · manuel · dossier des projets":
        "theme · dual screen · manual · projects folder",
    "envoi des clips dans la timeline": "sending clips to the timeline",
    "MiniMax H3 en local · ComfyUI · modules externes":
        "Local MiniMax H3 · ComfyUI · external modules",
    "fal.ai {a} · Anthropic {b}": "fal.ai {a} · Anthropic {b}",
    "▶  Moteur IA par tâche": "▶  AI engine per task",
    "▼  Moteur IA par tâche": "▼  AI engine per task",
    "▶  Clés API facultatives  (OpenAI, Mistral, Kimi, GLM…)":
        "▶  Optional API keys  (OpenAI, Mistral, Kimi, GLM…)",
    "▼  Clés API facultatives  (OpenAI, Mistral, Kimi, GLM…)":
        "▼  Optional API keys  (OpenAI, Mistral, Kimi, GLM…)",
    "Deux clés obligatoires — fal.ai (vidéos, images, son) et Claude (scénario, storyboard, "
    "prompts). Les clés des distributeurs vidéo sont dans « Distribution des vidéos ».":
        "Two required keys — fal.ai (videos, images, sound) and Claude (screenplay, "
        "storyboard, prompts). Video distributor keys are under « Video distribution ».",
    "Non requises pour faire fonctionner PANDORA — moteurs d'assistant texte (global ou "
    "par tâche). La clé PiAPI est passée dans « Distribution des vidéos », avec BytePlus "
    "et Runware.":
        "Not required to run PANDORA — text assistant engines (global or per task). The "
        "PiAPI key moved to « Video distribution », with BytePlus and Runware.",
    "Un distributeur vend l'accès aux moteurs : Seedance est le même partout, seuls le "
    "prix et les options changent. fal.ai reste le socle (tous les moteurs, image et son "
    "compris) ; un distributeur moins cher peut servir Seedance à sa place. Le choix se "
    "fait aussi dans le Studio, à côté du moteur.":
        "A distributor sells access to the engines: Seedance is the same everywhere, only "
        "the price and options change. fal.ai remains the base (every engine, image and "
        "sound included); a cheaper distributor can serve Seedance instead. You can also "
        "choose in the Studio, next to the engine.",
    "Plan Seedance 2.5 de 30 secondes — prix indicatifs relevés le 04/10/2026 :":
        "30-second Seedance 2.5 shot — indicative prices checked on 04/10/2026:",
    "Mono-distributeur (uniquement le premier)": "Single distributor (the first one only)",
    "Ordre de priorité — pour chaque plan, PANDORA prend le PREMIER distributeur coché "
    "qui sait le faire (moteur, résolution, son coupé, image de début / fin, réception "
    "des images de référence) ; sinon il passe automatiquement au suivant, et la "
    "progression dit pourquoi. Un compte fal.ai bloqué faute de solde est sauté. En mono, "
    "seul le premier est utilisé. L'ordre ne concerne que Seedance : les autres moteurs "
    "(Kling, Veo…) ne sont vendus que par fal.ai.":
        "Priority order — for each shot, PANDORA takes the FIRST checked distributor able "
        "to do it (engine, resolution, sound off, start / end frame, receiving reference "
        "images); otherwise it automatically moves to the next one, and the progress says "
        "why. A fal.ai account locked for lack of balance is skipped. In single mode, only "
        "the first one is used. The order only concerns Seedance: the other engines "
        "(Kling, Veo…) are only sold by fal.ai.",
    "Utiliser ce distributeur": "Use this distributor",
    "fal.ai (par défaut)": "fal.ai (default)",
    "BytePlus (officiel ByteDance)": "BytePlus (official ByteDance)",
    "PiAPI (low cost)": "PiAPI (low cost)",
    "clé ✓": "key ✓",
    "clé manquante": "key missing",
    "non utilisé en mono": "unused in single mode",
    "Tous les moteurs (vidéo, image, son). Le plus complet, le plus cher sur Seedance.":
        "Every engine (video, image, sound). The most complete, the most expensive on "
        "Seedance.",
    "Le vendeur OFFICIEL de Seedance : environ deux fois moins cher que fal. Prix HT (+20 % "
    "de TVA en compte personnel) ; il faut plus de 30 $ de solde pour activer Seedance 2.x.":
        "The OFFICIAL Seedance seller: about half the fal price. Prices excl. VAT (+20 % "
        "VAT on a personal account); over $30 of balance is needed to enable Seedance 2.x.",
    "Revendeur au prix officiel de ByteDance, sans TVA affichée. Recharge minimale 20 $. "
    "Ne fait pas la prolongation de clip.":
        "Reseller at the official ByteDance price, no VAT shown. Minimum top-up $20. "
        "Does not extend clips.",
    "Revendeur à bas prix. N'accepte que des liens publics vers les images (dépôt réservé "
    "à l'abonnement Creator, sinon relais fal.ai).":
        "Low-cost reseller. Only accepts public links to images (upload reserved to the "
        "Creator plan, otherwise the fal.ai relay).",
    "✓  Tester la clé": "✓  Test the key",
    "⇗  Obtenir une clé": "⇗  Get a key",
    "Clé API BytePlus ModelArk (Bearer)": "BytePlus ModelArk API key (Bearer)",
    "Clé API Runware": "Runware API key",
    "Compte fal.ai, dépôt PiAPI et modèles BytePlus : non vérifiés. Un compte fal "
    "bloqué ne sert plus ni à générer ni de relais ; PiAPI ne reçoit des images "
    "qu'avec son dépôt (abonnement Creator) ou le relais fal ; BytePlus ne sert un "
    "moteur que s'il est activé sur le compte (30 $ de crédit, puis « Model "
    "activation »).":
        "fal.ai account, PiAPI upload and BytePlus models: not checked. A locked fal "
        "account can neither generate nor relay; PiAPI only receives images with its "
        "upload (Creator plan) or the fal relay; BytePlus only serves an engine that is "
        "activated on the account ($30 of credit, then “Model activation”).",
    "Vérifier (gratuit)": "Check (free)",
    "Colle d'abord la clé, puis teste-la.": "Paste the key first, then test it.",
    "Clé refusée": "Key refused",
    "Vérification du compte fal.ai, du dépôt PiAPI et des modèles BytePlus…":
        "Checking the fal.ai account, the PiAPI upload and the BytePlus models…",
    # ── Modèles BytePlus non activés (05/10/2026) ──
    "Clé acceptée — modèles à activer": "Key accepted — models to activate",
    "Clé BytePlus acceptée. Seedance n'est pas activé sur ton compte BytePlus. BytePlus "
    "exige au moins 30 $ de crédit (ou un AI Savings Plan, ou un pack de ressources de "
    "30 $), puis l'activation des modèles dans la console ModelArk (« Model activation »).":
        "BytePlus key accepted. Seedance is not activated on your BytePlus account. "
        "BytePlus requires at least $30 of credit (or an AI Savings Plan, or a $30 "
        "resource pack), then activating the models in the ModelArk console (“Model "
        "activation”).",
    "Seedance non activé (console BytePlus)": "Seedance not activated (BytePlus console)",
    "crédit insuffisant (my.runware.ai)": "insufficient credit (my.runware.ai)",
    # ── « ⊘ Aucun » dans le storyboard et le style du film (05/10/2026) ──
    "⊘ Aucun": "⊘ None",
    "⊘ Aucune": "⊘ None",
    "⊘ Aucune (selon la focale)": "⊘ None (from the focal length)",
    "⊘ Aucun style": "⊘ No style",
    "Aucun style ajouté aux prompts : ni style du catalogue, ni note de réalisation. Le "
    "prompt du plan est envoyé tel quel.":
        "No style added to the prompts: neither a catalogue style nor the director's note. "
        "The shot's prompt is sent as it is.",
    # ── Fenêtre d'erreur : réessayer avec un autre distributeur (05/10/2026) ──
    "Aucun autre distributeur n'est essayé sans ton accord.":
        "No other distributor is tried without your consent.",
    "Réessayer avec :": "Try again with:",
    # ── Connexion coupée : le VPN (05/10/2026) ──
    "Connexion coupée avec le service IA.": "The connection to the AI service was cut.",
    "Un VPN est actif sur ce poste ({vpn}) : c'est la cause la plus probable. "
    "Désactive-le le temps de la génération, ou exclus PANDORA du VPN (réglage "
    "« split tunneling » / tunnel fractionné), puis relance.":
        "A VPN is active on this computer ({vpn}): it is the most likely cause. Turn it "
        "off while generating, or exclude PANDORA from the VPN (“split tunneling” "
        "setting), then try again.",
    "Causes les plus fréquentes : un VPN ou un pare-feu qui filtre PANDORA "
    "(désactive-le, ou exclus PANDORA du VPN), ou une coupure réseau "
    "passagère — relance.":
        "Most frequent causes: a VPN or a firewall filtering PANDORA (turn it off, or "
        "exclude PANDORA from the VPN), or a temporary network cut — try again.",
    "Modèles BytePlus": "BytePlus models",
    "non activé": "not activated",
    "activés": "activated",
    "30 $ de crédit, puis « Model activation » dans la console BytePlus":
        "$30 of credit, then “Model activation” in the BytePlus console",
    "Compte fal.ai": "fal.ai account",
    "utilisable": "usable",
    "Dépôt PiAPI": "PiAPI upload",
    "ouvert (PiAPI reçoit les images)": "open (PiAPI receives images)",
    "vérification impossible pour l’instant": "cannot be checked right now",
    'Image supprimée.': 'Image deleted.',
    'Portrait ajouté ✓': 'Portrait added ✓',
    'Réaliste': 'Realistic',
    "Ces paramètres s'injectent automatiquement dans les prompts de génération vidéo pour reproduire le rendu d'un équipement spécifique — corps de caméra, gamme d'optiques, filtres et microphone du tournage.": "These settings are automatically injected into the video generation prompts to reproduce the look of specific equipment — camera body, lens range, filters and production microphone.",

    # ── Lot 9 — panneau Scénario + barre Storyboard (captures 2026-06) ──
    "🎨  Références visuelles": "🎨  Visual references",
    "☁  Claude IA": "☁  Claude AI",
    "⚡  Générer depuis le scénario": "⚡  Generate from the screenplay",
    # ── Renommages du panneau Scénario (2026-07-22) ──
    "🎨  Ajouter des références": "🎨  Add references",
    "♫  Musique": "♫  Music",
    "🎵  Musique": "🎵  Music",
    "Découpage PANDORA (plans)": "PANDORA breakdown (shots)",
    # ── Fiches latérales des pages éléments + états vides (2026-07-23) ──
    "FICHE": "CARD",
    "Sélectionnez un personnage": "Select a character",
    "Sélectionnez un décor": "Select a set",
    "Sélectionnez un accessoire": "Select a prop",
    "Sélectionnez un élément HMC": "Select an HMC item",
    "Sélectionnez un véhicule": "Select a vehicle",
    "plan(s) au storyboard": "shot(s) in the storyboard",
    "séquence(s)": "sequence(s)",
    "Aucun plan au storyboard pour l'instant": "No storyboard shot yet",
    "Aucune description.": "No description.",
    "Aucun décor pour ce projet.": "No set for this project.",
    "Aucun accessoire pour ce projet.": "No prop for this project.",
    "Aucun élément HMC pour ce projet.": "No HMC item for this project.",
    "Aucun véhicule pour ce projet.": "No vehicle for this project.",
    "Aucun personnage ne correspond au filtre.": "No character matches the filter.",
    "Aucun décor ne correspond au filtre.": "No set matches the filter.",
    "Aucun accessoire ne correspond au filtre.": "No prop matches the filter.",
    "Aucun élément HMC ne correspond au filtre.": "No HMC item matches the filter.",
    "Aucun véhicule ne correspond au filtre.": "No vehicle matches the filter.",
    "Aucun personnage.\nClique sur ✦ Créer un personnage pour commencer.":
        "No character yet.\nClick ✦ Create a character to get started.",
    "Aucun scénario disponible.\nÉcris d'abord un scénario dans l'onglet Scénario.":
        "No screenplay available.\nWrite a screenplay in the Screenplay tab first.",
    "Aucun scénario": "No screenplay",
    "ARRI Alexa 65 grand format — grade chaud/froid, grain 35mm, key art sci-fi haut de gamme":
        "ARRI Alexa 65 large format — warm/cool grade, 35mm grain, high-end sci-fi key art",
    # ── Page Projets refondue (2026-07-23) ──
    "Ouvrir un projet…": "Open a project…",
    "Rechercher un projet": "Search for a project",
    "Aucun projet récent.\nCrée ton premier projet avec « ＋ Nouveau projet ».":
        "No recent project.\nCreate your first project with “＋ New project”.",
    "Ouvrir un projet PANDORA": "Open a PANDORA project",
    "Dossier invalide": "Invalid folder",
    "Ce dossier ne contient pas de projet PANDORA valide.":
        "This folder does not contain a valid PANDORA project.",
    "Renommer le projet": "Rename the project",
    "Nouveau nom :": "New name:",
    "Sonilo v1.1  ·  sound design auto-synchronisé (~$0.009/s)":
        "Sonilo v1.1  ·  auto-synced sound design (~$0.009/s)",
    "⚡  Générer": "⚡  Generate",
    "Ouvrir ou fermer le panneau": "Open or close the panel",
    "Analyser la nouvelle image ?": "Analyze the new image?",
    # ── Portage Live 2026-07-23 ──
    "Créer le découpage": "Create the breakdown",
    "Générer les séquences": "Generate the sequences",
    "Affiner le découpage": "Refine the breakdown",
    "🎭  Style VJ": "🎭  VJ Style",
    "🎛  Mode": "🎛  Mode",
    "Réécrire/enrichir chaque plan un par un avant les séquences":
        "Rewrite/enrich each shot one by one before the sequences",
    "L'image active de « {name} » a changé.\n\n"
    "Voulez-vous l'analyser maintenant pour adapter automatiquement "
    "les prompts du Storyboard dans tous les plans où cet élément "
    "apparaît ?":
        "The active image of “{name}” has changed.\n\n"
        "Analyze it now to automatically adapt the Storyboard prompts "
        "in every shot where this element appears?",
    "Analyse structure + suggestions": "Structure analysis + suggestions",
    # ── Analyse & co-écriture (ex-« Proposer un arrangement », 2026-07-02) ──
    "Analyse & co-écriture": "Analysis & co-writing",
    "Analyse structure + session de co-écriture": "Structure analysis + co-writing session",
    "↻  Relancer l'analyse": "↻  Re-run the analysis",
    "Refait une analyse complète (consomme des crédits API).":
        "Runs a full new analysis (consumes API credits).",
    "Lance d'abord « Analyse & co-écriture ».": "Run \"Analysis & co-writing\" first.",
    "Crédits API épuisés — recharge ton compte (console.anthropic.com → Billing) puis relance. La dernière analyse sauvegardée reste disponible.":
        "API credits exhausted — top up your account (console.anthropic.com → Billing) and retry. The last saved analysis remains available.",
    "Crédits OpenAI épuisés ou plafond de dépenses atteint — recharge les crédits ou vérifie les limites du projet OpenAI, puis relance.":
        "OpenAI credits exhausted or spending limit reached — add credits or check the OpenAI project limits, then retry.",
    "Crédits API épuisés — recharge le compte du fournisseur sélectionné puis relance. La dernière analyse sauvegardée reste disponible.":
        "API credits exhausted — top up the selected provider account and retry. The last saved analysis remains available.",
    "Service IA saturé ou limite de débit atteinte — réessaie dans quelques instants.":
        "AI service overloaded or rate limit reached — try again in a few moments.",
    # Refus d'un filtre de sécurité Anthropic (stop_reason « refusal », 03/10/2026).
    "a décliné cette demande : filtre de sécurité d’Anthropic":
        "declined this request: Anthropic safety filter",
    "Reformulez la consigne, ou choisissez un autre modèle dans Paramètres → Assistant IA.":
        "Rephrase the instruction, or choose another model in Settings → AI Assistant.",
    "Clé API invalide — vérifie-la dans Paramètres → Clés API.":
        "Invalid API key — check it in Settings → API keys.",
    "Structure le scénario en blocs plans optimisés pour PANDORA": "Structures the screenplay into shot blocks optimized for PANDORA",
    "Générer le HMC": "Generate HMC",
    "Identifier les personnages depuis le scénario": "Identify characters from the screenplay",
    "Identifier les décors depuis le scénario": "Identify locations from the screenplay",
    "Identifier les accessoires depuis le scénario": "Identify props from the screenplay",
    "Identifier les éléments HMC depuis le scénario": "Identify HMC items from the screenplay",
    "Identifier les véhicules depuis le scénario": "Identify vehicles from the screenplay",
    "Importe les plans dans Storyboard": "Imports the shots into Storyboard",
    "Durée cible :": "Target duration:",
    "Estimé :": "Estimated:",
    "Estimé : —": "Estimated: —",
    "Personnages · Décors · Accessoires · HMC · Véhicules · Storyboard · Images · Moods": "Characters · Locations · Props · HMC · Vehicles · Storyboard · Images · Moods",
    "⟳  Synchronisation": "⟳  Sync",
    "✕  Supprimer": "✕  Delete",
    "＋ Créer un storyboard": "＋ Create a storyboard",
    "＋  Ajouter un plan": "＋  Add shot",

    # ── Lot 10 — dialogues Aperçu/Analyse, mise à jour, soutien (captures) ──
    "Mise en page PANDORA — Aperçu Claude": "PANDORA Layout — Claude Preview",
    "Mise en page PANDORA — Aperçu": "PANDORA Layout — Preview",
    "◈  Mise en page PANDORA — Aperçu": "◈  PANDORA Layout — Preview",
    "Mise en page en cours…": "Layout in progress…",
    "Mise en page terminée": "Layout complete",
    "Mise en page PANDORA terminée": "PANDORA Layout complete",
    "Le scénario mis en page apparaît ici au fil de la génération…": "The formatted screenplay appears here as it is generated…",
    "↩  Remplacer le texte": "↩  Replace text",
    "Arrangement — Analyse Claude": "Arrangement — Claude Analysis",
    "◈  Arrangement — Analyse": "◈  Arrangement — Analysis",
    "Analyse en cours…": "Analysis in progress…",
    "Analyse terminée": "Analysis complete",
    "☁  Session de co-écriture": "☁  Co-writing session",
    "✓  Appliquer les suggestions": "✓  Apply suggestions",
    "Mises à jour": "Updates",
    "↑  Mises à jour": "↑  Updates",
    "PANDORA est à jour.": "PANDORA is up to date.",
    "Choisissez votre moyen de soutenir le développement de PANDORA :": "Choose how you'd like to support PANDORA's development:",
    "Don rapide en euros — carte bancaire ou compte PayPal": "Quick donation in euros — bank card or PayPal account",
    "Bitcoin (Taproot) · USDC (Réseau Sonic)": "Bitcoin (Taproot) · USDC (Sonic Network)",
    "Réseau Bitcoin · Taproot": "Bitcoin Network · Taproot",
    "Réseau Sonic": "Sonic Network",
    "← Retour": "← Back",
    "⎘  Copier": "⎘  Copy",
    "✓  Copié !": "✓  Copied!",

    # ── Lot 11 — fenêtres de génération (ExtractGenerateDialog) ──
    "Générer —": "Generate —",
    "Personnages depuis le scénario": "Characters from the screenplay",
    "Décors depuis le scénario": "Locations from the screenplay",
    "Accessoires depuis le scénario": "Props from the screenplay",
    "HMC depuis le scénario": "HMC from the screenplay",
    "Véhicules depuis le scénario": "Vehicles from the screenplay",
    "Choisir une option pour démarrer": "Choose an option to start",
    "Comment souhaitez-vous procéder ?": "How would you like to proceed?",
    "Identifier les personnages": "Identify characters",
    "Identifier les décors": "Identify locations",
    "Identifier les accessoires": "Identify props",
    "Identifier les éléments HMC": "Identify HMC items",
    "Identifier les véhicules": "Identify vehicles",
    "Identifier et générer les images": "Identify and generate images",
    "Extrait et sauvegarde les éléments — sans générer d'images": "Extracts and saves the items — without generating images",
    "Extrait, sauvegarde, puis génère une image via Nano Banana pour chaque élément": "Extracts, saves, then generates an image via Nano Banana for each item",
    "✕  Annuler": "✕  Cancel",
    "Extraction via Claude IA…": "Extraction via Claude AI…",
    "Claude analyse le scénario…": "Claude is analyzing the screenplay…",
    "Aucun élément identifié dans le scénario.": "No item identified in the screenplay.",
    "Terminé": "Done",

    # ── Lot 12 — fenêtre Découpage Storyboard (génération) ──
    "Générer le Storyboard": "Generate the Storyboard",
    "Découpage Storyboard": "Storyboard Breakdown",
    "Claude génère le découpage technique…": "Claude is generating the technical breakdown…",
    "Analyse du scénario via Claude Sonnet…": "Analyzing the screenplay via Claude Sonnet…",
    "Aucun plan généré — le scénario est peut-être trop court.": "No shot generated — the screenplay may be too short.",
    "plans générés": "shots generated",
    "plans": "shots",
    "durée totale": "total duration",
    "Confirmez pour importer dans le Storyboard.": "Confirm to import into the Storyboard.",
    "Erreur": "Error",
    "Enregistrement…": "Saving…",
    "Erreur sauvegarde :": "Save error:",

    # ── Lot 13 — fenêtre Quitter PANDORA ──
    "Quitter PANDORA": "Quit PANDORA",
    "Les données du storyboard et des fiches sont sauvegardées automatiquement.": "Storyboard and sheet data are saved automatically.",
    "❤  PANDORA est gratuit. Il fonctionne grâce au soutien de la communauté.": "❤  PANDORA is free. It runs thanks to community support.",
    "Si ce logiciel vous est utile, un don — même modeste — nous aide à continuer à le développer.": "If this software is useful to you, a donation — even a small one — helps us keep developing it.",
    "❤  Soutenir PANDORA  →": "❤  Support PANDORA  →",
    "Sauvegarder et quitter": "Save and quit",

    # ── Lot 14 — placeholders & tooltips Scénario ──
    "L'analyse apparaît ici au fil de la génération…": "The analysis appears here as it is generated…",
    "Le scénario réécrit apparaît ici…": "The rewritten screenplay appears here…",
    "Le scénario enrichi apparaît ici au fil de la génération…": "The enriched screenplay appears here as it is generated…",
    "Écris ton scénario ici…\n\nINT. LIEU — JOUR\n\nDescription de la scène…\n\nPERSONNAGE\nDialogue du personnage.": "Write your screenplay here…\n\nINT. LOCATION — DAY\n\nScene description…\n\nCHARACTER\nCharacter's dialogue.",
    "Claude réécrit le scénario en appliquant directement les suggestions.\nLe résultat apparaît ici pour prévisualisation avant d'être appliqué.": "Claude rewrites the screenplay applying the suggestions directly.\nThe result appears here for preview before being applied.",

    # ── Lot 8 — Aide API, Projets, divers ──
    'Tout générer': 'Generate all',
    '✎  Renommer ce projet…': '✎  Rename this project…',
    'Renommer le projet': 'Rename project',
    'Nouveau nom :': 'New name:',

    # ── Lot 7 — styles visuels (core/style.py) ──
    'Arts & Esthétiques': 'Arts & Aesthetics',
    'Hybride': 'Hybrid',
    'Film réaliste': 'Realistic film',
    'Acteurs réels, photographie cinématographique naturaliste — ARRI Alexa, lumière naturelle': 'Real actors, naturalistic cinematic photography — ARRI Alexa, natural light',
    'Documentaire': 'Documentary',
    "Style journalistique, lumière naturelle, caméra à l'épaule": 'Journalistic style, natural light, handheld camera',
    'Drame social': 'Social drama',
    'Réalisme social, lumière froide naturelle, Ken Loach / Dardenne Brothers': 'Social realism, cold natural light, Ken Loach / Dardenne Brothers',
    'Noir et blanc, ombres dramatiques, atmosphère néo-noir': 'Black and white, dramatic shadows, neo-noir atmosphere',
    'Palette froide désaturée, tension psychologique, Fincher': 'Cold desaturated palette, psychological tension, Fincher',
    'Horreur': 'Horror',
    'Atmosphère sombre et oppressante, tension, effets pratiques': 'Dark, oppressive atmosphere, tension, practical effects',
    'Grand désert américain, lumière dure, Sergio Leone — gros plans intenses': 'Great American desert, harsh light, Sergio Leone — intense close-ups',
    'Guerre': 'War',
    'Champ de bataille désaturé, caméra portée, Saving Private Ryan / Dunkirk': 'Desaturated battlefield, handheld camera, Saving Private Ryan / Dunkirk',
    "Film d'action": 'Action film',
    'Caméra dynamique, coupes rapides, effets pratiques, Christopher Nolan / Michael Bay': 'Dynamic camera, fast cuts, practical effects, Christopher Nolan / Michael Bay',
    'Comédie musicale': 'Musical',
    'Couleurs vibrantes, éclairages théâtraux, chorégraphie — La La Land / Moulin Rouge': 'Vibrant colors, theatrical lighting, choreography — La La Land / Moulin Rouge',
    'Comédie romantique': 'Romantic comedy',
    'Lumière dorée douce, palette pastel, Paris ou New York — Richard Curtis / Nora Ephron': 'Soft golden light, pastel palette, Paris or New York — Richard Curtis / Nora Ephron',
    'Sci-fi spatiale': 'Space sci-fi',
    'Space opera, technologies avancées, chrome et blanc pur': 'Space opera, advanced technology, chrome and pure white',
    'Fantasy épique': 'Epic fantasy',
    'Mondes fantastiques, magie, épopée héroïque': 'Fantastical worlds, magic, heroic epic',
    'Publicité luxe': 'Luxury ad',
    'Parfum, haute couture — ultra-léché, lumière spéculaire': 'Perfume, haute couture — ultra-polished, specular light',
    'Animation 3D': '3D animation',
    'Images de synthèse, rendu CGI photoréaliste ou stylisé': 'CGI imagery, photorealistic or stylized render',
    'Dessin animé 2D': '2D cartoon',
    'Animation traditionnelle, illustration cartoon colorée': 'Traditional animation, colorful cartoon illustration',
    'Animation japonaise, esthétique manga et anime': 'Japanese animation, manga and anime aesthetic',
    'Cyberpunk néon': 'Neon cyberpunk',
    'Tokyo nocturne, néons violets et cyan, pluie et chrome': 'Nighttime Tokyo, purple and cyan neon, rain and chrome',
    'Lo-fi rétro': 'Lo-fi retro',
    'Super 8, grain argentique, couleurs passées, VHS et Kodachrome': 'Super 8, film grain, faded colors, VHS and Kodachrome',
    "Lavis d'aquarelle poétique, textures papier, doux et lumineux": 'Poetic watercolor wash, paper textures, soft and luminous',
    "Peinture à l'huile": 'Oil painting',
    'Impressionniste ou réaliste, matière riche et texture peinte': 'Impressionist or realist, rich impasto and painted texture',
    'BD franco-belge': 'Franco-Belgian comics',
    'Ligne claire, Moebius, Hergé — aplats nets, contours précis': 'Clear line, Moebius, Hergé — flat colors, precise outlines',
    'Cinéma de marque': 'Brand cinema',
    'Film réaliste premium — grain 35mm, noirs profonds, lumière dramatique maîtrisée. Entre auteur et haute publicité.': 'Premium realistic film — 35mm grain, deep blacks, controlled dramatic light. Between auteur and high-end advertising.',
    'Fusion créative — mêle live action et animation, réaliste et cartoon…': 'Creative fusion — blends live action and animation, realistic and cartoon…',

    # ── Lot 6 — messages de statut des workers (api/*) ──
    'Démultiplexage audio/vidéo…': 'Demuxing audio/video…',
    'Encodage de la photo de référence…': 'Encoding the reference photo…',
    'Génération du buste de référence…': 'Generating the reference bust…',
    'Génération des 4 vues corps entier en parallèle…': 'Generating the 4 full-body views in parallel…',
    'Génération NB2 Edit (~$0.08)…': 'NB2 Edit generation (~$0.08)…',
    'Téléchargement du portrait…': 'Downloading the portrait…',
    'Portrait généré ✓  (NB2 Edit · $0.08)': 'Portrait generated ✓  (NB2 Edit · $0.08)',
    'Portrait généré !': 'Portrait generated!',
    'Texture non extraite — prompt brut utilisé.': 'Texture not extracted — raw prompt used.',
    'Buste généré ✓ — upload comme ancre identité…': 'Bust generated ✓ — uploading as identity anchor…',
    "Analyse du style de l'image de référence…": 'Analyzing the reference image style…',
    'Ancre encodée — génération des 4 vues…': 'Anchor encoded — generating the 4 views…',
    '⚠ Encodage ancre échoué — utilisation photo originale.': '⚠ Anchor encoding failed — using the original photo.',
    "Analyse de fidélité de l'image de référence…": 'Analyzing the reference image fidelity…',
    'Chargement du casting et des éléments…': 'Loading the cast and elements…',
    'Phase 1 — ré-assignation des éléments par nom…': 'Phase 1 — reassigning elements by name…',
    'Phase 2 — préparation des données pour Claude Haiku…': 'Phase 2 — preparing the data for Claude Haiku…',
    'Application des résultats…': 'Applying the results…',
    'Synchronisation terminée': 'Synchronization complete',
    'Aucun prompt à synchroniser (aucun élément assigné avec description)': 'No prompt to synchronize (no assigned element with a description)',
    'Téléchargement du fichier audio…': 'Downloading the audio file…',
    "Upload de l'échantillon vocal…": 'Uploading the voice sample…',
    'Détourage du fond (BiRefNet)…': 'Removing background (BiRefNet)…',
    'Téléchargement du résultat…': 'Downloading the result…',
    'Voix clonée ✓  (~$0.002/s)': 'Voice cloned ✓  (~$0.002/s)',
    'Clonage vocal F5-TTS (détection langue auto)…': 'F5-TTS voice cloning (auto language detection)…',
    'Voix clonée ✓  (F5-TTS multilingue)': 'Voice cloned ✓  (F5-TTS multilingual)',
    "Téléchargement de l'ambiance…": 'Downloading the atmosphere…',
    'Téléchargement de la vidéo…': 'Downloading the video…',
    'Téléchargement…': 'Downloading…',
    'Téléchargement de la vidéo 4K…': 'Downloading the 4K video…',
    'Références visuelles détectées — mode Reference-to-Video…': 'Visual references detected — Reference-to-Video mode…',
    'Références détectées — mode Reference-to-Video PixVerse…': 'References detected — PixVerse Reference-to-Video mode…',

    # ── Lot 5 — guide de démarrage (dialog_onboarding) ──
    "PANDORA utilise deux services d'intelligence artificielle pour fonctionner. Ce guide va t'accompagner étape par étape pour les configurer — même si tu n'as jamais utilisé d'API auparavant.": "PANDORA uses two artificial intelligence services to work. This guide will walk you through configuring them step by step — even if you've never used an API before.",
    '💡  <b>Aucune clé requise pour essayer PANDORA</b> — le logiciel fonctionne en mode simulation sans clé. Tu peux explorer toutes les pages et revenir configurer les clés plus tard depuis <b>Paramètres</b>.': '💡  <b>No key required to try PANDORA</b> — the software runs in simulation mode without a key. You can explore all the pages and come back to configure the keys later from <b>Settings</b>.',
    'Clique sur le bouton ci-dessous pour ouvrir fal.ai dans ton navigateur.': 'Click the button below to open fal.ai in your browser.',
    'Clique sur <b>Sign Up</b> (en haut à droite) et crée ton compte avec ton e-mail.': 'Click <b>Sign Up</b> (top right) and create your account with your email.',
    "<b style='color:#c0c0d0'>fal.ai</b><span style='color:#555'>  ·  Create your account</span><br><br><span style='color:#888'>Email&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</span> <span style='color:#ccc'>[ ton-email@exemple.com        ]</span><br><span style='color:#888'>Password&nbsp;</span> <span style='color:#ccc'>[ ••••••••••••••               ]</span>": "<b style='color:#c0c0d0'>fal.ai</b><span style='color:#555'>  ·  Create your account</span><br><br><span style='color:#888'>Email&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</span> <span style='color:#ccc'>[ your-email@example.com        ]</span><br><span style='color:#888'>Password&nbsp;</span> <span style='color:#ccc'>[ ••••••••••••••               ]</span>",
    '🌐  Ouvrir fal.ai/signup →': '🌐  Open fal.ai/signup →',
    'Une fois connecté, clique sur ton avatar (en haut à droite) → <b>Dashboard</b>.': 'Once logged in, click your avatar (top right) → <b>Dashboard</b>.',
    'Dans le menu de gauche, clique sur <b>Keys</b>.': 'In the left menu, click <b>Keys</b>.',
    'Clique sur <b>+ Add key</b>, donne-lui le nom <b>PANDORA</b>, puis clique <b>Create</b>.': 'Click <b>+ Add key</b>, name it <b>PANDORA</b>, then click <b>Create</b>.',
    "<b style='color:#c0c0d0'>API Keys</b><br><br><span style='color:#888'>Aucune clé pour l'instant...</span>": "<b style='color:#c0c0d0'>API Keys</b><br><br><span style='color:#888'>No keys yet...</span>",
    '👆  Clique sur  [ + Add key ]  →  Nom : PANDORA  →  [ Create ]': '👆  Click  [ + Add key ]  →  Name: PANDORA  →  [ Create ]',
    "La clé générée ressemble à : <b>fal_key_xxxxxxxxxxxxxxxx</b><br>⚠️  Copie-la maintenant — elle ne sera affichée qu'une seule fois !": 'The generated key looks like: <b>fal_key_xxxxxxxxxxxxxxxx</b><br>⚠️  Copy it now — it will only be shown once!',
    "<b style='color:#c0c0d0'>API Keys</b><br><br><span style='color:#888'>PANDORA</span>": "<b style='color:#c0c0d0'>API Keys</b><br><br><span style='color:#888'>PANDORA</span>",
    '🔑  Ouvrir fal.ai/dashboard/keys →': '🔑  Open fal.ai/dashboard/keys →',
    'Dans le menu de gauche, clique sur <b>Billing</b>.': 'In the left menu, click <b>Billing</b>.',
    'Clique sur <b>Add credits</b> et ajoute <b>au minimum $10</b> pour bien démarrer.': 'Click <b>Add credits</b> and add <b>at least $10</b> to get started.',
    "<b style='color:#c0c0d0'>Billing</b><br><br><span style='color:#888'>Current balance :</span> <span style='color:#9C3FE4'>$0.00</span>": "<b style='color:#c0c0d0'>Billing</b><br><br><span style='color:#888'>Current balance :</span> <span style='color:#9C3FE4'>$0.00</span>",
    '💡  <b>Coût moyen :</b> environ $0.20–$0.50 par vidéo Seedance 2.0 (10 secondes). Avec $10, tu peux générer environ 20 à 50 vidéos.': '💡  <b>Average cost:</b> about $0.20–$0.50 per Seedance 2.0 video (10 seconds). With $10, you can generate roughly 20 to 50 videos.',
    '💳  Ouvrir fal.ai/dashboard/billing →': '💳  Open fal.ai/dashboard/billing →',
    'Anthropic — Claude IA': 'Anthropic — Claude AI',
    'Clique sur le bouton ci-dessous pour ouvrir la console Anthropic dans ton navigateur.': 'Click the button below to open the Anthropic console in your browser.',
    'Clique sur <b>Sign up</b> et crée ton compte avec ton e-mail ou ton compte Google.': 'Click <b>Sign up</b> and create your account with your email or your Google account.',
    "<b style='color:#c0c0d0'>Anthropic Console</b><br><br><span style='color:#888'>Welcome to Claude</span>": "<b style='color:#c0c0d0'>Anthropic Console</b><br><br><span style='color:#888'>Welcome to Claude</span>",
    '👆  Clique sur  [ Sign up ]  ou  [ Continue with Google ]': '👆  Click  [ Sign up ]  or  [ Continue with Google ]',
    '🌐  Ouvrir console.anthropic.com →': '🌐  Open console.anthropic.com →',
    'Une fois connecté, clique sur <b>Settings</b> dans le menu de gauche.': 'Once logged in, click <b>Settings</b> in the left menu.',
    'Dans Settings, clique sur <b>API Keys</b>.': 'In Settings, click <b>API Keys</b>.',
    'Clique sur <b>Create Key</b>, donne-lui le nom <b>PANDORA</b>, puis clique <b>Create Key</b>.': 'Click <b>Create Key</b>, name it <b>PANDORA</b>, then click <b>Create Key</b>.',
    "<b style='color:#c0c0d0'>Settings  ›  API Keys</b><br><br><span style='color:#888'>No API keys yet.</span>": "<b style='color:#c0c0d0'>Settings  ›  API Keys</b><br><br><span style='color:#888'>No API keys yet.</span>",
    '👆  Clique sur  [ Create Key ]  →  Nom : PANDORA  →  [ Create Key ]': '👆  Click  [ Create Key ]  →  Name: PANDORA  →  [ Create Key ]',
    "La clé générée ressemble à : <b>sk-ant-api03-xxxxxxxxxxxxxxxx</b><br>⚠️  Copie-la maintenant — elle ne sera affichée qu'une seule fois !": 'The generated key looks like: <b>sk-ant-api03-xxxxxxxxxxxxxxxx</b><br>⚠️  Copy it now — it will only be shown once!',
    "<b style='color:#c0c0d0'>API Keys</b><br><br><span style='color:#888'>PANDORA  ·  Créée maintenant</span>": "<b style='color:#c0c0d0'>API Keys</b><br><br><span style='color:#888'>PANDORA  ·  Just created</span>",
    '🔑  Ouvrir API Keys →': '🔑  Open API Keys →',
    'Dans Settings, clique sur <b>Billing</b>.': 'In Settings, click <b>Billing</b>.',
    'Clique sur <b>Add to credit balance</b> et ajoute <b>au minimum $5</b>.': 'Click <b>Add to credit balance</b> and add <b>at least $5</b>.',
    "<b style='color:#c0c0d0'>Billing</b><br><br><span style='color:#888'>Credit balance :</span> <span style='color:#7c3aed'>$0.00</span>": "<b style='color:#c0c0d0'>Billing</b><br><br><span style='color:#888'>Credit balance :</span> <span style='color:#7c3aed'>$0.00</span>",
    "💡  <b>Coût moyen :</b> environ $0.01–$0.05 par opération Claude (formatage, génération storyboard, extraction d'éléments). Avec $5, tu as des centaines d'opérations disponibles.": '💡  <b>Average cost:</b> about $0.01–$0.05 per Claude operation (formatting, storyboard generation, element extraction). With $5, you have hundreds of operations available.',
    '💳  Ouvrir Billing →': '💳  Open Billing →',
    "🔒  <b>VPN :</b> si Claude ne répond pas, désactivez votre VPN — certains serveurs VPN sont bloqués par l'API Anthropic.": '🔒  <b>VPN:</b> if Claude does not respond, disable your VPN — some VPN servers are blocked by the Anthropic API.',
    "Tu as maintenant tes deux clés API. Il ne reste plus qu'à les coller dans la page <b>Paramètres</b> de PANDORA.": "You now have your two API keys. All that's left is to paste them into PANDORA's <b>Settings</b> page.",
    "<b style='color:#c0c0d0'>Clé fal.ai</b><br><span style='color:#888'>[ fal_key_…</span><span style='color:#555'>                            ]</span><br><br><b style='color:#c0c0d0'>Clé Anthropic</b><br><span style='color:#888'>[ sk-ant-api03-…</span><span style='color:#555'>                     ]</span>": "<b style='color:#c0c0d0'>fal.ai key</b><br><span style='color:#888'>[ fal_key_…</span><span style='color:#555'>                            ]</span><br><br><b style='color:#c0c0d0'>Anthropic key</b><br><span style='color:#888'>[ sk-ant-api03-…</span><span style='color:#555'>                     ]</span>",
    'Colle ta clé <b>fal.ai</b> dans le champ « Clé fal.ai »': 'Paste your <b>fal.ai</b> key into the "fal.ai key" field',
    'Colle ta clé <b>Anthropic</b> dans le champ « Clé Anthropic »': 'Paste your <b>Anthropic</b> key into the "Anthropic key" field',
    "Clique sur <b>Enregistrer</b> — c'est tout !": "Click <b>Save</b> — that's it!",
    '✅  <b>Prêt à créer !</b> Une fois tes clés enregistrées, reviens sur la page <b>Scénario</b> pour commencer ton projet. Tu peux retrouver ce guide à tout moment depuis la page <b>Paramètres → Aide API</b>.': '✅  <b>Ready to create!</b> Once your keys are saved, go back to the <b>Screenplay</b> page to start your project. You can find this guide again at any time from <b>Settings → API Help</b>.',
    'Passer ✕': 'Skip ✕',
    'Suivant →': 'Next →',

    # ── Lot 4 — dialogues secondaires storyboard (Moods, version, analyse) ──
    '✦ Avant de générer les Moods': '✦ Before generating the Moods',
    'Pour un résultat optimal': 'For an optimal result',
    'Soigne le prompt Seedance': 'Polish the Seedance prompt',
    'Le Mood est avant tout un test de prompt et d\'ambiance. Plus le champ "Prompt Seedance" du plan est détaillé, plus l\'image générée sera représentative de ce que tu veux obtenir dans Seedance 2.0.': 'The Mood is above all a test of the prompt and the atmosphere. The more detailed the shot\'s "Seedance Prompt" field, the more the generated image will represent what you want to obtain in Seedance 2.0.',
    'Découpage technique complet': 'Complete technical breakdown',
    "Renseigne la valeur de plan, la focale, l'axe caméra, l'heure et le décor. Ces paramètres enrichissent automatiquement le prompt pour valider l'ambiance, l'éclairage et le cadrage avant de lancer Seedance 2.0.": 'Fill in the shot size, focal length, camera axis, time and location. These parameters automatically enrich the prompt to validate the atmosphere, lighting and framing before launching Seedance 2.0.',
    'Valider avant de générer la vidéo': 'Validate before generating the video',
    "Une fois les Moods satisfaisants, ils peuvent servir de base de discussion et de référence visuelle pour la génération Seedance 2.0. Ce n'est pas une pré-visualisation fidèle des personnages ou du décor.": 'Once the Moods are satisfactory, they can serve as a basis for discussion and a visual reference for Seedance 2.0 generation. It is not a faithful preview of the characters or the location.',
    'Génération rapide': 'Fast generation',
    "La génération batch traite les plans l'un après l'autre. Tu peux l'arrêter à tout moment — les Moods déjà générés sont conservés.": 'Batch generation processes the shots one after another. You can stop it at any time — the Moods already generated are kept.',
    '✦ Génération des Moods': '✦ Mood generation',
    'Génération automatique des Moods': 'Automatic Mood generation',
    'Sélectionne les plans pour lesquels générer un Mood. Les plans marqués ✓ ont déjà un Mood — ils sont décochés par défaut.': 'Select the shots to generate a Mood for. Shots marked ✓ already have a Mood — they are unchecked by default.',
    'Plans à générer :': 'Shots to generate:',
    "Options de génération :":           "Generation options:",
    "Moteur d'image :":                  "Image engine:",
    "Nano Banana 2 (avec références)":   "Nano Banana 2 (with references)",
    "Flux (depuis le prompt seul)":      "Flux (from the prompt only)",
    "Envoyer les références des personnages": "Send character references",
    "✅ 1 à 10 références de STYLE, obligatoires (pas le sujet) · le prix inclut 0,005 $ de création du style":
        "✅ 1 to 10 STYLE references, required (not the subject) · price includes $0.005 style creation",
    "Recraft V4 Styles : ajoutez une image de référence de style.":
        "Recraft V4 Styles: add a style reference image.",
    "Envoyer les références des accessoires": "Send prop references",
    "Envoyer les références des véhicules":   "Send vehicle references",
    "Envoyer les références HMC (habillage, maquillage, coiffure)":
        "Send costume / make-up / hair references",
    "Envoyer la référence du décor":     "Send the location reference",
    "Envoyer le plan d'architecte (repère d'agencement)":
        "Send the floor plan (layout reference)",
    'Nouvelle version': 'New version',
    'Nom de la nouvelle version :': 'New version name:',
    'Ex: Découpage final, Version action, Avant-projet…': 'E.g.: Final breakdown, Action version, Draft…',
    'Génération du storyboard': 'Storyboard generation',
    'Analyse du scénario via Claude IA': 'Analyzing the screenplay via Claude AI',
    'Génération du découpage en plans… Cette opération peut prendre quelques secondes.': 'Generating the shot breakdown… This may take a few seconds.',
    'Choisir un scénario': 'Choose a screenplay',
    'Sélectionne le scénario à analyser :': 'Select the screenplay to analyze:',

    # ── Flux Scénario → Note de réalisation → Découpage ──
    "Note de réalisation": "Director's note",
    "Découpage PANDORA": "PANDORA breakdown",
    "Créer le découpage PANDORA": "Create the PANDORA breakdown",
    "Transforme le scénario et la note en plans sans réécrire le récit":
        "Turn the screenplay and note into shots without rewriting the story",
    "Affiner le découpage": "Refine the breakdown",
    "Co-écrire chaque plan avant de l'envoyer au Storyboard":
        "Co-write each shot before sending it to Storyboard",
    "🎯  Découpage": "🎯  Breakdown",
    "Valider et envoyer au Storyboard": "Validate and send to Storyboard",
    "◎  Ajouter à la note de réalisation": "◎  Add to the director's note",
    "✓  Analyse déjà ajoutée à la note": "✓  Analysis already added to the note",
    "Déjà ajoutée avec l'analyse courante — clique pour la réajouter.":
        "Already added from the current analysis — click to add it again.",
    "Importe le découpage validé sans le réinterpréter":
        "Import the approved breakdown without reinterpreting it",
    "Découpage PANDORA — Aperçu": "PANDORA breakdown — Preview",
    "◈  Découpage PANDORA — Aperçu": "◈  PANDORA breakdown — Preview",
    "◈  Enregistrer dans « Découpage PANDORA »":
        "◈  Save to PANDORA breakdown",
    "☁  Affiner le Découpage PANDORA": "☁  Refine the PANDORA breakdown",
    "☁  Affiner le découpage plan par plan": "☁  Refine the breakdown shot by shot",
    "📌  Identité visuelle": "📌  Visual identity",
    "Identité visuelle canonique": "Canonical visual identity",
    "Description visuelle canonique…": "Canonical visual description…",
    "↻  Réanalyser l'image active": "↻  Reanalyze the active image",
    "✓  Enregistrer l'identité": "✓  Save identity",
    "Voir ou corriger la description exacte déduite de l'image active":
        "View or correct the exact description derived from the active image",

    # ── Lot 3 — guides complets de l'assistant (audit 2026-06) ──
    "Créer un projet\nCliquez sur '+ Nouveau projet', donnez un nom et choisissez l'emplacement. PANDORA crée automatiquement la structure de fichiers.\n\nOuvrir un projet existant\nCliquez sur un projet dans la liste. Toutes les pages se mettent à jour automatiquement avec les données du projet sélectionné.\n\nRenommer / supprimer\nAccédez à la fiche du projet pour renommer. La suppression retire le projet de la liste uniquement — vos fichiers restent sur le disque.\n\nOrganisation des données\nChaque projet stocke scénario, storyboard, castings, décors, accessoires, HMC, véhicules et clips générés dans son propre dossier.": "Create a project\nClick '+ New project', give it a name and choose the location. PANDORA automatically creates the file structure.\n\nOpen an existing project\nClick a project in the list. All pages update automatically with the selected project's data.\n\nRename / delete\nGo to the project record to rename. Deleting only removes the project from the list — your files stay on disk.\n\nData organization\nEach project stores its screenplay, storyboard, castings, locations, props, HMC, vehicles and generated clips in its own folder.",
    "Éditeur de scénario\nRédigez votre scénario directement dans l'éditeur. Vos modifications sont sauvegardées automatiquement. La barre du haut regroupe le choix du style visuel, la gestion des versions nommées (✚ ✕) et la durée du film.\n\nRéférences visuelles\nAjoutez des images dans '◎ Références visuelles' — photos de lieux, personnages, moodboards. '◈ Analyser avec Claude' analyse ces images et enrichit votre scénario en s'inspirant de leurs ambiances et détails.\n\nMise en page PANDORA\n'◈ Mise en page PANDORA' restructure votre texte en blocs plans lisibles par Seedance : en-têtes INT./EXT., titres de séquences, descriptions d'action. Format pensé pour la génération IA, pas pour le format Hollywood classique.\n\nCo-écriture avec Claude\n'⊞ Analyse & co-écriture' ouvre le Studio de co-écriture. Ajustez l'intensité (1-10) pour des suggestions légères ou profondes. Claude ne touche que ce que vous lui demandez — le reste de votre texte est préservé. Vous pouvez joindre des images à vos messages pour guider les suggestions.\n\nGénérer depuis le scénario\nExtrayez automatiquement personnages, décors, accessoires, HMC, véhicules et storyboard depuis votre texte. Chaque extraction propose d'identifier uniquement ou de générer aussi les images de référence.": "Screenplay editor\nWrite your screenplay directly in the editor. Your changes are saved automatically. The top bar groups the visual style choice, named-version management (✚ ✕) and the film duration.\n\nVisual references\nAdd images in '◎ Visual references' — location photos, characters, moodboards. '◈ Analyze with Claude' analyzes these images and enriches your screenplay, drawing on their moods and details.\n\nPANDORA formatting\n'◈ PANDORA formatting' restructures your text into shot blocks readable by Seedance: INT./EXT. headers, sequence titles, action descriptions. A format designed for AI generation, not the classic Hollywood format.\n\nCo-writing with Claude\n'⊞ Analysis & co-writing' opens the co-writing Studio. Adjust the intensity (1-10) for light or deep suggestions. Claude only touches what you ask — the rest of your text is preserved. You can attach images to your messages to guide the suggestions.\n\nGenerate from the screenplay\nAutomatically extract characters, locations, props, HMC, vehicles and storyboard from your text. Each extraction offers to only identify, or to also generate the reference images.",
    "Le tableau de plans\nChaque ligne représente un plan de votre film. Vous y voyez d'un coup d'œil l'aperçu visuel, la séquence, le mouvement caméra, le décor, les personnages, la durée et le prompt de génération.\n\nÉditer un plan (double-clic)\nOuvrez la fiche complète pour renseigner : les choix caméra (mouvement, valeur de plan, focale, vitesse), les éléments du plan (décor, personnages, accessoires, véhicules), la mise en scène (placement caméra et acteurs, axe, entrée/sortie), la durée et le prompt de génération.\n\nSynchronisation\n'⟳ Synchronisation' met à jour tous les prompts si vous avez renommé des personnages, décors ou accessoires — vos descriptions restent cohérentes.\n\nAperçus visuels\nCliquez sur la colonne Mood d'un plan pour générer un aperçu visuel. '✦ Générer les Moods' traite tous les plans en une fois.\n\nGénération Seedance\nCliquez '▶' sur un plan pour lancer la génération. Si des personnages ou un décor sont assignés, leurs images sont automatiquement utilisées comme références visuelles pour plus de cohérence.\n\nVersions nommées\nSauvegardez des versions de votre découpage à chaque étape clé pour pouvoir revenir en arrière à tout moment.": "The shot table\nEach row represents a shot of your film. At a glance you see the visual preview, the sequence, the camera movement, the location, the characters, the duration and the generation prompt.\n\nEdit a shot (double-click)\nOpen the full record to fill in: camera choices (movement, shot size, focal length, speed), shot elements (location, characters, props, vehicles), staging (camera and actor placement, axis, entrance/exit), duration and generation prompt.\n\nSync\n'⟳ Sync' updates all prompts if you renamed characters, locations or props — your descriptions stay coherent.\n\nVisual previews\nClick a shot's Mood column to generate a visual preview. '✦ Generate Moods' processes all shots at once.\n\nSeedance generation\nClick '▶' on a shot to start generation. If characters or a location are assigned, their images are automatically used as visual references for more coherence.\n\nNamed versions\nSave versions of your breakdown at every key step so you can go back at any time.",
    "Créer un personnage\nCliquez '+ Ajouter'. Renseignez : nom, âge, rôle, description physique détaillée (cheveux, yeux, silhouette, traits distinctifs) et costume.\n\nGénérer un portrait\nDans la fiche, cliquez 'Générer portrait'. Nano Banana crée une image de référence. Plus la description physique est précise, plus le portrait sera fidèle au personnage imaginé.\n\nFiche 4 vues\nCliquez 'Générer fiche' pour obtenir face, 3/4, profil et dos. Cette fiche multi-vues donne à Seedance plus de cohérence sur plusieurs plans.\n\nAssigner à un plan\nDans le storyboard, ouvrez un plan et sélectionnez les personnages présents dans 'Éléments'. Les portraits assignés sont envoyés automatiquement comme images de référence à Seedance.\n\nStyle visuel\nChoisissez un style (cinéma, anime, photoréaliste…) pour orienter l'esthétique des portraits générés. Chaque personnage peut avoir son propre style.": "Create a character\nClick '+ Add'. Fill in: name, age, role, detailed physical description (hair, eyes, build, distinctive traits) and costume.\n\nGenerate a portrait\nIn the record, click 'Generate portrait'. Nano Banana creates a reference image. The more precise the physical description, the more faithful the portrait to your imagined character.\n\n4-view sheet\nClick 'Generate sheet' to get front, 3/4, profile and back. This multi-view sheet gives Seedance more coherence across shots.\n\nAssign to a shot\nIn the storyboard, open a shot and select the present characters in 'Elements'. Assigned portraits are automatically sent as reference images to Seedance.\n\nVisual style\nChoose a style (cinema, anime, photorealistic…) to guide the aesthetic of the generated portraits. Each character can have its own style.",
    "Créer un décor\nCliquez '+ Ajouter'. Renseignez : nom, type (INT./EXT.), description détaillée (architecture, lumière, ambiance, époque, éléments présents).\n\nGénérer l'image de référence\nCliquez 'Générer image' pour créer une référence visuelle via Nano Banana. Soyez précis sur l'ambiance, la lumière et les détails architecturaux.\n\nSheet 4 vues\nGénère quatre angles du décor (entrée, milieu, fond, détail). Utile pour les scènes complexes avec plusieurs axes caméra.\n\nStyle d'image\nChaque décor peut avoir son propre style (cinéma noir et blanc, photoréaliste, aquarelle…) indépendamment du style global du projet.\n\nAssigner à un plan\nDans l'édition d'un plan storyboard, choisissez le décor dans 'Éléments'. Son image est envoyée automatiquement comme référence visuelle à Seedance.": "Create a location\nClick '+ Add'. Fill in: name, type (INT./EXT.), detailed description (architecture, light, mood, era, present elements).\n\nGenerate the reference image\nClick 'Generate image' to create a visual reference via Nano Banana. Be precise about the mood, the light and the architectural details.\n\n4-view sheet\nGenerates four angles of the location (entrance, middle, background, detail). Useful for complex scenes with several camera axes.\n\nImage style\nEach location can have its own style (black-and-white cinema, photorealistic, watercolor…) independently of the project's global style.\n\nAssign to a shot\nWhen editing a storyboard shot, choose the location in 'Elements'. Its image is automatically sent as a visual reference to Seedance.",
    "Créer un accessoire\nDécrivez précisément l'objet : type, matière, couleur, état (neuf, abîmé, vintage), époque et contexte d'utilisation. Plus la description est précise, plus la génération sera fidèle.\n\nGénérer l'image\nCliquez 'Générer image' pour créer une référence visuelle de l'accessoire. Utilisez 'Générer une variation' pour explorer d'autres interprétations.\n\nNombre de générations\nChoisissez combien d'images générer en une fois. Naviguez entre les résultats avec les flèches du panneau de prévisualisation.\n\nAssigner à un plan\nDans l'édition d'un plan, section 'Éléments', sélectionnez les accessoires présents. Leurs images sont envoyées à Seedance comme références visuelles.": "Create a prop\nDescribe the object precisely: type, material, color, condition (new, worn, vintage), era and use context. The more precise the description, the more faithful the generation.\n\nGenerate the image\nClick 'Generate image' to create a visual reference of the prop. Use 'Generate a variation' to explore other interpretations.\n\nNumber of generations\nChoose how many images to generate at once. Navigate between the results with the arrows in the preview panel.\n\nAssign to a shot\nWhen editing a shot, in the 'Elements' section, select the present props. Their images are sent to Seedance as visual references.",
    "Rôle du HMC\nLe HMC documente les éléments visuels portés par les personnages : vêtements, accessoires de mode, maquillage, coiffure. Indispensable pour la continuité entre les plans et les jours de tournage.\n\nCréer un élément HMC\nRenseignez : type (costume, maquillage, coiffure, bijou…), nom, description détaillée et le personnage associé.\n\nImage de référence\nGénérez une image via Nano Banana pour visualiser l'élément. Ces images peuvent être partagées avec l'équipe costume/maquillage.\n\nStyle d'image\nChoisissez un style adapté : 'Photoréaliste' pour un rendu proche du réel, 'Fashion plate' pour un rendu costume de théâtre.": "Role of HMC\nHMC documents the visual elements worn by the characters: clothing, fashion accessories, makeup, hair. Essential for continuity between shots and shooting days.\n\nCreate an HMC item\nFill in: type (costume, makeup, hair, jewelry…), name, detailed description and the associated character.\n\nReference image\nGenerate an image via Nano Banana to visualize the item. These images can be shared with the costume/makeup team.\n\nImage style\nChoose a suitable style: 'Photorealistic' for a true-to-life render, 'Fashion plate' for a theatrical-costume render.",
    "Créer un véhicule\nRenseignez : marque, modèle, année, couleur, état (neuf, vieilli, modifié, accidenté) et toute particularité visuelle (autocollants, rouille, modification de carrosserie).\n\nImage de référence\nNano Banana génère le véhicule sur fond neutre. Pour les véhicules historiques ou fictifs, la description est particulièrement importante.\n\nAssigner à un plan\nDans l'édition d'un plan storyboard, sélectionnez le(s) véhicule(s) présent(s). Leurs images sont envoyées à Seedance comme références visuelles.\n\nCohérence entre plans\nEn assignant le même véhicule à plusieurs plans, vous garantissez une cohérence visuelle dans les séquences de poursuite ou de déplacement.": 'Create a vehicle\nFill in: brand, model, year, color, condition (new, aged, modified, damaged) and any visual particularity (stickers, rust, bodywork modification).\n\nReference image\nNano Banana generates the vehicle on a neutral background. For historical or fictional vehicles, the description is particularly important.\n\nAssign to a shot\nWhen editing a storyboard shot, select the present vehicle(s). Their images are sent to Seedance as visual references.\n\nCoherence across shots\nBy assigning the same vehicle to several shots, you ensure visual coherence in chase or travel sequences.',
    "Caméra et capteur\nChoisissez votre caméra principale (ARRI, RED, Sony, Canon…) et le format de capteur. Ces informations pré-remplissent les champs techniques du storyboard.\n\nOptiques\nRenseignez la série d'optiques (Cooke, Leica, Zeiss, Master Prime…) et les focales disponibles. Le storyboard proposera ces focales dans ses menus.\n\nFormat d'image\nDéfinissez le ratio : 1.33:1 (plein cadre), 1.78:1 (16:9), 1.85:1 (flat), 2.39:1 (scope). S'applique à la génération Seedance et à l'export.\n\nChaîne son\nDocumentez micros, perches, enregistreurs. Ces notes préparent la coordination avec le chef opérateur son.": "Camera and sensor\nChoose your main camera (ARRI, RED, Sony, Canon…) and the sensor format. This information pre-fills the storyboard's technical fields.\n\nOptics\nEnter the optics series (Cooke, Leica, Zeiss, Master Prime…) and the available focal lengths. The storyboard will offer these focal lengths in its menus.\n\nImage format\nSet the ratio: 1.33:1 (full frame), 1.78:1 (16:9), 1.85:1 (flat), 2.39:1 (scope). Applies to Seedance generation and export.\n\nSound chain\nDocument mics, boom poles, recorders. These notes prepare coordination with the sound recordist.",
    "Moteurs disponibles\n— ElevenLabs Turbo v2.5 : synthèse vocale de haute qualité avec sélection de voix préenregistrées (anglais, français et plus). Service payant, clé API requise.\n— F5-TTS Clonage : clone une voix depuis un échantillon audio de quelques secondes. Entraîné principalement sur l'anglais et le chinois — le français peut avoir un léger accent.\n\nWorkflow recommandé\n1. Écrivez le texte à doubler dans l'éditeur.\n2. Choisissez un moteur : ElevenLabs pour la qualité FR, F5-TTS pour reproduire une voix spécifique.\n3. Générez et écoutez le rendu.\n4. Importez dans DaVinci Resolve pour synchroniser avec la vidéo.\n\nDétourage automatique\nSupprimez le fond d'une image ou d'une vidéo automatiquement pour créer des fonds transparents, sans avoir besoin de fond vert.": 'Available engines\n— ElevenLabs Turbo v2.5: high-quality voice synthesis with a selection of pre-recorded voices (English, French and more). Paid service, API key required.\n— F5-TTS Cloning: clones a voice from a few-second audio sample. Trained mainly on English and Chinese — French may have a slight accent.\n\nRecommended workflow\n1. Write the text to dub in the editor.\n2. Choose an engine: ElevenLabs for FR quality, F5-TTS to reproduce a specific voice.\n3. Generate and listen to the result.\n4. Import into DaVinci Resolve to sync with the video.\n\nAutomatic background removal\nRemove the background of an image or video automatically to create transparent backgrounds, without needing a green screen.',
    "Générer depuis Storyboard\nSélectionnez un plan et cliquez '▶▶ Lancer'. Le prompt du plan est utilisé, traduit en anglais, et les références (personnages, décor) sont envoyées automatiquement. Quand des références visuelles sont disponibles, elles guident Seedance pour une cohérence visuelle accrue.\n\nModifier des clips\nImportez des clips existants et modifiez-les avec un prompt. Seedance applique la modification en préservant la structure visuelle. LatentSync resynchronise les lèvres sur une nouvelle piste audio.\n\nGénération directe\nAccès aux 13 moteurs (Seedance, Happy Horse, Kling, Veo 3.1, PixVerse, Sora 2…) avec leurs paramètres et tarifs spécifiques.\n\nVidéothèque\nGalerie de tous les clips générés pour ce projet. Cliquez sur un clip pour le prévisualiser, l'envoyer dans 'Modifier des clips', ou l'ouvrir.\n\nTarifs\nLa génération est facturée via fal.ai. Seedance 2.0 est le moteur recommandé pour la cohérence visuelle. Consultez le Manuel pour le comparatif des tarifs par moteur.": "Generate from Storyboard\nSelect a shot and click '▶▶ Launch'. The shot's prompt is used, translated to English, and the references (characters, location) are sent automatically. When visual references are available, they guide Seedance for increased visual coherence.\n\nEdit clips\nImport existing clips and modify them with a prompt. Seedance applies the change while preserving the visual structure. LatentSync re-syncs the lips to a new audio track.\n\nDirect generation\nAccess to the 13 engines (Seedance, Happy Horse, Kling, Veo 3.1, PixVerse, Sora 2…) with their specific parameters and pricing.\n\nVideo library\nGallery of all clips generated for this project. Click a clip to preview it, send it to 'Edit clips', or open it.\n\nPricing\nGeneration is billed via fal.ai. Seedance 2.0 is the recommended engine for visual coherence. See the Manual for the per-engine pricing comparison.",
    "Clé fal.ai\nCréez un compte sur fal.ai et générez une clé API dans votre tableau de bord. Donne accès à tous les moteurs vidéo (Seedance, Kling, Veo, PixVerse, Sora, Wan…) et aux modèles d'image (Flux).\n\nClé Anthropic\nCréez un compte sur console.anthropic.com. Utilisée pour : formatage du scénario, génération du storyboard, traduction des prompts, et l'assistant pédagogique.\n\nClé Nano Banana\nDédiée à la génération de portraits de personnages et d'images d'éléments (décors, accessoires, HMC, véhicules).\n\nDossier de sortie\nChoisissez où vos vidéos générées seront enregistrées. Par défaut, elles sont sauvegardées dans votre dossier Vidéos, sous-dossier PANDORA. Vous pouvez rediriger vers votre NAS ou dossier de projet DaVinci.\n\nMode sans clé\nSans clé fal.ai, PANDORA fonctionne en mode démonstration — les générations sont simulées sans consommation de crédits, pour découvrir l'interface.": 'fal.ai key\nCreate an account on fal.ai and generate an API key in your dashboard. Gives access to all video engines (Seedance, Kling, Veo, PixVerse, Sora, Wan…) and image models (Flux).\n\nAnthropic key\nCreate an account on console.anthropic.com. Used for: screenplay formatting, storyboard generation, prompt translation, and the learning assistant.\n\nNano Banana key\nDedicated to generating character portraits and element images (locations, props, HMC, vehicles).\n\nOutput folder\nChoose where your generated videos will be saved. By default they are saved in your Videos folder, PANDORA subfolder. You can redirect to your NAS or DaVinci project folder.\n\nKey-free mode\nWithout a fal.ai key, PANDORA runs in demo mode — generations are simulated without consuming credits, to explore the interface.',
    "Bienvenue dans PANDORA\nPANDORA est un outil de pré-production cinéma intégré à DaVinci Resolve. Il couvre l'ensemble du pipeline de pré-production : scénario, storyboard, castings, décors, accessoires, HMC, véhicules et génération vidéo IA.\n\nDémarrage rapide\n1. Créez ou ouvrez un projet depuis la page Projets.\n2. Rédigez votre scénario et utilisez Claude IA pour le formater.\n3. Générez le storyboard depuis le scénario.\n4. Ajoutez personnages, décors et accessoires avec images de référence.\n5. Générez vos clips vidéo depuis Studio IA.": 'Welcome to PANDORA\nPANDORA is a cinema pre-production tool integrated into DaVinci Resolve. It covers the entire pre-production pipeline: screenplay, storyboard, castings, locations, props, HMC, vehicles and AI video generation.\n\nQuick start\n1. Create or open a project from the Projects page.\n2. Write your screenplay and use Claude AI to format it.\n3. Generate the storyboard from the screenplay.\n4. Add characters, locations and props with reference images.\n5. Generate your video clips from AI Studio.',
    # ── Pont DaVinci v2, montage dans Resolve (04/10/2026) ──
    'Le pont PANDORA ne tourne pas dans DaVinci Resolve.':
        'The PANDORA bridge is not running in DaVinci Resolve.',
    'Le pont DaVinci ne répond pas (Resolve occupé, ou fenêtre du pont fermée).':
        'The DaVinci bridge is not responding (Resolve busy, or the bridge window was closed).',
    'Le pont DaVinci a coupé la connexion sans répondre.':
        'The DaVinci bridge closed the connection without answering.',
    'Réponse illisible du pont DaVinci.':
        'Unreadable answer from the DaVinci bridge.',
    'Le pont lancé dans DaVinci Resolve est une ancienne version.':
        'The bridge running in DaVinci Resolve is an old version.',
    'Import refusé par DaVinci Resolve.':
        'Import refused by DaVinci Resolve.',
    '1. Ouvrez DaVinci Resolve et un projet.\n2. Espace de travail → Scripts → seedance_bridge (laissez sa petite fenêtre ouverte).\n3. Revenez ici et cliquez sur « Connecter ».':
        '1. Open DaVinci Resolve and a project.\n2. Workspace → Scripts → seedance_bridge (keep its small window open).\n3. Come back here and click “Connect”.',
    "Le script n'est pas dans le menu ? Paramètres → DaVinci Resolve → « Installer / mettre à jour les scripts », puis redémarrez Resolve.":
        'The script is not in the menu? Settings → DaVinci Resolve → “Install / update the scripts”, then restart Resolve.',
    '1. Paramètres → DaVinci Resolve → « Installer / mettre à jour les scripts ».\n2. Fermez la fenêtre « PANDORA Bridge » dans Resolve (ou redémarrez Resolve).\n3. Relancez Espace de travail → Scripts → seedance_bridge.':
        '1. Settings → DaVinci Resolve → “Install / update the scripts”.\n2. Close the “PANDORA Bridge” window in Resolve (or restart Resolve).\n3. Relaunch Workspace → Scripts → seedance_bridge.',
    "Le pont tourne, mais l'API de DaVinci Resolve ne répond pas. Relancez seedance_bridge depuis Espace de travail → Scripts, avec un projet ouvert. Depuis Resolve 21.1, le scripting est réservé à DaVinci Resolve Studio.":
        'The bridge is running, but the DaVinci Resolve API does not respond. Relaunch seedance_bridge from Workspace → Scripts, with a project open. Since Resolve 21.1, scripting requires DaVinci Resolve Studio.',
    'Aucun projet ouvert dans DaVinci Resolve':
        'No project open in DaVinci Resolve',
    'Media Pool inaccessible':
        'Media Pool unavailable',
    'Délai dépassé — DaVinci Resolve est occupé (rendu, fenêtre ouverte…)':
        'Timed out — DaVinci Resolve is busy (rendering, a dialog open…)',
    'Boucle du pont arrêtée — relancez seedance_bridge':
        'Bridge loop stopped — relaunch seedance_bridge',
    "Pont PANDORA en cours d'arrêt":
        'The PANDORA bridge is shutting down',
    'Impossible de créer le chutier PANDORA':
        'Could not create the PANDORA bin',
    'Aucune timeline ouverte':
        'No timeline open',
    '— pont à mettre à jour':
        '— bridge needs updating',
    '— API DaVinci indisponible':
        '— DaVinci API unavailable',
    'pont':
        'bridge',
    '1.  Dans DaVinci : Espace de travail → Scripts → seedance_bridge':
        '1.  In DaVinci: Workspace → Scripts → seedance_bridge',
    '2.  Revenez ici et cliquez sur « Connecter » →':
        '2.  Come back here and click “Connect” →',
    'Installer / mettre à jour les scripts':
        'Install / update the scripts',
    'Copie seedance_bridge et pandora_send dans le dossier Scripts de DaVinci Resolve (sans droits administrateur si possible).':
        "Copies seedance_bridge and pandora_send into DaVinci Resolve's Scripts folder (without administrator rights when possible).",
    'Scripts PANDORA dans Resolve : à jour':
        'PANDORA scripts in Resolve: up to date',
    'Scripts PANDORA dans Resolve : à mettre à jour':
        'PANDORA scripts in Resolve: update needed',
    "DaVinci Resolve n'est pas détecté sur ce poste.":
        'DaVinci Resolve was not detected on this computer.',
    'Scripts PANDORA non installés dans Resolve.':
        'PANDORA scripts are not installed in Resolve.',
    'DaVinci Resolve introuvable':
        'DaVinci Resolve not found',
    "DaVinci Resolve n'est pas détecté sur ce poste. Installez-le, lancez-le une fois, puis recommencez.":
        'DaVinci Resolve was not detected on this computer. Install it, launch it once, then try again.',
    'Installation impossible':
        'Installation failed',
    'Script introuvable dans PANDORA :':
        'Script missing from PANDORA:',
    'Scripts installés dans :':
        'Scripts installed in:',
    'Écriture impossible dans :':
        'Could not write to:',
    "Redémarrez DaVinci Resolve : il ne liste les nouveaux scripts qu'à son démarrage. Ensuite : Espace de travail → Scripts → seedance_bridge.":
        'Restart DaVinci Resolve: it only lists new scripts at startup. Then: Workspace → Scripts → seedance_bridge.',
    'Si le pont tourne déjà dans Resolve, fermez sa fenêtre « PANDORA Bridge » puis relancez Espace de travail → Scripts → seedance_bridge.':
        'If the bridge is already running in Resolve, close its “PANDORA Bridge” window, then relaunch Workspace → Scripts → seedance_bridge.',
    'Scripts DaVinci':
        'DaVinci scripts',
    'DaVinci — Connexion impossible':
        'DaVinci — Connection failed',
    'import des clips · montage du storyboard · scripts':
        'clip import · storyboard assembly · scripts',
    'Studio requis dès Resolve 21.1':
        'Studio required from Resolve 21.1',
    "Fonctionnalité optionnelle. Jusqu'à Resolve 21.0, la version gratuite lance aussi le pont ; depuis Resolve 21.1, le scripting est réservé à DaVinci Resolve Studio. Sans pont : Storyboard → Action → « Exporter la timeline (XML) ».":
        'Optional feature. Up to Resolve 21.0, the free version can also run the bridge; since Resolve 21.1, scripting requires DaVinci Resolve Studio. Without the bridge: Storyboard → Action → “Export the timeline (XML)”.',
    'Connecter DaVinci Resolve — Guide':
        'Connect DaVinci Resolve — Guide',
    'Pont local  ·  Media Pool  ·  Timeline':
        'Local bridge  ·  Media Pool  ·  Timeline',
    'Comment ça fonctionne ?':
        'How does it work?',
    'PANDORA communique avec DaVinci Resolve par un <b>pont local</b> (un petit script Python lancé dans Resolve). Il importe les clips générés dans le Media Pool, rangés par séquence, monte le storyboard sur une timeline, et lit les clips de la timeline pour les modifier.':
        'PANDORA talks to DaVinci Resolve through a <b>local bridge</b> (a small Python script launched in Resolve). It imports the generated clips into the Media Pool, sorted by sequence, assembles the storyboard on a timeline, and reads the timeline clips so you can modify them.',
    'Étapes de configuration':
        'Setup steps',
    'Paramètres → DaVinci Resolve → « Installer / mettre à jour les scripts »':
        'Settings → DaVinci Resolve → “Install / update the scripts”',
    'Copie seedance_bridge et pandora_send dans le dossier Scripts de Resolve. Après une première installation, redémarrez Resolve.':
        "Copies seedance_bridge and pandora_send into Resolve's Scripts folder. After a first installation, restart Resolve.",
    'Ouvrez DaVinci Resolve et un projet':
        'Open DaVinci Resolve and a project',
    "Jusqu'à Resolve 20.x, un Python 3 64 bits doit être installé sur le poste (python.org, « pour tous les utilisateurs ») : Resolve s'en sert pour exécuter les scripts.":
        'Up to Resolve 20.x, a 64-bit Python 3 must be installed on the computer (python.org, “for all users”): Resolve uses it to run scripts.',
    'Dans DaVinci : Espace de travail → Scripts → seedance_bridge':
        'In DaVinci: Workspace → Scripts → seedance_bridge',
    'Une petite fenêtre « PANDORA Bridge » confirme que le pont est actif (port 19876). Laissez-la ouverte : la fermer arrête le pont.':
        'A small “PANDORA Bridge” window confirms the bridge is active (port 19876). Keep it open: closing it stops the bridge.',
    'Dans PANDORA → Paramètres, cliquez sur « Connecter »':
        'In PANDORA → Settings, click “Connect”',
    'Le voyant passe au vert ●. Les clips générés arrivent dans le chutier PANDORA, rangés par séquence (SQ01, SQ02…).':
        'The light turns green ●. Generated clips arrive in the PANDORA bin, sorted by sequence (SQ01, SQ02…).',
    '⚠  Version gratuite ou Studio ?':
        '⚠  Free version or Studio?',
    "Jusqu'à Resolve 21.0, la version gratuite lance aussi le pont depuis le menu Scripts. Depuis <b>Resolve 21.1</b> (septembre 2026), Blackmagic réserve le scripting Python à <b>DaVinci Resolve Studio</b> : le pont n'apparaît plus dans le menu de la version gratuite.<br><br>Sans pont, tout le reste fonctionne : la génération, et l'export de la timeline (Storyboard → Action → « Exporter la timeline (XML) »), que Resolve — gratuit ou Studio — et Premiere savent importer.":
        "Up to Resolve 21.0, the free version can also run the bridge from the Scripts menu. Since <b>Resolve 21.1</b> (September 2026), Blackmagic reserves Python scripting for <b>DaVinci Resolve Studio</b>: the bridge no longer appears in the free version's menu.<br><br>Without the bridge, everything else works: generation, and the timeline export (Storyboard → Action → “Export the timeline (XML)”), which Resolve — free or Studio — and Premiere can import.",
    'Dépannage':
        'Troubleshooting',
    'Connexion refusée':
        'Connection refused',
    'Lancez seedance_bridge dans Resolve (Espace de travail → Scripts) et laissez sa fenêtre ouverte.':
        'Launch seedance_bridge in Resolve (Workspace → Scripts) and keep its window open.',
    "Le script n'est pas dans le menu":
        'The script is not in the menu',
    "Paramètres → DaVinci Resolve → « Installer / mettre à jour les scripts », puis redémarrez Resolve. Version gratuite 21.1 ou plus : le menu n'affiche plus les scripts Python.":
        'Settings → DaVinci Resolve → “Install / update the scripts”, then restart Resolve. Free version 21.1 or later: the menu no longer shows Python scripts.',
    '« Pont à mettre à jour »':
        '“Bridge needs updating”',
    'Mettez les scripts à jour, fermez la fenêtre « PANDORA Bridge », puis relancez seedance_bridge.':
        'Update the scripts, close the “PANDORA Bridge” window, then relaunch seedance_bridge.',
    '« Port déjà utilisé » dans la fenêtre du pont':
        '“Port already in use” in the bridge window',
    'Un ancien pont tourne encore : fermez sa fenêtre, ou redémarrez Resolve.':
        'An older bridge is still running: close its window, or restart Resolve.',
    '« API DaVinci indisponible »':
        '“DaVinci API unavailable”',
    "Ouvrez un projet, puis relancez le pont depuis le menu Scripts. Resolve 20.x et antérieurs : vérifiez qu'un Python 3 64 bits est installé.":
        'Open a project, then relaunch the bridge from the Scripts menu. Resolve 20.x and earlier: check that a 64-bit Python 3 is installed.',
    'Pont à mettre à jour':
        'Bridge needs updating',
    'API DaVinci indisponible':
        'DaVinci API unavailable',
    'Connexion impossible':
        'Connection failed',
    'Lancez le pont dans DaVinci Resolve (Espace de travail → Scripts → seedance_bridge), puis connectez-vous pour activer cette option':
        'Launch the bridge in DaVinci Resolve (Workspace → Scripts → seedance_bridge), then connect to enable this option',
    'Import DaVinci impossible :':
        'DaVinci import failed:',
    'Fichier :':
        'File:',
    'Monter dans DaVinci Resolve':
        'Assemble in DaVinci Resolve',
    '🎞  Monter dans DaVinci Resolve':
        '🎞  Assemble in DaVinci Resolve',
    "Monte la dernière prise de chaque plan, dans l'ordre du storyboard, sur une\nnouvelle timeline de DaVinci Resolve (pont PANDORA lancé dans Resolve).":
        'Assembles the latest take of each shot, in storyboard order, on a\nnew DaVinci Resolve timeline (PANDORA bridge running in Resolve).',
    "Aucun plan de ce storyboard n'a encore de clip généré.":
        'No shot of this storyboard has a generated clip yet.',
    'Les clips sont cherchés dans le dossier vidéo du projet (SQ3_P16_02.mp4…).':
        "Clips are looked up in the project's video folder (SQ3_P16_02.mp4…).",
    'Plans montés (dernière prise) :':
        'Shots assembled (latest take):',
    'Plans sans clip, ignorés :':
        'Shots without a clip, skipped:',
    'Nom de la timeline dans DaVinci Resolve :':
        'Timeline name in DaVinci Resolve:',
    'Sans pont DaVinci : Action → « Exporter la timeline (XML) », puis Fichier → Importer → Timeline dans Resolve.':
        'Without the DaVinci bridge: Action → “Export the timeline (XML)”, then File → Import → Timeline in Resolve.',
    'Timeline créée dans DaVinci Resolve :':
        'Timeline created in DaVinci Resolve:',
    'Plans montés :':
        'Shots assembled:',
    'Clips déjà présents, réutilisés :':
        'Clips already present, reused:',
    'Fichiers introuvables :':
        'Files not found:',
    'Clips refusés par Resolve :':
        'Clips refused by Resolve:',
    # ── Export de timeline XML, attente de la file (04/10/2026) ──
    'Exporter la timeline (XML)':
        'Export the timeline (XML)',
    '📤  Exporter la timeline (XML)':
        '📤  Export the timeline (XML)',
    "Écrit une timeline Final Cut Pro 7 XML : la dernière prise de chaque plan,\ndans l'ordre du storyboard. À importer dans DaVinci Resolve (gratuit ou Studio)\nou dans Adobe Premiere — aucun pont nécessaire.":
        'Writes a Final Cut Pro 7 XML timeline: the latest take of each shot,\nin storyboard order. Import it into DaVinci Resolve (free or Studio)\nor Adobe Premiere — no bridge needed.',
    'Timeline exportée :':
        'Timeline exported:',
    'Plans (dernière prise) :':
        'Shots (latest take):',
    'i/s':
        'fps',
    'Clips illisibles, ignorés :':
        'Unreadable clips, skipped:',
    'DaVinci Resolve (gratuit ou Studio) : Fichier → Importer → Timeline, puis choisissez ce fichier.':
        'DaVinci Resolve (free or Studio): File → Import → Timeline, then choose this file.',
    'Adobe Premiere : Fichier → Importer.':
        'Adobe Premiere: File → Import.',
    'Plans à une autre cadence que la timeline :':
        'Shots at another frame rate than the timeline:',
    "vérifiez « Mixed frame rate format » à l'import dans Resolve.":
        'check “Mixed frame rate format” when importing into Resolve.',
    'Clips en 10 bits :':
        '10-bit clips:',
    'la version gratuite de Resolve ne les lit pas.':
        'the free version of Resolve cannot read them.',
    'Chemins avec accents :':
        'Paths with accents:',
    'si Resolve ne retrouve pas ces clips, indiquez-lui le dossier des vidéos quand il le demande.':
        'if Resolve cannot find these clips, point it to the video folder when it asks.',
    'Timeline Final Cut Pro 7 XML (*.xml)':
        'Final Cut Pro 7 XML timeline (*.xml)',
    'Export impossible : aucun clip lisible (ffprobe).':
        'Export failed: no readable clip (ffprobe).',
    'préparation du prompt final…':
        'preparing the final prompt…',
    # ── Compte ChatGPT (forfait Plus / Pro, 04/10/2026) ──
    'Compte ChatGPT (forfait Plus / Pro)':
        'ChatGPT account (Plus / Pro plan)',
    'Compte ChatGPT':
        'ChatGPT account',
    "Utilise votre abonnement ChatGPT Plus ou Pro pour les tâches texte de PANDORA, sans clé API. La connexion se fait dans votre navigateur, sur le site d'OpenAI.":
        "Uses your ChatGPT Plus or Pro subscription for PANDORA's text tasks, without an API key. You sign in from your browser, on OpenAI's website.",
    'Continuer avec ChatGPT':
        'Continue with ChatGPT',
    'Annuler la connexion':
        'Cancel sign-in',
    'Réessayer le forfait':
        'Retry the plan',
    'Se déconnecter':
        'Sign out',
    'Gérer l’utilisation':
        'Manage usage',
    "Utiliser ma clé API OpenAI quand le forfait ChatGPT est indisponible (facturé à l'usage)":
        'Use my OpenAI API key when the ChatGPT plan is unavailable (billed per use)',
    "Forfait Plus ou Pro requis. Pour l'instant, OpenAI coupe la session au bout d'une heure : PANDORA vous demandera alors de vous reconnecter.":
        'Plus or Pro plan required. For now, OpenAI ends the session after one hour: PANDORA will then ask you to sign in again.',
    'Forfait ChatGPT utilisé':
        'Using ChatGPT plan',
    'Session expirée : cliquez sur « Continuer avec ChatGPT » pour vous reconnecter.':
        'Session expired: click “Continue with ChatGPT” to sign in again.',
    "Limite d'utilisation atteinte : forfait en pause. Vérifiez vos réglages ChatGPT, puis « Réessayer le forfait ».":
        'Usage limit reached: plan paused. Check your ChatGPT settings, then “Retry the plan”.',
    'Ce compte ne peut pas utiliser son forfait dans PANDORA (Plus ou Pro requis).':
        'This account cannot use its plan in PANDORA (Plus or Pro required).',
    "Connecté, mais l'usage du forfait n'a pas été autorisé : reconnectez-vous et acceptez « Utiliser votre forfait ChatGPT ».":
        'Signed in, but plan usage was not allowed: sign in again and accept “Use your ChatGPT plan”.',
    'Premier modèle proposé par le compte':
        'First model offered by the account',
    "PANDORA va ouvrir la page de connexion d'OpenAI dans votre navigateur.\n\n• PANDORA reçoit votre nom, votre adresse e-mail et des jetons d'accès. Ils sont conservés UNIQUEMENT sur cet ordinateur (chiffrés sous Windows, dans un fichier réservé à votre compte sur macOS) et ne sont envoyés qu'à OpenAI.\n• Les requêtes texte de PANDORA (vos actions, et les automatismes que vous avez activés, comme « Recomposer automatiquement ») utiliseront votre forfait ChatGPT Plus ou Pro.\n• Vous pouvez vous déconnecter ici, ou dans ChatGPT : Réglages → Sécurité → Connexions.\n\nContinuer ?":
        "PANDORA will open OpenAI's sign-in page in your browser.\n\n• PANDORA receives your name, your email address and access tokens. They are kept ONLY on this computer (encrypted on Windows, in a file only your account can read on macOS) and are only ever sent to OpenAI.\n• PANDORA's text requests (your actions, and the automations you enabled, such as “Recompose automatically”) will use your ChatGPT Plus or Pro plan.\n• You can sign out here, or in ChatGPT: Settings → Security → Login connections.\n\nContinue?",
    'Vous utilisez votre forfait ChatGPT':
        'You’re using your ChatGPT plan',
    "Les requêtes éligibles de PANDORA utilisent votre forfait ChatGPT. Gérez l'utilisation dans vos réglages ChatGPT.":
        'Eligible usage in PANDORA uses your ChatGPT plan. Manage usage in your ChatGPT settings.',
    'Connexion impossible.':
        'Sign-in failed.',
    "Déconnecté sur ce poste. La révocation chez OpenAI n'a pas pu être confirmée : vous pouvez aussi déconnecter PANDORA dans ChatGPT (Réglages → Sécurité → Connexions).":
        'Signed out on this computer. The revocation at OpenAI could not be confirmed: you can also disconnect PANDORA in ChatGPT (Settings → Security → Login connections).',
    'Session ChatGPT expirée — reconnectez-vous : Paramètres → Assistant IA → « Continuer avec ChatGPT ».':
        'ChatGPT session expired — sign in again: Settings → AI Assistant → “Continue with ChatGPT”.',
    "Limite d'utilisation de votre forfait ChatGPT atteinte — Paramètres → Assistant IA → « Réessayer le forfait », ou autorisez le repli sur la clé API.":
        'ChatGPT plan usage limit reached — Settings → AI Assistant → “Retry the plan”, or allow the fallback to the API key.',
    'Ce compte ChatGPT ne peut pas utiliser son forfait dans PANDORA (forfait Plus ou Pro requis).':
        'This ChatGPT account cannot use its plan in PANDORA (Plus or Pro plan required).',
    'Compte ChatGPT non connecté — Paramètres → Assistant IA → « Continuer avec ChatGPT ».':
        'ChatGPT account not connected — Settings → AI Assistant → “Continue with ChatGPT”.',
    "Limite d'utilisation de votre forfait ChatGPT atteinte. Gérer l'utilisation : https://chatgpt.com/settings/usage":
        'Your ChatGPT plan usage limit has been reached. Manage usage: https://chatgpt.com/settings/usage',
    'Session ChatGPT expirée ou non connectée : Paramètres → Assistant IA → « Continuer avec ChatGPT ».':
        'ChatGPT session expired or not connected: Settings → AI Assistant → “Continue with ChatGPT”.',
    'Service ChatGPT momentanément indisponible : réessayez dans un instant.':
        'ChatGPT service temporarily unavailable: try again in a moment.',
    'Réponse ChatGPT incomplète : réessayez.':
        'Incomplete ChatGPT answer: try again.',
    'Aucun modèle ChatGPT disponible pour ce compte.':
        'No ChatGPT model available for this account.',
    # ── Qui facture la génération (distributeur réel, 04/10/2026) ──
    "La génération sera lancée en file d'attente — un clip après l'autre.":
        'Generation will run in a queue — one clip after another.',
    '⚠  Chaque plan est facturé par :':
        '⚠  Each shot is billed by:',
    '⚠  Chaque plan est facturé par le distributeur choisi.':
        '⚠  Each shot is billed by the selected distributor.',
    'Moteur local : aucun crédit consommé.':
        'Local engine: no credits used.',
    '💰  Génération facturée par :':
        '💰  Generation billed by:',
    '💰  Moteur local : aucun crédit consommé':
        '💰  Local engine: no credits used',
    "Tarifs détaillés dans le Manuel d'utilisation":
        'Detailed pricing in the User Manual',
    # ── Mode Batch de Claude (−50 %), 04/10/2026 ──
    'Mode économique pour la génération du storyboard : lots Claude (−50 %)':
        'Economy mode for storyboard generation: Claude batches (−50%)',
    "Les requêtes partent dans des lots Anthropic (Message Batches) : moitié prix,\nmais les résultats arrivent en quelques minutes (24 h au plus). Claude\nuniquement ; laissez PANDORA ouvert pendant l'attente.":
        'Requests go out in Anthropic batches (Message Batches): half price,\nbut results arrive within minutes (24 h at most). Claude only;\nkeep PANDORA open while waiting.',
    'Mode économique — lots Claude (−50 %)':
        'Economy mode — Claude batches (−50%)',
    'résultats en quelques minutes (24 h au plus) : laissez PANDORA ouvert.':
        'results within minutes (24 h at most): keep PANDORA open.',
    'Lots Claude (−50 %) :':
        'Claude batches (−50%):',
    'requêtes traitées':
        'requests processed',
    'laissez PANDORA ouvert.':
        'keep PANDORA open.',
    # ── AIODOS, mes machines (22/10/2026) ──
    'La puissance de calcul mise en commun, par Internet':
        'Computing power, pooled over the Internet',
    'Ouvrir AIODOS':
        'Open AIODOS',
    'Connexion et réglages':
        'Connection and settings',
    'Lieux de calcul demandés':
        'Requested compute locations',
    'Mes machines':
        'My machines',
    'Amis':
        'Friends',
    'Réseau public':
        'Public network',
    "Les lieux cochés partent avec la prochaine demande d'accès. Pour changer ceux "
    "d'un accès déjà donné : « Se déconnecter », puis « Se connecter à AIODOS ». "
    "AIODOS calcule aujourd'hui les gabarits ComfyUI sur ce PC et vos machines ; une "
    "image de référence ou un clip ne quitte jamais ce PC et vos machines.":
        "The ticked locations go with the next access request. To change those of an "
        "access already granted: “Sign out”, then “Connect to AIODOS”. Today AIODOS "
        "computes ComfyUI templates on this PC and your machines; a reference image or a "
        "clip never leaves this PC and your machines.",
    "Lieux changés : « Se déconnecter », puis « Se connecter à AIODOS » pour les "
    "appliquer. D'ici là, AIODOS garde ceux de l'accès déjà donné ({places}).":
        "Locations changed: “Sign out”, then “Connect to AIODOS” to apply them. Until "
        "then, AIODOS keeps those of the access already granted ({places}).",
    # Travaux de PANDORA : lieu retenu, fichiers jamais récupérés (28/10/2026)
    'Fichiers':
        'Files',
    'Récupérer':
        'Retrieve',
    '{n} à récupérer':
        '{n} to retrieve',
    '{n} récupéré(s)':
        '{n} retrieved',
    'Lieu retenu par AIODOS : {places}':
        'Location chosen by AIODOS: {places}',
    'lieu retenu : {places}':
        'location: {places}',
    "Range les fichiers du travail dans PANDORA/AIODOS, dans le dossier de sortie "
    "de PANDORA.":
        "Saves the job's files to PANDORA/AIODOS, in PANDORA's output folder.",
    "{n} travail(s) ont des fichiers jamais récupérés ({size}) — PANDORA fermé "
    "pendant le calcul, par exemple. AIODOS ne les efface jamais seul : "
    "choisissez-les, puis « Récupérer » ou « Oublier », sinon sa réserve finit "
    "par se remplir.":
        "{n} job(s) have never-retrieved files ({size}) — PANDORA closed during the "
        "computation, for example. AIODOS never erases them on its own: select them, "
        "then “Retrieve” or “Forget”, or its storage ends up full.",
    'Oublier ce travail ?':
        'Forget this job?',
    "Ce travail a {n} fichier(s) jamais récupéré(s). L'oublier les "
    "efface aussi dans AIODOS (sinon ils y resteraient sans fin). "
    "« Récupérer » d'abord si vous les voulez.\n\nOublier ce travail "
    "et effacer ces fichiers ?":
        "This job has {n} never-retrieved file(s). Forgetting it also erases them in "
        "AIODOS (otherwise they would stay there forever). “Retrieve” first if you "
        "want them.\n\nForget this job and erase these files?",
    'Récupération des fichiers…':
        'Retrieving the files…',
    '{n} fichier(s) récupéré(s) dans {folder}':
        '{n} file(s) retrieved to {folder}',
    "Travail oublié ; {n} fichier(s) jamais récupéré(s) effacé(s) "
    "dans AIODOS.":
        'Job forgotten; {n} never-retrieved file(s) erased in AIODOS.',
    'Travail oublié.':
        'Job forgotten.',
    "Ce travail n'a aucun fichier à récupérer.":
        'This job has no file to retrieve.',
    'AIODOS — calcul sur : {places}':
        'AIODOS — computing on: {places}',
    'une référence ou un clip reste sur vos machines':
        'a reference or a clip stays on your machines',
    'le réseau public ne calcule pas encore les gabarits ComfyUI':
        'the public network does not compute ComfyUI templates yet',
    'AIODOS — ce calcul était déjà lancé : PANDORA le reprend.':
        'AIODOS — this computation was already started: PANDORA picks it up.',
    'réseau public : pas encore pour ComfyUI':
        'public network: not yet for ComfyUI',
    'pas encore pour ComfyUI : calcul sur vos machines':
        'not yet for ComfyUI: computed on your machines',
    "AIODOS ne fait pas encore calculer les gabarits ComfyUI par le réseau "
    "public : il les calcule sur ce PC et vos machines, et le dit après l'envoi.":
        "AIODOS does not have ComfyUI templates computed by the public network yet: "
        "it computes them on this PC and your machines, and says so after sending.",
    # Droit manquant (28/10/2026)
    'IA texte':
        'text AI',
    'images et vidéos (gabarits ComfyUI)':
        'images and videos (ComfyUI templates)',
    "Demander l'accès manquant":
        'Request the missing access',
    'droit manquant : {what}':
        'missing right: {what}',
    'connecté · droit manquant':
        'connected · missing right',
    "AIODOS va afficher la demande du droit qui manque à PANDORA. Vérifiez que le "
    "code y est le même, puis autorisez-le.":
        "AIODOS will show the request for the right PANDORA is missing. Check that the "
        "code there is the same, then authorize it.",
    "Un droit décoché sur la carte d'accord d'AIODOS (les images et vidéos, par "
    "exemple) se redemande ici : « Demander l'accès manquant ». Les lieux de calcul "
    "d'un accès déjà donné ne changent pas ainsi : pour les modifier, « Se "
    "déconnecter », puis « Se connecter à AIODOS ».":
        "A right unticked on AIODOS's consent card (images and videos, for example) is "
        "requested again here: “Request the missing access”. The compute locations of "
        "an access already granted do not change this way: to change them, “Sign out”, "
        "then “Connect to AIODOS”.",
    'Machines':
        'Machines',
    'Machine':
        'Machine',
    'En cours':
        'Running',
    'Faites':
        'Done',
    'Modèles IA':
        'AI models',
    'Travaux de PANDORA':
        'PANDORA jobs',
    'Travail':
        'Job',
    'Avancement':
        'Progress',
    'Lancé':
        'Started',
    'Pause':
        'Pause',
    'Reprendre':
        'Resume',
    'Relancer les échecs':
        'Retry failures',
    'Oublier':
        'Forget',
    'Connectez PANDORA à AIODOS pour voir vos machines et vos travaux.':
        'Connect PANDORA to AIODOS to see your machines and jobs.',
    "Aucune machine ne s'annonce encore : ouvrez ComfyUI ou un modèle de conversation dans AIODOS, sur ce PC ou une machine appairée.":
        'No machine has announced itself yet: open ComfyUI or a chat model in AIODOS, on this PC or a paired machine.',
    '{n} en cours · {m} au total':
        '{n} running · {m} in total',
    'à jour à {t}':
        'updated at {t}',
    'calcule':
        'computing',
    'prête':
        'ready',
    'connue':
        'known',
    '{n} modèle(s)':
        '{n} model(s)',
    'ami':
        'friend',
    'en file':
        'queued',
    'en cours':
        'running',
    'mise en pause…':
        'pausing…',
    'en pause':
        'paused',
    'annulation…':
        'cancelling…',
    'terminé':
        'completed',
    'échoué':
        'failed',
    'annulé':
        'cancelled',
    '{n} machine(s)':
        '{n} machine(s)',
    '{n} travail(s) en cours':
        '{n} job(s) running',
    'AIODOS · machines connectées':
        'AIODOS · connected machines',
    'Travail en cours : {label}':
        'Current job: {label}',
    'Aucun travail en cours.':
        'No job running.',
    'Paramètres → AIODOS.':
        'Settings → AIODOS.',
    "Aucune machine ne s'annonce encore.":
        'No machine has announced itself yet.',
    'Gabarit':
        'Template',
    'Calcul':
        'Compute',
    'Texte → image':
        'Text → image',
    "Édition d'image (références)":
        'Image editing (references)',
    'Édition':
        'Editing',
    'Inpainting':
        'Inpainting',
    'Agrandissement':
        'Upscaling',
    'Personnage / mouvement':
        'Character / motion',
    'Interpolation':
        'Interpolation',
    'Outils':
        'Tools',
    '{n} réf.':
        '{n} ref.',
    "Le gabarit ComfyUI qui calcule l'image ou la vidéo (0 $). Les modèles qui manquent se téléchargent depuis Paramètres → Modules externes → ComfyUI.":
        'The ComfyUI template that computes the image or video ($0). Missing models download from Settings → External modules → ComfyUI.',
    'ComfyUI · gabarit':
        'ComfyUI · template',
    "AIODOS n'est pas prêt : {message} Paramètres → AIODOS.":
        'AIODOS is not ready: {message} Settings → AIODOS.',
    "Cette version d'AIODOS ne calcule pas encore les gabarits ComfyUI : laissez-la se mettre à jour, ou choisissez « Calcul : Ce PC ».":
        'This version of AIODOS cannot compute ComfyUI templates yet: let it update itself, or choose “Compute: This PC”.',
    "PANDORA n'a pas le droit de faire calculer ses gabarits par AIODOS : Paramètres → AIODOS → « Demander l'accès manquant ».":
        'PANDORA is not allowed to have AIODOS compute its templates: Settings → AIODOS → “Request the missing access”.',
    "PANDORA n'a pas le droit de converser avec AIODOS : Paramètres → AIODOS → « Demander l'accès manquant ».":
        'PANDORA is not allowed to chat with AIODOS: Settings → AIODOS → “Request the missing access”.',
    'Modèle(s) manquant(s) : {names}{where}.':
        'Missing model(s): {names}{where}.',
    ' sur {machine}':
        ' on {machine}',
    'Paramètres → AIODOS → « Se connecter à AIODOS ».':
        'Settings → AIODOS → “Connect to AIODOS”.',
    "L'accès de PANDORA a été retiré dans AIODOS : reconnectez-vous depuis Paramètres → AIODOS.":
        "PANDORA's access was removed in AIODOS: reconnect from Settings → AIODOS.",
    "L'accès de PANDORA a expiré : reconnectez-vous depuis Paramètres → AIODOS.":
        "PANDORA's access has expired: reconnect from Settings → AIODOS.",
    "Paramètres → AIODOS → « Demander l'accès manquant » pour demander ce droit.":
        'Settings → AIODOS → “Request the missing access” to ask for this right.',
    "Ce lieu de calcul n'est pas autorisé dans AIODOS (Réglages → Applications et autres outils).":
        'This compute location is not allowed in AIODOS (Settings → Applications and other tools).',
    'Lancez AIODOS : Paramètres → AIODOS → « Lancer AIODOS ».':
        'Start AIODOS: Settings → AIODOS → “Start AIODOS”.',
    'Ouvrez ComfyUI et accordez-le dans AIODOS (Réglages → Moteurs des applications) sur au moins une machine.':
        'Open ComfyUI and grant it in AIODOS (Settings → App engines) on at least one machine.',
    'Une machine a décroché : relancez dans un instant.':
        'A machine dropped out: try again in a moment.',
    'Installez-les dans le ComfyUI de cette machine, ou choisissez « Calcul : Ce PC » si ce PC les a.':
        "Install them in that machine's ComfyUI, or choose “Compute: This PC” if this PC has them.",
    "La réserve de fichiers d'AIODOS est pleine : onglet AIODOS → « Récupérer » ou « Oublier » les travaux finis.":
        "AIODOS's file storage is full: AIODOS tab → “Retrieve” or “Forget” the finished jobs.",
    'AIODOS est occupé : réessayez dans un instant.':
        'AIODOS is busy: try again in a moment.',
    "Un fichier dépasse 100 Mo, la limite d'un envoi à AIODOS : réduisez le clip.":
        'A file exceeds 100 MB, the limit for one upload to AIODOS: shorten the clip.',
    "Cette fonction arrivera avec une prochaine version d'AIODOS ou de PANDORA.":
        'This feature will come with a future version of AIODOS or PANDORA.',
    "AIODOS — aucune machine n'a pris le calcul à temps : ouvrez ComfyUI sur ce PC ou sur une de vos machines (et accordez-le dans AIODOS, Réglages → Moteurs des applications), puis relancez.":
        'AIODOS — no machine picked up the job in time: open ComfyUI on this PC or on one of your machines (and grant it in AIODOS, Settings → App engines), then try again.',
    "aucune unité n'a pu se faire.":
        'no unit could be done.',
    'Échec côté ComfyUI ({where}) : {reason}':
        'ComfyUI failure ({where}): {reason}',
    "Ce gabarit attend un fichier d'entrée (nœud {node} « {cls} ») que PANDORA ne lui donne pas : ajoutez une image de référence, ou choisissez un autre gabarit.":
        'This template expects an input file (node {node} “{cls}”) that PANDORA does not give it: add a reference image, or choose another template.',
    'AIODOS — envoi du travail…':
        'AIODOS — sending the job…',
    'AIODOS — calcul en cours…':
        'AIODOS — computing…',
    'AIODOS ne répond plus — nouvel essai…':
        'AIODOS is not responding — retrying…',
    'AIODOS — rapatriement des fichiers…':
        'AIODOS — fetching the files…',
    'AIODOS ✓ calculé par {machines}':
        'AIODOS ✓ computed by {machines}',
    'Pour préparer ce gabarit, PANDORA lit ses définitions dans le ComfyUI de ce PC (AIODOS ne les transmet pas encore) : lancez ComfyUI une fois sur ce PC, puis relancez.':
        "To prepare this template, PANDORA reads its definitions from this PC's ComfyUI (AIODOS does not relay them yet): start ComfyUI once on this PC, then try again.",
    'Ce PC':
        'This PC',
    'Mes machines · AIODOS':
        'My machines · AIODOS',
    'Où se calculent les gabarits ComfyUI : sur ce PC, ou réparti entre vos machines par AIODOS (Paramètres → AIODOS).':
        'Where ComfyUI templates are computed: on this PC, or shared across your machines by AIODOS (Settings → AIODOS).',
    'ComfyUI injoignable : lancez ComfyUI Desktop, puis relancez.':
        'ComfyUI unreachable: start ComfyUI Desktop, then try again.',
    'Se connecter à AIODOS':
        'Connect to AIODOS',
    "AIODOS va afficher une demande d'accès de PANDORA. Vérifiez que le code y est le même, puis autorisez PANDORA.":
        'AIODOS will show an access request from PANDORA. Check that the code there is the same, then authorize PANDORA.',
    'Demande en cours…':
        'Request in progress…',
    "Autorisez PANDORA dans la fenêtre d'AIODOS.":
        'Authorize PANDORA in the AIODOS window.',
    "AIODOS (22eme Arkane) relie par Internet les machines de personnes qui ne se "
    "connaissent pas, pour mettre leur puissance en commun ; vos propres machines "
    "et le réseau local viennent ensuite. Installé, il prête par défaut une part de "
    "ce PC au réseau public (60 % de sa puissance au plus, jamais sur batterie ; "
    "tout se coupe dans ses Réglages). Les travaux de PANDORA restent là où vous le "
    "choisissez ci-dessous : par défaut ce PC, et une référence ou un clip jamais "
    "ailleurs que sur vos machines. AIODOS se met à jour seul : PANDORA lui parle "
    "sans l'embarquer.":
        "AIODOS (22eme Arkane) links the machines of people who do not know each other "
        "over the Internet, to pool their power; your own machines and the local network "
        "come next. Once installed, it lends part of this PC to the public network by "
        "default (60% of its power at most, never on battery; everything can be turned "
        "off in its Settings). PANDORA's jobs stay where you choose below: this PC by "
        "default, and a reference or a clip never anywhere but your machines. AIODOS "
        "updates itself: PANDORA talks to it without bundling it.",
    "État d'AIODOS : non vérifié.":
        'AIODOS status: not checked.',
    'Lancer AIODOS':
        'Start AIODOS',
    'Calcul des gabarits ComfyUI':
        'ComfyUI template computing',
    "Ce que PANDORA envoie à AIODOS : le graphe du gabarit, le prompt et les images ou le clip qu'il lit. Avec une image de référence ou un clip, le calcul reste sur ce PC et vos machines, jamais chez des amis ni sur le réseau public. La clé d'accès est gardée chiffrée sur ce PC (jamais dans config.json).":
        "What PANDORA sends to AIODOS: the template graph, the prompt and the images or clip it reads. With a reference image or a clip, computing stays on this PC and your machines, never at friends' or on the public network. The access key is kept encrypted on this PC (never in config.json).",
    "Lecture de l'état d'AIODOS…":
        'Reading AIODOS status…',
    'ce PC':
        'this PC',
    'mes machines':
        'my machines',
    'amis':
        'friends',
    'réseau public':
        'public network',
    'connecté':
        'connected',
    'non installé':
        'not installed',
    'non connecté':
        'not connected',
    "Lancement d'AIODOS…":
        'Starting AIODOS…',
    'Déconnexion…':
        'Disconnecting…',
    'mes machines · gabarits ComfyUI · IA texte':
        'my machines · ComfyUI templates · text AI',
    "Le modèle « {m} » n'est plus dans AIODOS : choisissez-en un autre dans Paramètres → Assistant IA.":
        'The model “{m}” is no longer in AIODOS: choose another one in Settings → AI Assistant.',
    'Aucun modèle de conversation dans AIODOS : installez-en un dans AIODOS (page Modèles).':
        'No chat model in AIODOS: install one in AIODOS (Models page).',
    "Le modèle « {m} » d'AIODOS ne voit pas les images : choisissez un modèle avec la vision.":
        'AIODOS model “{m}” cannot see images: choose a model with vision.',
    'AIODOS — mes machines':
        'AIODOS — my machines',
    # Thèmes de couleur + fenêtre Nouveautés (27/10/2026)
    "Nuit bleue": "Night blue",
    "Le bleu sombre d'origine, turquoise et violet.":
        "The original dark blue, teal and violet.",
    "Noir & or": "Black & gold",
    "Noir profond et or, aux couleurs du logo.":
        "Deep black and gold, the logo's colours.",
    "Néon": "Neon",
    "Nuit violette, magenta et cyan électriques.":
        "Violet night, electric magenta and cyan.",
    "Émeraude": "Emerald",
    "Vert profond, émeraude vive et ambre.":
        "Deep green, bright emerald and amber.",
    "Braise": "Ember",
    "Brun sombre, orange vif et jaune soleil.":
        "Dark brown, vivid orange and sun yellow.",
    "Fond clair, pour les pièces lumineuses.":
        "Light background, for bright rooms.",
    "Le thème « {name} » sera appliqué au redémarrage de PANDORA.":
        "The “{name}” theme will be applied when PANDORA restarts.",
    "Redémarrer maintenant": "Restart now",
    "Nouveautés de PANDORA": "What's new in PANDORA",
    "Version {v} — et l'historique des versions précédentes.":
        "Version {v} — and the history of previous versions.",
    "cette version": "this version",
    "Ne plus afficher jusqu'à la prochaine version": "Don't show again until the next version",
    "Aucune note de version n'est disponible.": "No release notes are available.",
    "Version {v}": "Version {v}",
    "✦  Nouveautés": "✦  What's new",
    "Apparence": "Appearance",
    "Noir": "Black",
    "Les couleurs de PANDORA sur fond noir.": "PANDORA's colours on a black background.",
    "Redémarrez PANDORA pour appliquer ce thème.": "Restart PANDORA to apply this theme.",
    "Retirer le fond": "Remove background",
    "Retire le fond et la couleur du texte collé (sélection, sinon tout le texte)":
        "Removes the background and colour of pasted text (selection, otherwise all the text)",
    "AFFICHAGE ET AIDE": "DISPLAY AND HELP",
    "LANGUE": "LANGUAGE",
    # FilmCraft (27/10/2026)
    "FilmCraft n'est pas installé sur cet ordinateur.": "FilmCraft is not installed on this computer.",
    "FilmCraft est fermé : « Ouvrir FilmCraft relié à PANDORA ».":
        "FilmCraft is closed: “Open FilmCraft linked to PANDORA”.",
    "FilmCraft est ouvert sans le pont de PANDORA : fermez-le puis rouvrez-le depuis "
    "PANDORA, ou cochez « Toujours relier FilmCraft » dans les Paramètres.":
        "FilmCraft is open without PANDORA's bridge: close it and reopen it from PANDORA, "
        "or tick “Always link FilmCraft” in Settings.",
    "FilmCraft est ouvert et relié à PANDORA.": "FilmCraft is open and linked to PANDORA.",
    "Import FilmCraft impossible :": "FilmCraft import failed:",
    "Ouvrir FilmCraft relié à PANDORA maintenant ?": "Open FilmCraft linked to PANDORA now?",
    "FilmCraft s'ouvre. Ouvrez ou créez votre projet, puis relancez la commande.":
        "FilmCraft is opening. Open or create your project, then run the command again.",
    "Nom de la séquence dans FilmCraft :": "Sequence name in FilmCraft:",
    "Montage dans FilmCraft impossible :": "Could not edit in FilmCraft:",
    "Séquence créée dans FilmCraft :": "Sequence created in FilmCraft:",
    "Clips refusés par FilmCraft :": "Clips rejected by FilmCraft:",
    "FilmCraft, le logiciel de montage de la suite ArtCraft : PANDORA y envoie "
    "chaque clip généré (chutier PANDORA, un sous-chutier par séquence) et peut y "
    "monter le storyboard (Storyboard → Action → « Monter dans FilmCraft »).":
        "FilmCraft, the editing software of the ArtCraft suite: PANDORA sends it every "
        "generated clip (PANDORA bin, one sub-bin per sequence) and can cut the storyboard "
        "in it (Storyboard → Action → “Edit in FilmCraft”).",
    "Ouvrir FilmCraft relié à PANDORA": "Open FilmCraft linked to PANDORA",
    "Envoyer chaque clip généré à FilmCraft quand il est ouvert":
        "Send every generated clip to FilmCraft when it is open",
    "Toujours relier FilmCraft à PANDORA, même ouvert depuis le menu Démarrer":
        "Always link FilmCraft to PANDORA, even when opened from the Start menu",
    "Enregistre le port et le jeton du pont dans les variables d'environnement de "
    "votre compte Windows. Prend effet au prochain lancement de FilmCraft.":
        "Stores the bridge's port and token in your Windows account's environment "
        "variables. Takes effect the next time FilmCraft starts.",
    "FilmCraft s'ouvre…": "FilmCraft is opening…",
    "import automatique des clips · montage": "automatic clip import · editing",
    "🎞  Monter dans FilmCraft": "🎞  Edit in FilmCraft",
    "Monte la dernière prise de chaque plan, dans l'ordre du storyboard, sur une\n"
    "nouvelle séquence de FilmCraft (ouvert et relié à PANDORA).":
        "Cuts the last take of each shot, in storyboard order, onto a new\n"
        "FilmCraft sequence (open and linked to PANDORA).",
    "thème · langue · double écran · manuel · dictée · dossier des projets":
        "theme · language · dual screen · manual · dictation · projects folder",
    "Découvrir AIODOS": "Discover AIODOS",
    "Installer AIODOS": "Install AIODOS",
    "AIODOS relie par Internet les ordinateurs de personnes qui ne se connaissent "
    "pas, pour mettre leur puissance de calcul en commun ; il relie aussi vos "
    "propres machines, chez vous ou en réseau local. Une fois installé, il prête "
    "par défaut une part de ce PC au réseau public : 60 % de sa puissance au plus, "
    "jamais sur batterie, et tout se coupe dans ses Réglages. Les travaux de "
    "PANDORA, eux, restent là où PANDORA le demande : par défaut ce PC, et une "
    "image de référence ou un clip jamais ailleurs que sur vos machines. Gratuit, "
    "sans abonnement.":
        "AIODOS links the computers of people who do not know each other over the "
        "Internet, to pool their computing power; it also links your own machines, at "
        "home or on the local network. Once installed, it lends part of this PC to the "
        "public network by default: 60% of its power at most, never on battery, and "
        "everything can be turned off in its Settings. PANDORA's jobs, for their part, "
        "stay where PANDORA asks: this PC by default, and a reference image or a clip "
        "never anywhere but your machines. Free, no subscription.",
    "Après l'installation, lancez AIODOS puis revenez ici : « Se connecter à AIODOS ».":
        "After installing, start AIODOS then come back here: “Connect to AIODOS”.",
    # Moteur IA ComfyUI + réseau public d'AIODOS (27/10/2026)
    "Moteur IA": "AI engine",
    "Réseau public · AIODOS": "Public network · AIODOS",
    "Où se calcule le moteur IA : sur ce PC, réparti entre vos machines par "
    "AIODOS, ou sur le réseau public d'AIODOS (onglet AIODOS). Une image de "
    "référence ou un clip ne quitte jamais ce PC et vos machines.":
        "Where the AI engine computes: on this PC, spread over your machines by "
        "AIODOS, or on AIODOS's public network (AIODOS tab). A reference image or a "
        "clip never leaves this PC and your machines.",
    "Le moteur IA (gabarit ComfyUI) qui calcule l'image ou la vidéo (0 $), rangé "
    "par famille de modèles, du plus puissant au plus léger. Les modèles qui "
    "manquent se téléchargent depuis Paramètres → Modules externes → ComfyUI.":
        "The AI engine (ComfyUI template) that computes the image or video ($0), "
        "grouped by model family, from the most powerful to the lightest. Missing "
        "models download from Settings → External modules → ComfyUI.",
    # Dictée vocale ORAKLE (27/10/2026)
    "Dictée vocale (ORAKLE)": "Voice dictation (ORAKLE)",
    "DICTÉE VOCALE (ORAKLE)": "VOICE DICTATION (ORAKLE)",
    "Clic : parlez, puis recliquez pour écrire le texte":
        "Click: speak, then click again to write the text",
    "{key} maintenu : parlez, relâchez pour écrire": "Hold {key}: speak, release to write",
    "{key} deux fois : mains libres, puis {key} pour écrire":
        "{key} twice: hands-free, then {key} to write",
    "Échap : annuler la dictée": "Esc: cancel dictation",
    "Transcription en cours…": "Transcribing…",
    "Transcription…": "Transcribing…",
    "Micro indisponible : {e}": "Microphone unavailable: {e}",
    "La dictée a échoué : {e}": "Dictation failed: {e}",
    "Rien entendu": "Nothing heard",
    "Texte dicté copié dans le presse-papiers": "Dictated text copied to the clipboard",
    "Le modèle de dictée se télécharge…": "The dictation model is downloading…",
    "La dictée a besoin du modèle Whisper « {name} » ({size} Mo environ). Il "
    "se télécharge une seule fois ; ensuite tout reste sur cet ordinateur, "
    "sans connexion.":
        "Dictation needs the Whisper “{name}” model (about {size} MB). It downloads "
        "only once; after that everything stays on this computer, offline.",
    "Téléchargement du modèle de dictée…": "Downloading the dictation model…",
    "Dictée prête : cliquez sur le micro et parlez":
        "Dictation ready: click the microphone and speak",
    "Téléchargement du modèle impossible : vérifiez la connexion":
        "Could not download the model: check the connection",
    "Micro de dictée dans les champs de texte": "Dictation microphone in text fields",
    "Le moteur de dictée n'est pas présent dans cette installation.":
        "The dictation engine is not part of this installation.",
    "modèle Whisper « {name} » prêt": "Whisper “{name}” model ready",
    "modèle Whisper « {name} » téléchargé à la première dictée ({size} Mo environ)":
        "Whisper “{name}” model downloaded at the first dictation (about {size} MB)",
    "réglages et dictionnaire d'ORAKLE repris": "ORAKLE's settings and dictionary reused",
    "réglages par défaut d'ORAKLE (français, anglais, espagnol)":
        "ORAKLE's default settings (French, English, Spanish)",
    "Moteur ORAKLE {v} intégré": "Built-in ORAKLE {v} engine",
    "Tout reste sur cet ordinateur.": "Everything stays on this computer.",
    "thème · double écran · manuel · dictée · dossier des projets":
        "theme · dual screen · manual · dictation · projects folder",
    # ── Onglet « 3D » (29/10/2026) : vue d'ARKLIGHT, inspecteur, bibliothèque ──
    "Aucune sélection": "No selection",
    "Cadrer": "Frame",
    "Centrer la vue sur l'élément": "Center the view on the item",
    "Allumé": "On",
    "Blanc (température)": "White (temperature)",
    "Température (K)": "Temperature (K)",
    "Teinte / saturation": "Hue / saturation",
    "Hauteur (m)": "Height (m)",
    "Viser le personnage": "Aim at the character",
    "Oriente le projecteur vers le premier personnage": "Points the light at the first character",
    "Personnage du casting": "Cast character",
    "Pose": "Pose",
    "Taille (cm)": "Height (cm)",
    "Focale (mm)": "Focal length (mm)",
    "Hauteur d'objectif (m)": "Lens height (m)",
    "Caméra du plan (celle du prompt)": "Shot camera (the prompt's camera)",
    "Voir par cette caméra": "Look through this camera",
    "Aucune sélection — cliquez un élément dans la vue, ou ajoutez-en un avec les boutons « + ».": "No selection — click an item in the view, or add one with the “+” buttons.",
    "— Figurant (sans fiche) —": "— Extra (no profile) —",
    "Perspective": "Perspective",
    "Côté": "Side",
    "Point de vue de la vue 3D": "Point of view of the 3D view",
    "👁  Caméra du plan": "👁  Shot camera",
    "Voir exactement ce que filme la caméra du plan (Échap pour revenir à la vue libre)": "See exactly what the shot camera films (Esc to return to the free view)",
    "Poignées de déplacement": "Move handles",
    "Pivoter": "Rotate",
    "Poignées de rotation": "Rotation handles",
    "＋ Projecteur": "＋ Light",
    "Ajouter un projecteur de la bibliothèque d'ARKLIGHT": "Add a light from the ARKLIGHT library",
    "＋ Personnage": "＋ Character",
    "Ajouter un personnage du plan ou un figurant": "Add a character of the shot or an extra",
    "＋ Décor": "＋ Set",
    "Ajouter un meuble, un élément de décor, un véhicule…": "Add furniture, a set piece, a vehicle…",
    "＋ Grip": "＋ Grip",
    "Ajouter un cadre, un drapeau, un réflecteur…": "Add a frame, a flag, a reflector…",
    "SÉLECTION": "SELECTION",
    "ÉCRIT DANS LE PROMPT": "WRITTEN IN THE PROMPT",
    "WebGL indisponible : la vue 3D ne peut pas dessiner sur ce poste.": "WebGL unavailable: the 3D view cannot draw on this computer.",
    "Vue 3D": "3D view",
    "Figurant (homme)": "Extra (man)",
    "Figurante (femme)": "Extra (woman)",
    "Enfant": "Child",
    "La vue 3D se prépare…": "The 3D view is getting ready…",
    "Rien à écrire pour l'instant.": "Nothing to write yet.",
    "Debout": "Standing",
    "Marche": "Walking",
    "Assis": "Sitting",
    "Allongé": "Lying down",
    "Bras croisés": "Arms crossed",
    "Au téléphone": "On the phone",
    "Montre du doigt": "Pointing",
    "Bras levés": "Arms raised",
    "Super 35": "Super 35",
    "Plein format": "Full frame",
    "Micro 4/3": "Micro 4/3",
    "La vue 3D a besoin de QtWebEngine, absent de cette installation.": "The 3D view needs QtWebEngine, which is missing from this installation.",
    "Vue 3D indisponible sans écran (rendu hors écran).": "3D view unavailable without a screen (offscreen rendering).",
    "Caméra du plan": "Shot camera",
    "Comédien": "Actor",
    "Tubes": "Tubes",
    "Barres": "Bars",
    "Panneaux / Briques": "Panels / Bricks",
    "Fresnels": "Fresnels",
    "Spots / COB": "Spots / COB",
    "Open face": "Open face",
    "PAR / Spots": "PAR / Spots",
    "Multi-lampes": "Multi-lamp",
    "Ampoules": "Bulbs",
    "Animaux": "Animals",
    "Décor et architecture": "Set and architecture",
    "Extérieur et nature": "Outdoor and nature",
    "Plateau (caméra, son…)": "Film set (camera, sound…)",
    "Cadres": "Frames",
    "Drapeaux": "Flags",
    "Réflecteurs": "Reflectors",
    "Pieds seuls": "Stands",
    "Cubes": "Apple boxes",
    "Sacs": "Bags",
    # ── Frise de mise en scène du Plan de feu (29/10/2026) ──
    "Automatique (marche, course ou repos)": "Automatic (walk, run or rest)",
    "Lire la mise en scène du plan": "Play the shot's staging",
    "automatique": "automatic",
    # ── Prévisualisation vidéo du Plan de feu → Seedance (30/10/2026) ──
    "▶  Voir": "▶  Watch",
    "Ouvre la prévisualisation du plan": "Opens the shot's previs",
    "Aucune prévisualisation pour ce plan.": "No previs for this shot.",
    "la scène a changé depuis : à refaire": "the scene has changed since: render it again",
    "Préparation de la scène…": "Preparing the scene…",
    "Rendu des images…": "Rendering the frames…",
    "Assemblage de la vidéo…": "Assembling the video…",
    "Prévisualisation prête.": "Previs ready.",
    "La vue 3D ne répond pas (délai dépassé).": "The 3D view does not respond (time-out).",
    # ── Claude chorégraphe du Plan de feu (30/10/2026) ──
    "Mise en scène 3D (Claude chorégraphe)": "3D staging (Claude as choreographer)",
    "Mise en scène par l'IA": "Staging by AI",
    "✦  Mise en scène par l'IA": "✦  Staging by AI",
    "Mettre en scène": "Stage it",
    "L'IA met le plan en scène…": "The AI is staging the shot…",
    "Mise en scène posée sur la frise.": "Staging set on the timeline.",
    "Écarté : ": "Discarded: ",
    "Mise en scène impossible : ": "Staging impossible: ",
    # ── Inspecteur d'ARKLIGHT dans le Plan de feu (30/10/2026) ──
    # ── Vue 3D : keyframes, export, inscription dans le storyboard (30/10/2026) ──
    "＋ Keyframe": "＋ Keyframe",
    "Supprimer la keyframe": "Delete the keyframe",
    "{n} keyframe(s)": "{n} keyframe(s)",
    "fixe (aucune keyframe)": "still (no keyframe)",
    "Ce que fait le personnage à partir de cette keyframe": "What the character does from this keyframe on",
    "Pose une keyframe au temps courant ; déplacez ensuite l'élément dans la vue pour la placer": "Sets a keyframe at the current time; then move the element in the view to place it",
    "Sélectionnez un élément pour poser ses keyframes.": "Select an element to set its keyframes.",
    "Aller à cette keyframe": "Go to this keyframe",
    "Action à partir de cette keyframe": "Action from this keyframe on",
    "Élément dont la frise montre les keyframes": "Element whose keyframes the timeline shows",
    "— Choisir un élément —": "— Choose an element —",
    "Durée du plan au storyboard : la frise et la prévisualisation durent autant. Jusqu'à {n} s": "Shot duration in the storyboard: the timeline and the video last as long. Up to {n} s",
    "🎬  Exporter la vidéo": "🎬  Export the video",
    "▶  Voir la vidéo exportée": "▶  Watch the exported video",
    "Ouvre la vidéo exportée de ce plan": "Opens this shot's exported video",
    "Rend le plan vu par sa caméra, avec la mise en scène de la frise (1280×720, 24 i/s). Studio IA → RENDU & AUDIO → « Prévisualisation de la vue 3D » l'envoie à Seedance comme référence.": "Renders the shot through its camera, with the timeline's staging (1280×720, 24 fps). AI Studio → RENDER & AUDIO → “3D view previs” sends it to Seedance as a reference.",
    "Aucune vidéo exportée pour ce plan.": "No exported video for this shot.",
    "Vidéo exportée le {when}": "Video exported on {when}",
    "Export impossible : {err}": "Export impossible: {err}",
    "Prévisualisation de la vue 3D": "3D view previs",
    "Envoie à Seedance la vidéo exportée du plan (onglet 3D, menu Action) comme vidéo de référence : il en suit la caméra, le cadre et la place des personnages. Ses secondes sont facturées en plus du plan.": "Sends the shot's exported video (3D tab, Action menu) to Seedance as a reference video: it follows its camera, framing and character placement. Its seconds are billed on top of the shot.",
    "Décrivez l'action du plan : l'IA pose les keyframes des personnages sur la frise, que vous ajustez ensuite": "Describe the shot's action: the AI sets the characters' keyframes on the timeline, and you adjust them",
    "Décrivez ce qui se passe pendant le plan : qui entre, d'où, où il va, ce qu'il fait, à quel moment. L'IA pose les keyframes des personnages sur la frise ; vous les ajustez ensuite dans la vue.": "Describe what happens during the shot: who enters, from where, where they go, what they do and when. The AI sets the characters' keyframes on the timeline; you then adjust them in the view.",
    "Revenir aux keyframes d'avant": "Back to the previous keyframes",
    "Keyframes posées : ": "Keyframes set: ",
    "Keyframes d'avant rétablies.": "Previous keyframes restored.",
    "— vus de dessus, posés au sol des scènes de la vue 3D": "— seen from above, laid on the floor of the 3D view's scenes",
    "Monter ou descendre la caméra sur son pied : ici, ou avec la flèche verticale de ses poignées dans la vue": "Raise or lower the camera on its stand: here, or with the vertical arrow of its handles in the view",
    "Inscrire toutes les modifications dans le storyboard": "Write all the changes to the storyboard",
    "Écrit dans le storyboard la mise en scène et la lumière de TOUS les plans qui ont une scène 3D": "Writes the staging and lighting of ALL shots with a 3D scene to the storyboard",
    "TEXTE POUR LE PROMPT": "TEXT FOR THE PROMPT",
    "Inscrire dans le storyboard": "Write to the storyboard",
    "Écrit ce texte dans le prompt de CE plan (mise en scène, caméra, lumière). Pour tous les plans : menu Action.": "Writes this text to THIS shot's prompt (staging, camera, lighting). For all shots: Action menu.",
    "Modifications à inscrire dans le storyboard": "Changes to write to the storyboard",
    "Le storyboard est à jour": "The storyboard is up to date",
    "Inscription impossible : {err}": "Could not write: {err}",
    "{n} plan(s) inscrit(s) dans le storyboard.": "{n} shot(s) written to the storyboard.",
    "{n} plan(s) en échec.": "{n} shot(s) failed.",
    "Cadrer le personnage": "Frame the character",
    "＋ Caméra": "＋ Camera",
    "Ajouter une caméra sur pied ou un travelling": "Add a camera on a stand or a dolly",
    # ── Modifier des clips : synchro seule, acteurs du casting (14/11/2026) ──
    "Synchro labiale seule · garde l'image, cale les lèvres sur le son du clip": "Lip-sync only · keeps the picture, matches the lips to the clip's sound",
    "Acteurs du casting…": "Cast actors…",
    "Portraits envoyés comme photos de référence, de gauche à droite à l'image (4 au plus)": "Portraits sent as reference photos, left to right in the frame (4 at most)",
    "Aucun acteur choisi : l'image de référence sert de photo.": "No actor chosen: the reference image is used as the photo.",
    "Photos des acteurs manquantes": "Actor photos missing",
    "Choisissez les acteurs avec « Acteurs du casting… » (de gauche à droite à l'image), ou une image de référence.": "Choose the actors with “Cast actors…” (left to right in the frame), or a reference image.",
    "synchro labiale": "lip-sync",
    "Acteurs du casting": "Cast actors",
    "Cochez les acteurs DANS L'ORDRE où ils apparaissent à l'image, de gauche à droite (4 au plus). Leurs portraits remplaceront les personnes du clip.": "Tick the actors IN THE ORDER they appear in the frame, left to right (4 at most). Their portraits will replace the people in the clip.",
    "Aucun personnage du casting n'a de portrait.": "No cast character has a portrait.",
    "De gauche à droite : ": "Left to right: ",
    "Durée hors des limites du moteur": "Duration outside the engine's limits",
    "Ces clips ne conviennent pas au moteur choisi ; raccourcissez-les ou choisissez un autre moteur :": "These clips don't suit the chosen engine; shorten them or choose another engine:",
    "Quelle mise en page ?": "Which layout?",
    "Classique : couverture, casting, décors et découpage plan par plan. Ambiance : une page par séquence, les moods en grand et la description de chaque plan, sans fiche technique.": "Classic: cover, cast, sets and the shot-by-shot breakdown. Mood: one page per sequence, the mood images large and each shot's description, without technical sheets.",
    "Classique": "Classic",
    "Ambiance (moods)": "Mood (images)",
}


# ── API publique ───────────────────────────────────────────────────────────────

def tr(key: str) -> str:
    """Retourne la chaîne traduite dans la langue courante (fallback FR)."""
    entry = _T.get(key, {})
    return entry.get(_LANG, entry.get("fr", key))


def translate(text: str) -> str:
    """Traduit une chaîne FR directe dans la langue courante.
    Retourne le texte inchangé si pas de traduction ou si langue = FR.

    Les libellés mentionnant l'assistant IA (« Claude ») sont automatiquement
    rebaptisés au nom de l'assistant actif (Fable 5, Mistral, Ollama…) via
    core.ai_provider.brand — « Analyser avec Claude » → « Analyser avec Mistral »."""
    if not text:
        return text
    out = text if _LANG == "fr" else _FR_TO_EN.get(text, text)
    if "Claude" in out:
        try:
            from core.ai_provider import brand
            out = brand(out)
        except Exception:
            pass
    return out


_EN_TO_FR: dict[str, str] | None = None


def to_source(text: str) -> str:
    """Inverse de translate() : convertit une valeur affichée (EN) vers sa clé FR.

    Sert à récupérer la valeur canonique française à enregistrer quand un widget
    (QComboBox traduit par retranslate_widget) renvoie son texte traduit.
    Retourne le texte inchangé si langue = FR ou si aucune correspondance
    (valeurs libres saisies par l'utilisateur, valeurs déjà françaises, etc.)."""
    global _EN_TO_FR
    if _LANG == "fr" or not text:
        return text
    if _EN_TO_FR is None:
        _EN_TO_FR = {en: fr for fr, en in _FR_TO_EN.items()}
    return _EN_TO_FR.get(text, text)


def get_lang() -> str:
    return _LANG


def set_lang(lang: str) -> None:
    global _LANG
    if lang not in LANGUAGES:
        return
    _LANG = lang
    # Persistance via core.config : écriture ATOMIQUE (l'ancien open("w")
    # direct sur le MÊME config.json pouvait laisser un JSON tronqué), et
    # garde-fou des harnais gratuit — save_config y est neutralisé, donc un
    # test qui change la langue n'écrit plus la vraie config (audit
    # 2026-07-30 : test_cinema.py:3949 le faisait réellement).
    try:
        from core.config import load_config, save_config
        cfg = load_config()
        cfg["ui_language"] = lang
        save_config(cfg)
    except Exception:
        pass


def load_saved_lang() -> None:
    """Appelé au démarrage pour restaurer la langue préférée de l'utilisateur."""
    global _LANG
    try:
        if os.path.isfile(_CFG):
            with open(_CFG, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            lang = cfg.get("ui_language", "fr")
            if lang in LANGUAGES:
                _LANG = lang
    except Exception:
        pass


def retranslate_widget(widget) -> None:
    """Walk the widget tree and translate known French strings.

    Handles: QLabel, QPushButton, QCheckBox, QGroupBox, QTabWidget,
    QComboBox items, QAbstractItemView headers.
    No-op when language is French (source language).
    """
    if _LANG == "fr":
        return
    _retranslate_recursive(widget)


def _retranslate_recursive(widget) -> None:
    """Parcourt récursivement l'arbre de widgets et traduit les textes connus."""
    try:
        from PyQt6.QtWidgets import (
            QLabel, QPushButton, QCheckBox, QRadioButton,
            QGroupBox, QTabWidget, QComboBox, QLineEdit, QTextEdit,
            QTreeWidget, QTableWidget,
        )

        # Window title (QDialog, QMainWindow, QWidget avec titre)
        if hasattr(widget, "windowTitle") and hasattr(widget, "setWindowTitle"):
            t = widget.windowTitle()
            if t:
                nt = translate(t)
                if nt != t:
                    widget.setWindowTitle(nt)

        # QLabel
        if isinstance(widget, QLabel):
            t = widget.text()
            nt = translate(t)
            if nt != t:
                widget.setText(nt)

        # QPushButton / QCheckBox / QRadioButton
        elif isinstance(widget, (QPushButton, QCheckBox, QRadioButton)):
            t = widget.text()
            nt = translate(t)
            if nt != t:
                widget.setText(nt)

        # QGroupBox
        elif isinstance(widget, QGroupBox):
            t = widget.title()
            nt = translate(t)
            if nt != t:
                widget.setTitle(nt)

        # QTabWidget — traduit les noms d'onglets
        elif isinstance(widget, QTabWidget):
            for i in range(widget.count()):
                t = widget.tabText(i)
                nt = translate(t)
                if nt != t:
                    widget.setTabText(i, nt)

        # QComboBox — traduit les items
        elif isinstance(widget, QComboBox):
            for i in range(widget.count()):
                t = widget.itemText(i)
                nt = translate(t)
                if nt != t:
                    widget.setItemText(i, nt)
            pt = widget.placeholderText() if hasattr(widget, "placeholderText") else ""
            if pt:
                npt = translate(pt)
                if npt != pt:
                    widget.setPlaceholderText(npt)

        # QLineEdit — traduit le placeholder
        if isinstance(widget, QLineEdit):
            pt = widget.placeholderText()
            if pt:
                npt = translate(pt)
                if npt != pt:
                    widget.setPlaceholderText(npt)

        # QTextEdit — traduit le placeholder
        if isinstance(widget, QTextEdit):
            pt = widget.placeholderText()
            if pt:
                npt = translate(pt)
                if npt != pt:
                    widget.setPlaceholderText(npt)

        # QTreeWidget / QTableWidget — traduit les headers
        if isinstance(widget, (QTreeWidget, QTableWidget)):
            if hasattr(widget, "horizontalHeaderItem"):
                for i in range(widget.columnCount()):
                    item = widget.horizontalHeaderItem(i)
                    if item:
                        t = item.text()
                        nt = translate(t)
                        if nt != t:
                            item.setText(nt)

        # Tooltip
        tip = widget.toolTip() if hasattr(widget, "toolTip") else ""
        if tip:
            nt = translate(tip)
            if nt != tip:
                widget.setToolTip(nt)

        # Récursion sur les enfants
        for child in widget.children():
            if hasattr(child, "children"):
                _retranslate_recursive(child)

    except Exception:
        pass
