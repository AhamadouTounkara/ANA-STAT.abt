"""Maquette autonome de la page SIG — référence de mise en page.

ATTENTION : ce fichier n'est pas importé par l'application. La page réelle se
trouve dans ``SIG/sig.py`` (fonction ``creer_page_sig``) : elle reprend ces
corrections de mise en page tout en conservant l'import Excel/CSV, la
détection automatique du niveau et des colonnes, les exports et les analyses.
Cette maquette sert uniquement à tester la mise en page et la navigation.

Navigation dans la carte :
  - molette de la souris : zoom (centré sur le curseur)
  - clic gauche maintenu + glisser : déplacer la carte
  - simple clic sur une zone : affiche son détail
  - barre d'outils : accueil, précédent, suivant, déplacer, zoom rectangle, enregistrer
"""
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QSplitter,
    QScrollArea, QFrame, QLabel, QComboBox, QCheckBox, QPushButton, QLineEdit,
    QTableWidget, QTableWidgetItem, QHeaderView, QGroupBox, QSizePolicy,
    QAbstractItemView,
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure
from shapely.geometry import Point


# --------------------------------------------------------------------------
# Carte interactive
# --------------------------------------------------------------------------
class CarteCanvas(FigureCanvasQTAgg):
    def __init__(self, on_zone_click=None):
        self.fig = Figure()
        super().__init__(self.fig)
        self.ax = self.fig.add_axes([0, 0, 1, 1])      # la carte remplit tout le canvas
        self.ax.axis("off")
        self.toolbar = None
        self.gdf = None
        self.nom_col = None
        self.on_zone_click = on_zone_click
        self._drag = None
        self._moved = False

        self.setMinimumHeight(300)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.mpl_connect("scroll_event", self._molette)
        self.mpl_connect("button_press_event", self._appui)
        self.mpl_connect("motion_notify_event", self._mouvement)
        self.mpl_connect("button_release_event", self._relache)

    # -- dessin ------------------------------------------------------------
    def dessiner(self, gdf, nom_col, valeurs=None, cmap="RdYlGn_r", afficher_noms=True):
        self.gdf, self.nom_col = gdf, nom_col
        self.ax.clear()
        self.ax.axis("off")
        self.ax.set_aspect("equal")

        if valeurs:  # carte colorée
            gdf = gdf.assign(_v=gdf[nom_col].map(valeurs))
            gdf.plot(column="_v", cmap=cmap, edgecolor="white", linewidth=0.6, ax=self.ax,
                     missing_kwds={"color": "#e5e7eb"})
        else:        # carte vide : on dessine quand même les contours
            gdf.plot(color="#e5e7eb", edgecolor="#9ca3af", linewidth=0.6, ax=self.ax)

        if afficher_noms:
            for _, ligne in gdf.iterrows():
                p = ligne.geometry.representative_point()
                self.ax.annotate(str(ligne[nom_col]), (p.x, p.y), ha="center", fontsize=7)

        self.ax.set_aspect("equal")
        self.fig.subplots_adjust(0, 0, 1, 1)
        if self.toolbar is not None:          # « Accueil » revient à cette vue
            self.toolbar.update()
            self.toolbar.push_current()
        self.draw_idle()

    # -- navigation --------------------------------------------------------
    def _outil_actif(self):
        return self.toolbar is not None and bool(self.toolbar.mode)

    def _molette(self, e):
        if e.inaxes is not self.ax or e.xdata is None:
            return
        f = 0.8 if e.button == "up" else 1.25
        x0, x1 = self.ax.get_xlim()
        y0, y1 = self.ax.get_ylim()
        self.ax.set_xlim(e.xdata - (e.xdata - x0) * f, e.xdata + (x1 - e.xdata) * f)
        self.ax.set_ylim(e.ydata - (e.ydata - y0) * f, e.ydata + (y1 - e.ydata) * f)
        self.draw_idle()

    def _appui(self, e):
        if e.button != 1 or self._outil_actif() or e.inaxes is not self.ax:
            return
        self._moved = False
        self._drag = (e.x, e.y, self.ax.get_xlim(), self.ax.get_ylim())

    def _mouvement(self, e):
        if self._drag is None or e.x is None:
            return
        px, py, (x0, x1), (y0, y1) = self._drag
        if abs(e.x - px) + abs(e.y - py) > 4:
            self._moved = True
        if not self._moved:
            return
        bb = self.ax.bbox
        dx = (e.x - px) * (x1 - x0) / bb.width
        dy = (e.y - py) * (y1 - y0) / bb.height
        self.ax.set_xlim(x0 - dx, x1 - dx)
        self.ax.set_ylim(y0 - dy, y1 - dy)
        self.draw_idle()

    def _relache(self, e):
        a_clique = self._drag is not None and not self._moved
        self._drag = None
        if not a_clique or self.gdf is None or e.xdata is None:
            return
        pt = Point(e.xdata, e.ydata)
        for _, ligne in self.gdf.iterrows():
            if ligne.geometry.contains(pt):
                if self.on_zone_click:
                    self.on_zone_click(str(ligne[self.nom_col]))
                return


# --------------------------------------------------------------------------
# Page SIG
# --------------------------------------------------------------------------
class PageSIG(QWidget):
    def __init__(self):
        super().__init__()
        self.gdf, self.nom_col, self.valeurs = None, None, None

        racine = QHBoxLayout(self)
        racine.setContentsMargins(12, 12, 12, 12)
        racine.setSpacing(12)
        racine.addWidget(self._panneau_gauche())
        racine.addWidget(self._panneau_droit(), 1)

    # ---- panneau gauche (paramètres) ------------------------------------
    def _panneau_gauche(self):
        cadre = QGroupBox("Carte thématique")
        cadre.setFixedWidth(340)
        lay = QVBoxLayout(cadre)

        self.cb_niveau = QComboBox(); self.cb_niveau.addItems(["Régions", "Cercles", "Communes"])
        self.cb_colonne = QComboBox(); self.cb_colonne.addItem("Aucune colonne")
        self.cb_variable = QComboBox(); self.cb_variable.addItem("Aucune (carte vide)")
        self.cb_agreg = QComboBox(); self.cb_agreg.addItems(["Somme", "Moyenne", "Médiane", "Maximum", "Minimum"])
        self.cb_palette = QComboBox()
        self.cb_palette.addItem("Vert → rouge", "RdYlGn_r")
        self.cb_palette.addItem("Bleus", "Blues")
        self.cb_palette.addItem("Jaune → rouge", "YlOrRd")
        for cb in (self.cb_niveau, self.cb_colonne, self.cb_variable, self.cb_agreg, self.cb_palette):
            cb.setMinimumWidth(170)

        form = QFormLayout()
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        form.setHorizontalSpacing(12); form.setVerticalSpacing(10)
        form.addRow("Niveau administratif", self.cb_niveau)
        form.addRow("Colonne géographique", self.cb_colonne)
        form.addRow("Variable à cartographier", self.cb_variable)
        form.addRow("Agrégation", self.cb_agreg)
        form.addRow("Palette", self.cb_palette)

        self.ck_noms = QCheckBox("Afficher les noms"); self.ck_noms.setChecked(True)
        self.ck_gps = QCheckBox("Afficher les points GPS")
        self.ck_noms.toggled.connect(self.generer)

        corps = QWidget()
        cl = QVBoxLayout(corps)
        cl.setContentsMargins(0, 0, 6, 0)
        cl.addLayout(form); cl.addWidget(self.ck_noms); cl.addWidget(self.ck_gps); cl.addStretch(1)

        defil = QScrollArea()
        defil.setWidgetResizable(True)
        defil.setFrameShape(QFrame.Shape.NoFrame)
        defil.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        defil.setWidget(corps)

        self.btn_generer = QPushButton("Générer la carte")
        self.btn_generer.setMinimumHeight(40)
        self.btn_generer.clicked.connect(self.generer)

        lay.addWidget(defil, 1)
        lay.addWidget(self.btn_generer)      # toujours visible, hors de la zone qui défile
        return cadre

    # ---- panneau droit (carte + tableau) --------------------------------
    def _panneau_droit(self):
        boite_carte = QGroupBox("Carte interactive")
        cl = QVBoxLayout(boite_carte)
        self.canvas = CarteCanvas(on_zone_click=self._zone_cliquee)
        self.toolbar = NavigationToolbar2QT(self.canvas, self)
        self.canvas.toolbar = self.toolbar
        self.info = QLabel("Molette : zoom · glisser : déplacer · clic sur une zone : détail")
        self.info.setFixedHeight(28)
        cl.addWidget(self.toolbar)
        cl.addWidget(self.canvas, 1)          # la carte prend toute la place libre
        cl.addWidget(self.info)               # le message est SOUS la carte

        boite_table = QGroupBox("Tableau des valeurs")
        tl = QVBoxLayout(boite_table)
        haut = QHBoxLayout()
        self.recherche = QLineEdit(); self.recherche.setPlaceholderText("Rechercher une zone…")
        self.recherche.textChanged.connect(self._filtrer)
        self.compteur = QLabel("")
        haut.addWidget(self.recherche, 1); haut.addWidget(self.compteur)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Nom", "Valeur", "Rang"])
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setDefaultSectionSize(30)
        h = self.table.horizontalHeader()
        h.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        h.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        h.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setMinimumHeight(150)
        tl.addLayout(haut); tl.addWidget(self.table)

        sep = QSplitter(Qt.Orientation.Vertical)   # on peut agrandir la carte ou le tableau
        sep.addWidget(boite_carte); sep.addWidget(boite_table)
        sep.setStretchFactor(0, 3); sep.setStretchFactor(1, 1)
        sep.setChildrenCollapsible(False)
        return sep

    # ---- données ---------------------------------------------------------
    def charger(self, gdf, nom_col, valeurs=None):
        """gdf : GeoDataFrame des zones ; nom_col : colonne du nom ; valeurs : dict {nom: valeur}"""
        self.gdf, self.nom_col, self.valeurs = gdf, nom_col, valeurs
        self.generer()

    def generer(self, *_):
        if self.gdf is None:
            return
        self.canvas.dessiner(self.gdf, self.nom_col, self.valeurs,
                             cmap=self.cb_palette.currentData(),
                             afficher_noms=self.ck_noms.isChecked())
        self._remplir_table()

    def _remplir_table(self):
        noms = list(self.gdf[self.nom_col])
        val = self.valeurs or {}
        rang = {n: i + 1 for i, n in enumerate(sorted(val, key=val.get, reverse=True))}
        self.table.setRowCount(len(noms))
        for i, n in enumerate(noms):
            self.table.setItem(i, 0, QTableWidgetItem(str(n)))
            self.table.setItem(i, 1, QTableWidgetItem("" if n not in val else f"{val[n]:,.0f}"))
            self.table.setItem(i, 2, QTableWidgetItem(str(rang.get(n, ""))))
        self.compteur.setText(f"{len(noms)} zones · {len(val)} renseignées · {len(noms) - len(val)} sans donnée")

    def _filtrer(self, texte):
        t = texte.lower()
        for i in range(self.table.rowCount()):
            self.table.setRowHidden(i, t not in self.table.item(i, 0).text().lower())

    def _zone_cliquee(self, nom):
        v = (self.valeurs or {}).get(nom)
        self.info.setText(f"{nom} : {'pas de donnée' if v is None else f'{v:,.0f}'}")
        for i in range(self.table.rowCount()):
            if self.table.item(i, 0).text() == nom:
                self.table.selectRow(i)
                self.table.scrollToItem(self.table.item(i, 0))


# --------------------------------------------------------------------------
# Test rapide : python page_sig.py
# --------------------------------------------------------------------------
if __name__ == "__main__":
    import geopandas as gpd
    from shapely.geometry import box

    app = QApplication(sys.argv)
    zones = gpd.GeoDataFrame(
        {"nom": ["Kayes", "Koulikoro", "Sikasso", "Ségou", "Mopti", "Tombouctou"]},
        geometry=[box(0, 2, 2, 4), box(2, 2, 4, 4), box(2, 0, 4, 2),
                  box(4, 2, 6, 4), box(4, 0, 6, 2), box(0, 4, 6, 6)],
    )
    page = PageSIG()
    page.resize(1300, 760)
    page.charger(zones, "nom", {"Kayes": 120, "Koulikoro": 340, "Sikasso": 560, "Ségou": 410})
    page.show()
    sys.exit(app.exec())
