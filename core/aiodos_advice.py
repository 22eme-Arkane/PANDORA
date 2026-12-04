"""core/aiodos_advice.py — Ce que le bandeau du Studio dit quand le moteur choisi passe
par AIODOS, et le geste qu'il propose.

Constat de Matthieu (04/12/2026) : « quand je sélectionne AIODOS dans le Studio IA, j'ai un
message qui me dit que ComfyUI Desktop est installé mais ne tourne pas. Il devrait pointer
vers AIODOS ; si AIODOS n'est pas installé, proposer de l'installer, et ne pas parler de
ComfyUI. » Le bandeau (ui/external_banner) ne connaissait que les modules de
core/externals : pour la clé « comfy », ComfyUI — même quand le Calcul est AIODOS.

Logique pure (aucun widget) : `uses_aiodos(clé)` dit si le moteur passe par AIODOS ;
`advice(clé, état)` rend (texte, geste) ou None quand tout est prêt. Gestes :
  « download » / « update » (page de téléchargement d'AIODOS),
  « launch » (lancer AIODOS), « connect » / « upgrade » (demander l'accès, ou le droit
  qui manque), « open:<page>[:<modèle>] » (ramener AIODOS sur une page).
"""
from __future__ import annotations

#: États d'AIODOS (aiodos_client.status.STATES) regroupés par geste.
_INSTALL = {"not_installed", "not_aiodos"}
_LAUNCH = {"not_running", "gateway_closed", "apps_closed"}
_CONNECT = {"needs_access", "denied", "revoked", "other_account"}


def uses_aiodos(key: str) -> bool:
    """Le moteur passe-t-il par AIODOS ? Ses propres modèles toujours ; les gabarits
    ComfyUI (MiniMax H3, gabarits de génération) quand le Calcul est AIODOS."""
    k = str(key or "")
    if k.startswith("aiodos:"):
        return True
    if k == "comfy" or k.startswith("comfy_gen:"):
        try:
            from core import comfy_aiodos as _ca
            return bool(_ca.enabled())
        except Exception:
            return False
    return False


def advice(key: str, st) -> tuple[str, str] | None:
    """(texte, geste) pour ce moteur et cet état d'AIODOS ; None s'il n'y a rien à dire."""
    from core.i18n import translate as _t
    state = str(getattr(st, "state", "") or "")
    native = str(key or "").startswith("aiodos:")
    if state in _INSTALL:
        return (_t("AIODOS n'est pas installé sur cet ordinateur") + " — "
                + _t("il calcule ces moteurs gratuitement, sur ce PC et tes machines."),
                "download")
    if state in _LAUNCH:
        return (_t("AIODOS est installé mais ne tourne pas."), "launch")
    if state == "too_old":
        return (_t("Cette version d'AIODOS est trop ancienne pour PANDORA : mettez-la à jour."),
                "update")
    if state in _CONNECT:
        return (_t("PANDORA n'a pas encore accès à AIODOS."), "connect")
    if state == "pending":
        return (_t("La demande d'accès de PANDORA attend votre accord dans AIODOS."),
                "open:applications")
    if state != "ready":
        msg = str(getattr(st, "message", "") or state)
        return ("AIODOS : " + msg, "open:applications")
    feats = set(getattr(st, "features", ()) or ())
    scopes = set(getattr(st, "scopes", ()) or ())
    feature, scope = (("engines.native", "engines:native") if native
                      else ("engines.comfyui", "engines:comfyui"))
    if feature not in feats or "jobs" not in feats:
        return (_t("Cette version d'AIODOS ne calcule pas encore ce moteur : mettez-la à jour."),
                "update")
    if scope not in scopes:
        return (_t("PANDORA n'a pas encore le droit d'utiliser ce moteur dans AIODOS."),
                "upgrade")
    if native:
        from core import aiodos_native as _an
        m = _an.describe(key) or {}
        name = m.get("label") or _an.model_id(key)
        if m.get("offline"):
            return None
        if not m.get("license_accepted", True):
            return (_t("La licence de {name} est à accepter dans AIODOS.").format(name=name),
                    f"open:models:{_an.model_id(key)}")
        if not m.get("ready_here", True):
            return (_t("{name} n'est pas encore téléchargé dans AIODOS.").format(name=name),
                    f"open:models:{_an.model_id(key)}")
    return None


def button_text(action: str) -> str:
    from core.i18n import translate as _t
    if action == "download":
        return "⬇  " + _t("Installer AIODOS…")
    if action == "update":
        return "⬇  " + _t("Mettre à jour AIODOS…")
    if action == "launch":
        return "▶  " + _t("Lancer AIODOS")
    if action in ("connect", "upgrade"):
        return _t("Demander l'accès…")
    if action.startswith("open:models"):
        return _t("Ouvrir dans AIODOS")
    return _t("Ouvrir AIODOS")
