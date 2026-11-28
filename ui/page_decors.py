import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QGridLayout, QLineEdit, QFrame, QMessageBox, QComboBox,
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QImageReader, QPixmap
from ui.styles import CP
from ui.icons import load_icon
from ui.widgets import HelpBlock
import core.decors as decors_api
from ui.element_io_buttons import make_save_open_buttons, toolbar_separator
from core.decors import CATEGORIES
from core.i18n import translate, to_source
from ui.dialog_decor import DecorDialog


def _load_card_pixmap(path: str, width: int, height: int) -> QPixmap:
    """Decode une image directement a la taille utile pour une carte.

    Les anciens projets n'ont pas forcement les apercus crees pendant la
    generation. QImageReader evite alors de charger l'original pleine
    resolution en memoire et conserve un affichage silencieux dans PANDORA.
    """
    if not path or not os.path.isfile(path):
        return QPixmap()
    # Cache au format d'affichage (audit de lenteur 2026-07-31) : le décodage
    # réduit ci-dessous était déjà bon, mais il était REFAIT à chaque
    # construction de carte — 38 lectures de fichiers à chaque ouverture de
    # l'onglet Décors, soit ~845 ms. La clé porte la date du fichier : une
    # image régénérée se recharge d'elle-même.
    from ui.thumb_cache import card_pixmap, ensure_cache_size
    ensure_cache_size()
    _cached = card_pixmap(path, width, height)
    if _cached is not None:
        return _cached
    reader = QImageReader(path)
    reader.setAutoTransform(True)
    source_size = reader.size()
    if source_size.isValid() and source_size.width() and source_size.height():
        scale = max(width / source_size.width(), height / source_size.height())
        reader.setScaledSize(QSize(
            max(width, round(source_size.width() * scale)),
            max(height, round(source_size.height() * scale)),
        ))
    image = reader.read()
    if image.isNull():
        return QPixmap()
    pix = QPixmap.fromImage(image).scaled(
        width, height,
        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
        Qt.TransformationMode.SmoothTransformation,
    )
    return pix.copy(
        max(0, (pix.width() - width) // 2),
        max(0, (pix.height() - height) // 2),
        width, height,
    )


# ── Carte décor ───────────────────────────────────────────────────────────────

class DecorCard(QWidget):
    edit_requested   = pyqtSignal(dict)
    delete_requested = pyqtSignal(str)
    selected         = pyqtSignal(dict)   # clic sur la carte → fiche latérale

    _W     = 162
    _H_IMG = 160
    _H_INFO = 72

    def __init__(self, data: dict):
        super().__init__()
        self._data = data
        self.setFixedSize(self._W, self._H_IMG + self._H_INFO)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        # Image
        self._thumb = QLabel()
        self._thumb.setFixedSize(self._W, self._H_IMG)
        self._thumb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._thumb.setStyleSheet(
            f"background:{CP['bg3']};border-radius:10px 10px 0 0;"
            f"color:{CP['text_dim']};font-size:36px;"
        )
        # Les aperçus sont préparés dans le worker de génération. La page n'a donc
        # plus à décoder en rafale toutes les images pleine résolution à son ouverture.
        img = data.get("thumbnail_path", "")
        if not (img and os.path.isfile(img)):
            img = data.get("image_path", "")
        if img and os.path.isfile(img):
            self._thumb.setPixmap(_load_card_pixmap(img, self._W, self._H_IMG))
        else:
            self._thumb.setText("◻")
        lay.addWidget(self._thumb)

        # Category badge
        cat = data.get("category", "")
        cat_w = 0
        if cat:
            cat_w = min(self._W - 16, len(cat) * 7 + 14)
            badge = QLabel(cat, self._thumb)
            badge.setGeometry(8, 8, cat_w, 20)
            badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            badge.setStyleSheet(
                f"color:#07080f;background:{CP['green']};border-radius:4px;"
                f"font-size:9px;font-weight:700;letter-spacing:0.5px;"
            )

        # Badge de FACE (rouge) — pour les vues d'une pièce (7 vues) : indique
        # clairement de quelle face il s'agit (Avant/Arrière/Gauche/Droite/Sol/
        # Plafond/Ensemble), à côté de la catégorie.
        rv = data.get("room_view", "")
        if rv:
            _red = CP.get("red", "#ff4f6a")
            fx = 8 + (cat_w + 5 if cat_w else 0)
            fb = QLabel(rv.upper(), self._thumb)
            fb.setGeometry(fx, 8, min(self._W - fx - 8, len(rv) * 7 + 14), 20)
            fb.setAlignment(Qt.AlignmentFlag.AlignCenter)
            fb.setStyleSheet(
                f"color:#ffffff;background:{_red};border-radius:4px;"
                f"font-size:9px;font-weight:800;letter-spacing:0.5px;"
            )

        # Overlay hover
        self._overlay = QWidget(self._thumb)
        self._overlay.setGeometry(0, 0, self._W, self._H_IMG)
        self._overlay.setStyleSheet("background:rgba(7,8,15,0.72);border-radius:10px 10px 0 0;")
        self._overlay.hide()

        ov = QHBoxLayout(self._overlay)
        ov.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ov.setSpacing(10)

        def _ov_btn(text, color):
            b = QPushButton(text)
            b.setFixedHeight(32)
            b.setStyleSheet(
                f"QPushButton{{background:transparent;color:{color};"
                f"border:1.5px solid {color};border-radius:6px;"
                f"font-size:11px;font-weight:700;padding:0 10px;}}"
                f"QPushButton:hover{{background:{color};color:#07080f;}}"
            )
            return b

        btn_edit = _ov_btn("Éditer", CP["accent"])
        btn_del  = _ov_btn("Supprimer", CP["red"])
        btn_edit.clicked.connect(lambda: self.edit_requested.emit(self._data))
        btn_del.clicked.connect(lambda: self.delete_requested.emit(self._data["id"]))
        ov.addWidget(btn_edit)
        ov.addWidget(btn_del)

        # Info strip
        info = QWidget()
        info.setFixedHeight(self._H_INFO)
        info.setStyleSheet(
            f"background:{CP['bg2']};border-radius:0 0 10px 10px;"
            f"border:1px solid {CP['border']};border-top:none;"
        )
        il = QVBoxLayout(info)
        il.setContentsMargins(10, 8, 10, 8)
        il.setSpacing(2)

        n_lbl = QLabel(data.get("name", "—"))
        n_lbl.setStyleSheet(
            f"color:{CP['text_primary']};font-size:12px;font-weight:700;"
            f"background:transparent;border:none;"
        )
        il.addWidget(n_lbl)

        cat_lbl = QLabel(cat)
        cat_lbl.setStyleSheet(
            f"color:{CP['green']};font-size:9px;font-weight:700;"
            f"background:transparent;border:none;"
        )
        il.addWidget(cat_lbl)

        n_shots = len(data.get("assigned_shots", []))
        c_lbl = QLabel(f"{n_shots} plan{'s' if n_shots != 1 else ''}" if n_shots else "Non assigné")
        c_lbl.setWordWrap(False)
        c_lbl.setStyleSheet(
            f"color:{CP['text_dim']};font-size:9px;background:transparent;border:none;"
        )
        il.addWidget(c_lbl)
        lay.addWidget(info)

    def enterEvent(self, e): self._overlay.show()
    def leaveEvent(self, e): self._overlay.hide()

    def mousePressEvent(self, e):
        # Clic sur la carte (hors boutons de l'overlay) → sélection dans la fiche.
        if e.button() == Qt.MouseButton.LeftButton:
            self.selected.emit(self._data)
            e.accept()
            return
        super().mousePressEvent(e)


# ── Page principale Décors ────────────────────────────────────────────────────

class PageDecors(QWidget):

    def __init__(self):
        super().__init__()
        self.setStyleSheet(f"background:{CP['bg0']};")
        self._all_items: list[dict] = []
        self._collapsed: dict[str, bool] = {}   # état replié des bandeaux par pièce
        self._selected_id: str = ""
        from ui.grid_flow import ColumnsWatcher
        self._cols_watch = ColumnsWatcher()

        # Fiche latérale droite repliable (poignée FICHE) — demande 2026-07-23.
        from ui.element_side_panel import attach_side_panel
        _content = QWidget()
        _content.setStyleSheet("background:transparent;")
        root = QVBoxLayout(_content)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self._side_panel = attach_side_panel(
            self, _content, "Sélectionnez un décor", "◻")

        # Bandeau titre retiré (demande Matthieu 2026-07-22).

        # Separateur haut retire (2026-07-23) : la barre d'outils est la 1re rangee,
        # sa ligne basse tombe pile sur celles des en-tetes GUIDE / IA (40 px).

        root.addWidget(self._build_toolbar())

        _hw = QWidget()
        _hw.setStyleSheet("background:transparent;")
        _hl = QVBoxLayout(_hw)
        _hl.setContentsMargins(32, 8, 32, 4)
        _hl.setSpacing(0)
        _hl.addWidget(HelpBlock("Décors — Lieux de tournage", [
            "▸ Répertoriez tous les lieux de tournage avec description, ambiance et contraintes techniques.",
            "▸ Ajoutez des images de référence (photo de repérage, moodboard) pour chaque décor.",
            "▸ Catégorisez par type (intérieur, extérieur, studio…) pour filtrer rapidement.",
            "▸ Les décors sont assignables aux plans du storyboard pour un suivi de production précis.",
            "▸ La liste des décors peut être générée automatiquement depuis le scénario (page Scénario → Claude IA).",
        ], CP))
        root.addWidget(_hw)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea{background:transparent;border:none;}")

        self._grid_container = QWidget()
        self._grid_container.setStyleSheet("background:transparent;")
        # Pile verticale de sections : décors libres (grille simple) + un bandeau
        # dépliable par pièce (room_group) regroupant ses 7 vues.
        self._sections_lay = QVBoxLayout(self._grid_container)
        self._sections_lay.setSpacing(14)
        self._sections_lay.setAlignment(Qt.AlignmentFlag.AlignTop)
        self._sections_lay.setContentsMargins(32, 18, 32, 28)

        scroll.setWidget(self._grid_container)
        self._scroll = scroll
        # la grille suit la largeur RÉELLE de la zone (FICHE ouverte ou non, 29/10/2026)
        from ui.grid_flow import watch_viewport
        watch_viewport(scroll, self)
        root.addWidget(scroll, 1)

        # État vide CENTRÉ dans la fenêtre + « Générer depuis le scénario »
        # (demande Matthieu 2026-07-23) — remplace le label en haut à gauche.
        from ui.element_side_panel import make_empty_state, open_generate_from_scenario
        self._empty_state = make_empty_state(
            "Aucun décor pour ce projet.",
            on_generate=lambda: open_generate_from_scenario(self, "decor"))
        self._empty_state.setVisible(False)
        root.addWidget(self._empty_state, 1)

        # ── Séparation + « Plan des décors » (synchro Mise en scène / Plan de feu) ──
        fp_sep = QFrame()
        fp_sep.setFixedHeight(1)
        fp_sep.setStyleSheet(f"background:{CP['border']};")
        root.addWidget(fp_sep)
        root.addWidget(self._build_floor_plans_section())

        self._fp_worker = None
        self.refresh()

    def _build_topbar(self):
        bar = QWidget()
        bar.setFixedHeight(60)
        bar.setStyleSheet(f"background:{CP['bg1']};")
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(32, 0, 32, 0)
        lay.setSpacing(10)

        _ico = QLabel()
        _ico.setFixedSize(28, 28)
        _ico.setAlignment(Qt.AlignmentFlag.AlignCenter)
        _ico.setStyleSheet("background:transparent;")
        _ico_pix = load_icon("decors.png", 28)
        if not _ico_pix.isNull():
            _ico.setPixmap(_ico_pix)
        lay.addWidget(_ico)

        title = QLabel("Décors")
        title.setStyleSheet(
            f"color:{CP['text_primary']};font-size:22px;font-weight:700;background:transparent;"
        )
        lay.addWidget(title)
        lay.addStretch()
        return bar

    def _build_toolbar(self):
        bar = QWidget()
        # 40 px + ligne basse : premiere rangee alignee sur les en-tetes GUIDE/IA (2026-07-23).
        bar.setFixedHeight(40)
        bar.setStyleSheet(f"background:{CP['bg0']};border-bottom:1px solid {CP['border']};")
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(32, 0, 32, 0)
        lay.setSpacing(12)

        # Filtre catégorie RETIRÉ de l'affichage (demande Matthieu 2026-07-22) ;
        # le combo reste vivant car _apply_filter lit sa valeur.
        self._cat_filter = QComboBox(bar)
        self._cat_filter.addItems(["Toutes"] + CATEGORIES)
        self._cat_filter.setFixedHeight(36)
        self._cat_filter.setFixedWidth(160)
        self._cat_filter.setStyleSheet(
            f"QComboBox{{background:{CP['bg2']};border:1px solid {CP['border']};"
            f"border-radius:6px;color:{CP['text_primary']};font-size:12px;padding:0 10px;}}"
            f"QComboBox::drop-down{{border:none;width:20px;}}"
            f"QComboBox QAbstractItemView{{background:{CP['bg3']};border:1px solid {CP['border_bright']};"
            f"color:{CP['text_primary']};selection-background-color:{CP['accent_dim']};}}"
        )
        self._cat_filter.currentTextChanged.connect(lambda _: self._apply_filter())
        self._cat_filter.hide()

        self._search = QLineEdit()
        self._search.setPlaceholderText("🔍  Rechercher un décor…")
        self._search.setFixedHeight(36)
        self._search.setStyleSheet(
            f"QLineEdit{{background:{CP['bg2']};border:1px solid {CP['border']};"
            f"border-radius:18px;color:{CP['text_primary']};font-size:12px;padding:0 16px;}}"
            f"QLineEdit:focus{{border-color:{CP['accent_dim']};}}"
        )
        self._search.textChanged.connect(self._apply_filter)
        # Barre de recherche RETIRÉE de l'affichage (2026-07-22) ; widget vivant.
        self._search.setParent(bar)
        self._search.hide()

        self._btn_save_file, self._btn_open_file = make_save_open_buttons(
            self, kind="decors",
            list_fn=decors_api.list_decors,
            save_fn=decors_api.save_decor,
            delete_fn=decors_api.delete_decor,
            refresh_fn=self.refresh)

        btn_new = QPushButton("✦  Créer un décor")
        btn_new.setFixedHeight(36)
        btn_new.setStyleSheet(
            f"QPushButton{{background:{CP['accent']};color:#07080f;"
            f"border:none;border-radius:8px;font-size:12px;font-weight:700;padding:0 18px;}}"
            f"QPushButton:hover{{background:#6eded6;}}"
            f"QPushButton:pressed{{background:{CP['accent_dim']};color:#fff;}}"
        )
        btn_new.clicked.connect(self._on_new)

        _red = CP.get("red", "#ff4f6a")
        btn_del_all = QPushButton("✕  Tout supprimer")
        btn_del_all.setFixedHeight(36)
        btn_del_all.setStyleSheet(
            f"QPushButton{{background:transparent;color:{_red};"
            f"border:1.5px solid {_red};border-radius:8px;"
            f"font-size:11px;font-weight:700;padding:0 14px;}}"
            f"QPushButton:hover{{background:rgba(255,79,106,0.10);}}"
            f"QPushButton:pressed{{background:rgba(255,79,106,0.20);}}"
        )
        btn_del_all.clicked.connect(self._on_delete_all)

        # ── Bouton « Action » (2026-07-22, même principe que le Storyboard) :
        # Sauvegarder, Ouvrir, Créer un décor, Tout supprimer (rouge).
        from ui.widgets import make_actions_menu_button
        from ui.element_sheets_export import make_export_button   # 19/11/2026
        self._btn_actions = make_actions_menu_button(
            bar, [self._btn_save_file, self._btn_open_file, btn_new,
                  make_export_button(self, "decors")],
            red_entry=btn_del_all)
        lay.addWidget(self._btn_actions)
        lay.addStretch(1)
        return bar

    # ── Plan des décors (vue de dessus, partagée avec Mise en scène / Plan de feu) ──

    def _build_floor_plans_section(self):
        wrap = QWidget()
        # Hauteur LIBRE : la bande se replie (voir le bouton ci-dessous), une
        # hauteur fixe l'aurait laissée occuper 168 px même une fois refermée.
        wrap.setStyleSheet(f"background:{CP['bg0']};")
        v = QVBoxLayout(wrap)
        v.setContentsMargins(32, 8, 32, 10)
        v.setSpacing(4)

        head = QHBoxLayout()
        # Émoticône plutôt que le carroyage ▦, et la bande devient DÉPLIABLE
        # comme les autres sections de la page (demande Matthieu 2026-07-31) :
        # une carte dit mieux « vu de dessus » qu'un symbole de trame.
        self._fp_toggle = QPushButton()
        self._fp_toggle.setCheckable(True)
        # Repliée par défaut (Matthieu 29/10/2026) : on ne consulte les plans que
        # par moments ; le bouton « Générer les plans manquants » reste visible.
        self._fp_toggle.setChecked(False)
        self._fp_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self._fp_toggle.setFlat(True)
        self._fp_toggle.setStyleSheet(
            f"QPushButton{{background:transparent;border:none;text-align:left;"
            f"color:{CP['text_secondary']};font-size:12px;font-weight:700;"
            f"letter-spacing:1px;padding:0;}}"
            f"QPushButton:hover{{color:{CP['text_primary']};}}")
        self._fp_title = "🗺  " + translate("Plan des décors")
        head.addWidget(self._fp_toggle)
        sub = QLabel(translate("— vus de dessus, posés au sol des scènes de la vue 3D"))
        sub.setStyleSheet(f"color:{CP['text_dim']};font-size:9px;background:transparent;")
        head.addWidget(sub)
        head.addStretch()
        self._fp_btn = QPushButton("✦  " + translate("Générer les plans manquants"))
        self._fp_btn.setFixedHeight(28)
        self._fp_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._fp_btn.setStyleSheet(
            f"QPushButton{{background:transparent;color:{CP['accent']};"
            f"border:1px solid {CP['accent_dim']};border-radius:6px;"
            f"font-size:10px;font-weight:700;padding:0 12px;}}"
            f"QPushButton:hover{{background:rgba(78,205,196,0.10);}}"
            f"QPushButton:disabled{{color:{CP['text_dim']};border-color:{CP['border']};}}")
        self._fp_btn.clicked.connect(self._on_gen_missing_plans)
        head.addWidget(self._fp_btn)
        v.addLayout(head)

        hs = QScrollArea()
        hs.setWidgetResizable(True)
        hs.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        hs.setStyleSheet("QScrollArea{background:transparent;border:none;}")
        inner = QWidget()
        inner.setStyleSheet("background:transparent;")
        self._fp_row = QHBoxLayout(inner)
        self._fp_row.setContentsMargins(0, 4, 0, 0)
        self._fp_row.setSpacing(12)
        self._fp_row.addStretch()
        hs.setWidget(inner)
        hs.setFixedHeight(120)
        v.addWidget(hs, 1)

        # Repli : la bande des plans mange 168 px en permanence alors qu'on ne
        # la consulte que par moments. Le sous-titre et le bouton de génération
        # restent visibles une fois repliée — on doit pouvoir lancer les plans
        # manquants sans tout rouvrir.
        self._fp_body = hs

        def _sync_fp(*_a):
            _open = self._fp_toggle.isChecked()
            self._fp_body.setVisible(_open)
            self._fp_toggle.setText(("▼  " if _open else "▶  ") + self._fp_title)
        self._fp_toggle.toggled.connect(_sync_fp)
        _sync_fp()
        return wrap

    def _fp_card(self, decor: dict, display_name: str | None = None):
        disp = display_name or decor.get("name", "—")
        card = QWidget()
        card.setFixedSize(132, 104)
        cv = QVBoxLayout(card)
        cv.setContentsMargins(0, 0, 0, 0)
        cv.setSpacing(0)
        thumb = QLabel()
        thumb.setFixedSize(132, 78)
        thumb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        fp_full = decor.get("floor_plan", "")
        fp = decor.get("floor_plan_thumbnail", "")
        if not (fp and os.path.isfile(fp)):
            fp = fp_full
        has = bool(fp_full and os.path.isfile(fp_full))
        thumb.setStyleSheet(
            f"background:{CP['bg3']};border:1px solid {CP['border']};"
            f"border-radius:8px 8px 0 0;color:{CP['text_dim']};font-size:11px;")
        if has:
            thumb.setPixmap(_load_card_pixmap(fp, 132, 78))
            # Clic → aperçu en grand + options (variation / import).
            thumb.setCursor(Qt.CursorShape.PointingHandCursor)
            thumb.setToolTip(translate("Cliquer pour agrandir et modifier le plan"))

            def _click(e, _d=decor):
                if e.button() == Qt.MouseButton.LeftButton:
                    self._open_plan_preview(_d)
            thumb.mousePressEvent = _click
        else:
            thumb.setText("▦\n" + translate("à générer"))
            # Clic → générer directement le plan d'architecte de CE décor.
            thumb.setCursor(Qt.CursorShape.PointingHandCursor)
            thumb.setToolTip(translate("Cliquer pour générer le plan d'architecte (vu de dessus)"))

            def _click_gen(e, _d=decor, _t=thumb):
                if e.button() == Qt.MouseButton.LeftButton:
                    self._on_gen_single_plan(_d, _t)
            thumb.mousePressEvent = _click_gen
        cv.addWidget(thumb)
        name = QLabel(disp)
        name.setFixedHeight(26)
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name.setStyleSheet(
            f"color:{CP['text_primary'] if has else CP['text_dim']};font-size:9px;"
            f"background:{CP['bg2']};border:1px solid {CP['border']};border-top:none;"
            f"border-radius:0 0 8px 8px;")
        cv.addWidget(name)
        card.setToolTip(disp)
        return card

    def _open_plan_preview(self, decor: dict):
        """Aperçu du plan d'architecte + OPTIONS : créer une variation (calée sur le
        plan d'ensemble) ou importer une image (ex. retouche Photoshop). Tout
        changement est resynchronisé : la Mise en scène et le Plan de feu lisent
        `decor.floor_plan` en direct → ils utilisent le nouveau plan."""
        path = decor.get("floor_plan", "")
        name = decor.get("room_group") or decor.get("name", "")
        if not (path and os.path.isfile(path)):
            return
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
        from PyQt6.QtGui import QGuiApplication
        dlg = QDialog(self)
        dlg.setWindowTitle((f"{translate('Plan du décor')} — {name}") if name else translate("Plan du décor"))
        dlg.setStyleSheet(f"background:{CP['bg1']};")
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(10)
        lbl = QLabel()
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        scr = QGuiApplication.primaryScreen().availableGeometry()
        maxw, maxh = int(scr.width() * 0.78), int(scr.height() * 0.72)
        pix = QPixmap(path)
        if pix.width() > maxw or pix.height() > maxh:
            pix = pix.scaled(maxw, maxh, Qt.AspectRatioMode.KeepAspectRatio,
                             Qt.TransformationMode.SmoothTransformation)
        lbl.setPixmap(pix)
        lay.addWidget(lbl)

        def _action_btn(text, accent=False):
            b = QPushButton(text)
            b.setFixedHeight(34)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            if accent:
                b.setStyleSheet(
                    f"QPushButton{{background:{CP['accent']};color:#07080f;border:none;"
                    f"border-radius:8px;font-size:11px;font-weight:700;padding:0 16px;}}"
                    f"QPushButton:hover{{background:#6eded6;}}")
            else:
                b.setStyleSheet(
                    f"QPushButton{{background:transparent;color:{CP['text_secondary']};"
                    f"border:1px solid {CP['border']};border-radius:8px;font-size:11px;padding:0 16px;}}"
                    f"QPushButton:hover{{color:{CP['text_primary']};border-color:{CP['accent']};}}")
            return b

        row = QHBoxLayout()
        row.setSpacing(10)
        btn_var = _action_btn("🎲  " + translate("Créer une variation (calée sur l'ensemble)"), accent=True)
        btn_var.clicked.connect(lambda: (dlg.accept(), self._on_plan_variation(decor)))
        btn_imp = _action_btn("📂  " + translate("Importer une image"))
        btn_imp.clicked.connect(lambda: (dlg.accept(), self._on_plan_import(decor)))
        btn_close = _action_btn(translate("Fermer"))
        btn_close.clicked.connect(dlg.accept)
        row.addWidget(btn_var)
        row.addWidget(btn_imp)
        row.addStretch()
        row.addWidget(btn_close)
        lay.addLayout(row)
        dlg.exec()

    def _apply_floor_plan_by_id(self, decor_id: str, path: str):
        """Affecte le plan au décor ET à tous ses frères de pièce (room_group), puis
        rafraîchit. La Mise en scène / le Plan de feu lisent ce plan en direct."""
        if not (decor_id and path and os.path.isfile(path)):
            return
        target = next((d for d in self._all_items if d.get("id") == decor_id), None)
        group = (target or {}).get("room_group", "") if target else ""
        ids = ([d.get("id") for d in self._all_items
                if d.get("room_group", "") == group and d.get("id")]
               if group else [decor_id])
        for did in ids:
            try:
                decors_api.set_floor_plan(did, path)
            except Exception:
                pass
        self.refresh()

    def _on_plan_import(self, decor: dict):
        """Importer une image comme plan d'architecte (ex. retouche Photoshop)."""
        from PyQt6.QtWidgets import QFileDialog
        p, _ = QFileDialog.getOpenFileName(
            self, translate("Importer un plan d'architecte"), "",
            "Images (*.png *.jpg *.jpeg *.webp)")
        if not p:
            return
        dst = p
        try:
            import time as _t
            import shutil as _sh
            from core.staging import images_dir
            dst = os.path.join(images_dir(),
                               f"floorplan_import_{int(_t.time())}{os.path.splitext(p)[1].lower()}")
            _sh.copy2(p, dst)
        except Exception:
            dst = p
        self._apply_floor_plan_by_id(decor.get("id", ""), dst)

    def _on_plan_variation(self, decor: dict):
        """Créer une variation du plan, calée sur le plan d'ensemble (image du décor)."""
        from core.config import load_config
        if self._fp_worker is not None and self._fp_worker.isRunning():
            return
        if getattr(self, "_fp_var_worker", None) and self._fp_var_worker.isRunning():
            return
        if not load_config().get("api_key", "").strip():
            QMessageBox.information(
                self, translate("Variation du plan"),
                translate("Configure ta clé fal.ai dans Paramètres pour générer une variation."))
            return
        from api.nano_banana import GenerateFloorPlanVariationWorker
        from core.worker import abandon_thread
        prev = getattr(self, "_fp_var_worker", None)
        if prev is not None:
            abandon_thread(prev)
        self._fp_var_worker = GenerateFloorPlanVariationWorker(
            decor.get("id", ""), decor.get("image_path", ""),
            decor.get("prompt") or decor.get("name", ""))
        self._fp_var_worker.done.connect(self._on_plan_variation_done)
        self._fp_var_worker.start()
        if hasattr(self, "_fp_btn"):
            self._fp_btn.setEnabled(False)
            self._fp_btn.setText("✦  " + translate("Variation du plan…"))

    def _on_plan_variation_done(self, decor_id: str, path: str):
        from core.worker import abandon_thread
        w = getattr(self, "_fp_var_worker", None)
        if w is not None:
            abandon_thread(w)
            self._fp_var_worker = None
        if path and os.path.isfile(path):
            self._apply_floor_plan_by_id(decor_id, path)
        else:
            QMessageBox.warning(
                self, translate("Variation du plan"),
                translate("La variation n'a pas pu être générée (clé fal.ai ? réseau ?)."))
            self._refresh_floor_plans()

    def _fp_representatives(self) -> list[dict]:
        """Un plan par PIÈCE (room_group) + chaque décor libre — les 7 vues d'une
        pièce partagent le même plan vu de dessus, on n'en affiche donc qu'un."""
        seen, out = set(), []
        for d in self._all_items:
            g = d.get("room_group", "") or ""
            key = ("g:" + g) if g else ("d:" + d.get("id", ""))
            if key in seen:
                continue
            seen.add(key)
            out.append(d)
        return out

    def _refresh_floor_plans(self):
        if not hasattr(self, "_fp_row"):
            return
        while self._fp_row.count() > 1:   # garde le stretch final
            it = self._fp_row.takeAt(0)
            w = it.widget()
            if w is not None:
                # setParent(None) AVANT deleteLater : sinon la carte, retirée
                # du layout mais toujours enfant de la page jusqu'au prochain
                # tour de boucle, flotte en (0,0) par-dessus le reste.
                w.setParent(None)
                w.deleteLater()
        reps = self._fp_representatives()
        for d in reps:
            disp = d.get("room_group") or d.get("name", "—")
            self._fp_row.insertWidget(self._fp_row.count() - 1, self._fp_card(d, disp))
        missing = sum(1 for d in reps
                      if not (d.get("floor_plan") and os.path.isfile(d["floor_plan"])))
        if hasattr(self, "_fp_btn"):
            self._fp_btn.setEnabled(missing > 0 and (self._fp_worker is None
                                                     or not self._fp_worker.isRunning()))
            self._fp_btn.setText("✦  " + translate("Générer les plans manquants")
                                 + (f" ({missing})" if missing else ""))

    def _on_gen_missing_plans(self):
        decors = [d for d in self._fp_representatives()
                  if not (d.get("floor_plan") and os.path.isfile(d["floor_plan"]))]
        jobs = [{"id": d["id"], "prompt": d.get("prompt") or d.get("name", ""),
                 "name": d.get("name", "plan")} for d in decors if d.get("id")]
        self._start_fp_jobs(jobs, single=False)

    def _on_gen_single_plan(self, decor: dict, thumb=None):
        """Clic sur une vignette « à générer » : génère directement le plan
        d'architecte (vu de dessus) de CE décor, sans passer par le lot."""
        from core.config import load_config
        if not load_config().get("api_key", "").strip():
            QMessageBox.information(
                self, translate("Plan du décor"),
                translate("Configure ta clé fal.ai dans Paramètres pour générer le plan."))
            return
        if not decor.get("id"):
            return
        job = {"id": decor["id"], "prompt": decor.get("prompt") or decor.get("name", ""),
               "name": decor.get("name", "plan")}
        if self._start_fp_jobs([job], single=True) and thumb is not None:
            thumb.setText("▦\n" + translate("génération…"))

    def _start_fp_jobs(self, jobs: list, single: bool) -> bool:
        """Plomberie commune lot / clic direct. True si le worker a démarré."""
        if self._fp_worker is not None and self._fp_worker.isRunning():
            return False
        if getattr(self, "_fp_var_worker", None) and self._fp_var_worker.isRunning():
            return False
        if not jobs:
            return False
        from api.nano_banana import GenerateFloorPlansWorker
        from core.worker import abandon_thread
        if self._fp_worker is not None:
            abandon_thread(self._fp_worker)
        self._fp_single = single
        self._fp_worker = GenerateFloorPlansWorker(jobs)
        self._fp_worker.plan_done.connect(self._on_fp_plan_done)
        self._fp_worker.finished.connect(self._on_fp_plans_finished)
        self._fp_btn.setEnabled(False)
        self._fp_btn.setText(translate("Génération…"))
        self._fp_worker.start()
        return True

    def _on_fp_plan_done(self, decor_id: str, path: str):
        if path:
            try:
                decors_api.set_floor_plan(decor_id, path)
            except Exception:
                pass

    def _on_fp_plans_finished(self, n: int):
        single = getattr(self, "_fp_single", False)
        self._fp_single = False
        self.refresh()
        # Clic direct sur UNE vignette : un échec silencieux laisserait croire
        # que rien ne s'est passé — même retour que la variation de plan.
        if single and n == 0:
            QMessageBox.warning(
                self, translate("Plan du décor"),
                translate("Le plan n'a pas pu être généré (clé fal.ai ? réseau ?)."))

    def refresh(self):
        self._all_items = decors_api.list_decors()
        self._apply_filter()
        self._refresh_floor_plans()

    def _apply_filter(self):
        cat = self._cat_filter.currentText()
        q   = self._search.text().lower()
        items = self._all_items
        if cat != translate("Toutes"):
            items = [d for d in items if d.get("category") == to_source(cat)]
        if q:
            items = [d for d in items if q in d.get("name", "").lower()]
        self._render(items)

    def _render(self, items: list[dict]):
        # Vide les sections existantes.
        while self._sections_lay.count():
            w = self._sections_lay.takeAt(0)
            if w.widget():
                w.widget().deleteLater()

        if not items:
            if not self._all_items:
                # Aucun décor du tout → bloc centré + bouton « Générer depuis le
                # scénario » à la place de la grille (demande 2026-07-23).
                self._scroll.setVisible(False)
                self._empty_state.setVisible(True)
                return
            # Filtre sans résultat → message simple dans la grille.
            empty = QLabel(translate("Aucun décor ne correspond au filtre."))
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet(
                f"color:{CP['text_dim']};font-size:13px;background:transparent;border:none;"
            )
            self._sections_lay.addWidget(empty)
            return
        self._empty_state.setVisible(False)
        self._scroll.setVisible(True)

        # Chaque pièce (room_group) dans son bandeau dépliable. Les décors LIBRES
        # (sans pièce) étaient posés en grille nue, sans en-tête : ils flottaient
        # au-dessus des sections sans qu'on sache ce qu'ils étaient. Ils ont
        # désormais leur propre section, « Vue d'ensemble des décors » (demande
        # Matthieu 2026-07-31), placée en tête.
        _libres, _pieces = [], []
        for group, group_items in decors_api.group_by_room(items):
            (_pieces if group else _libres).append((group, group_items))
        if _libres:
            from ui.collapsible import CollapsibleSection
            _tous = [it for _g, _its in _libres for it in _its]
            _exp = self._collapsed.get("__ensemble__", False)
            _sec = CollapsibleSection(
                f"{translate('🖼  Vue d\'ensemble des décors')}   ·   {len(_tous)}",
                expanded=not _exp)
            _sec.add_widget(self._cards_grid(_tous))
            _sec.header_button().toggled.connect(
                lambda ok: self._collapsed.__setitem__("__ensemble__", not bool(ok)))
            self._sections_lay.addWidget(_sec)
        for group, group_items in _pieces:
            self._sections_lay.addWidget(self._group_section(group, group_items))
        self._sections_lay.addStretch(1)

    def _make_card(self, item: dict) -> DecorCard:
        card = DecorCard(item)
        card.edit_requested.connect(self._on_edit)
        card.delete_requested.connect(self._on_delete)
        card.selected.connect(self._on_card_selected)
        return card

    def _on_card_selected(self, item: dict):
        from ui.element_side_panel import storyboard_stats
        self._selected_id = item.get("id", "")
        _sub = item.get("category", "")
        if item.get("room_view"):
            _sub = (_sub + "  ·  " if _sub else "") + item["room_view"]
        self._side_panel.show_item(
            name=item.get("name", ""),
            subtitle=_sub,
            description=item.get("prompt") or item.get("description", ""),
            stats=storyboard_stats("decor", item),
            image_path=item.get("image_path", ""),
        )

    def _grid_columns(self) -> int:
        """Colonnes qui tiennent VRAIMENT dans la zone d'affichage.

        Décors était resté à 6 colonnes en dur et sautait la ligne alors qu'il
        restait un tiers d'écran libre (« Dojo — Crèche de Noël », 7 vues : la
        septième tombait seule). Un nombre fixe, quel qu'il soit, rognait à
        l'inverse les vignettes dès que le panneau FICHE s'ouvrait."""
        from ui.grid_flow import columns_for
        _vp = self._scroll.viewport().width() if hasattr(self, "_scroll") else 0
        return columns_for(max(0, _vp - 64))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        try:
            if self._cols_watch.changed(self._grid_columns()) and self._all_items:
                self._render(self._all_items)
        except Exception:
            pass

    def _cards_grid(self, items: list[dict], cols: int | None = None) -> QWidget:
        if cols is None:
            cols = self._grid_columns()
        wrap = QWidget()
        wrap.setStyleSheet("background:transparent;")
        g = QGridLayout(wrap)
        g.setSpacing(18)
        g.setContentsMargins(0, 0, 0, 0)
        g.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        for i, item in enumerate(items):
            g.addWidget(self._make_card(item), i // cols, i % cols)
        return wrap

    def _group_section(self, title: str, items: list[dict]) -> QWidget:
        """Bandeau dépliable d'une pièce : en-tête « ▼ <pièce> · N vue(s) » qui
        replie/déplie la grille de ses décors. L'état est mémorisé entre rafraîchis."""
        sec = QWidget()
        sec.setStyleSheet("background:transparent;")
        v = QVBoxLayout(sec)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(8)

        collapsed = self._collapsed.get(title, False)
        n = len(items)

        def _label(open_: bool) -> str:
            return ("▼  " if open_ else "▶  ") + f"{title}   ·   {n} vue(s)"

        head = QPushButton(_label(not collapsed))
        head.setCursor(Qt.CursorShape.PointingHandCursor)
        head.setFixedHeight(34)
        # Bordure uniforme : le liseré d'accent de 3 px à gauche se lisait comme
        # une parenthèse ouvrante collée au titre (constat Matthieu 2026-07-31).
        head.setStyleSheet(
            f"QPushButton{{text-align:left;background:{CP['bg2']};color:{CP['text_primary']};"
            f"border:1px solid {CP['border']};"
            f"border-radius:8px;font-size:12px;font-weight:700;padding:0 14px;}}"
            f"QPushButton:hover{{background:{CP['bg3']};}}")

        # Variations de TOUTE la pièce (toutes les vues du groupe), prompt éditable.
        _acc2 = CP.get("accent2", "#7c6bff")
        btn_var = QPushButton("🎲  " + translate("Variations"))
        btn_var.setFixedHeight(34)
        btn_var.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_var.setToolTip(translate(
            "Créer des variations de TOUTE la pièce (toutes les vues), avec un prompt éditable"))
        btn_var.setStyleSheet(
            f"QPushButton{{background:transparent;color:{_acc2};"
            f"border:1px solid {_acc2};border-radius:8px;font-size:11px;font-weight:700;padding:0 12px;}}"
            f"QPushButton:hover{{background:rgba(124,107,255,0.12);}}")
        btn_var.clicked.connect(
            lambda _=False, t=title, it=list(items): self._on_room_variations(t, it))

        head_row = QHBoxLayout()
        head_row.setSpacing(8)
        head_row.setContentsMargins(0, 0, 0, 0)
        head_row.addWidget(head, 1)
        head_row.addWidget(btn_var)
        v.addLayout(head_row)

        body = self._cards_grid(items)
        # IMPORTANT : rattacher le conteneur a la page AVANT de le rendre visible.
        # Un QWidget parentless qui recoit setVisible(True) devient une fenetre Qt
        # autonome (titre "python") pendant quelques millisecondes.
        v.addWidget(body)
        body.setVisible(not collapsed)

        def _toggle(_=False):
            new_collapsed = not self._collapsed.get(title, False)
            self._collapsed[title] = new_collapsed
            body.setVisible(not new_collapsed)
            head.setText(_label(not new_collapsed))
        head.clicked.connect(_toggle)
        return sec

    def _on_room_variations(self, room_group: str, items: list):
        """Ouvre la fenêtre de variations de la pièce (régénère toutes ses vues
        avec un prompt éditable). Choisir la pièce = tout le groupe d'un coup."""
        from ui.dialog_room_variations import RoomVariationsDialog
        dlg = RoomVariationsDialog(self, room_group, items)
        dlg.created.connect(self.refresh)
        dlg.exec()
        if getattr(dlg, "_created", False):
            self.refresh()

    def _on_delete_all(self):
        if not self._all_items:
            return
        from PyQt6.QtWidgets import QMessageBox
        r = QMessageBox.question(
            self, "Supprimer tous les décors",
            f"Supprimer les {len(self._all_items)} décor(s) ?\nCette action est irréversible.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if r != QMessageBox.StandardButton.Yes:
            return
        for item in list(self._all_items):
            decors_api.delete_decor(item["id"])
        self.refresh()

    def _on_new(self):
        dlg = DecorDialog(self)
        accepted = dlg.exec() == DecorDialog.DialogCode.Accepted
        # Les « 7 vues → 7 décors » persistent même si la fiche est juste fermée.
        if accepted or getattr(dlg, "_decors_created", False):
            self.refresh()

    def _on_edit(self, item: dict):
        dlg = DecorDialog(self, item=item)
        accepted = dlg.exec() == DecorDialog.DialogCode.Accepted
        if accepted or getattr(dlg, "_decors_created", False):
            self.refresh()

    def _on_delete(self, decor_id: str):
        decor = decors_api.get_decor(decor_id)
        name = decor.get("name", "ce décor") if decor else "ce décor"
        reply = QMessageBox.question(
            self, "Supprimer",
            f"Supprimer {name} ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            decors_api.delete_decor(decor_id)
            self.refresh()
