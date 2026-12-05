"""Tableau de bord principal d'ANA-STAT.abt.

L'accueil présente les 12 rubriques sous forme de tuiles. Un clic ouvre la
rubrique en plein écran ; le bouton « Accueil » de l'en-tête ramène à la grille.
Les fonctions Aide et Module IA restent accessibles depuis le menu de
l'engrenage, sans ajouter de tuile supplémentaire.
"""

import os

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QDialogButtonBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenu,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from Design.composants import creer_pied_de_page
from Design.couleurs import MODE_PAR_DEFAUT
from Design.theme import appliquer_theme
from donnees import detecter_domaine, importer_depuis_sql, importer_donnees
from interface import creer_onglet_donnees, creer_onglet_statistiques
from statistiques import calculer_statistiques

VERSION_LOGICIEL = "ANA-STAT.abt v1.0"

# (rubrique, sous-titre, icône) — l'ordre est celui de la grille 2 colonnes.
TUILLES = [
    ("Démographie", "Population", "👥"),
    ("Santé", "Indicateurs", "🩺"),
    ("Éducation", "Scolarisation", "🎓"),
    ("Économie", "Production", "📈"),
    ("Agriculture", "Récoltes", "🌾"),
    ("Commerce", "Échanges", "🛒"),
    ("Transport", "Flux", "🚚"),
    ("Prix", "Inflation", "🏷️"),
    ("Environnement", "Climat", "🌦️"),
    ("Emploi et Social", "Marché du travail", "💼"),
    ("Sécurité", "Accès", "🛡️"),
    ("Administration", "Paramètres", "⚙️"),
]

# Sous-titres affichés dans l'en-tête des rubriques qui ne sont pas des tuiles.
SOUS_TITRES = {nom: sous_titre for nom, sous_titre, _ in TUILLES}
SOUS_TITRES["Aide"] = "Documentation et assistance"
SOUS_TITRES["Module IA"] = "Assistant et analyses guidées"

def _libelle_role(role):
    """Transforme le rôle technique en libellé lisible pour la barre supérieure."""
    role = (role or "").strip()
    if role.lower() in ("admin", "administrateur"):
        return "Administrateur"
    if not role:
        return "Utilisateur"
    return role[:1].upper() + role[1:]


def ouvrir_parametres_apparence(parent=None):
    """Ouvre la petite boîte de dialogue de choix du thème clair ou sombre."""
    application = QApplication.instance()
    mode_actuel = application.property("mode_theme") or MODE_PAR_DEFAUT

    dialogue = QDialog(parent)
    dialogue.setWindowTitle("Paramètres — Apparence")
    dialogue.setMinimumWidth(340)

    layout = QVBoxLayout(dialogue)
    layout.setContentsMargins(20, 18, 20, 16)
    layout.setSpacing(10)

    titre = QLabel("Apparence")
    titre.setObjectName("titreSection")
    layout.addWidget(titre)

    description = QLabel("Choisis le thème du logiciel.")
    description.setObjectName("texteSecondaire")
    layout.addWidget(description)

    bouton_clair = QRadioButton("Mode clair")
    bouton_sombre = QRadioButton("Mode sombre")
    if mode_actuel == "sombre":
        bouton_sombre.setChecked(True)
    else:
        bouton_clair.setChecked(True)
    layout.addWidget(bouton_clair)
    layout.addWidget(bouton_sombre)
    layout.addSpacing(8)

    boutons = QDialogButtonBox(
        QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
    )
    boutons.accepted.connect(dialogue.accept)
    boutons.rejected.connect(dialogue.reject)
    layout.addWidget(boutons)

    if dialogue.exec() == QDialog.DialogCode.Accepted:
        mode = "sombre" if bouton_sombre.isChecked() else "clair"
        appliquer_theme(application, mode)


# ---------- BARRE SUPÉRIEURE ----------

def creer_barre_superieure(nom_utilisateur, role, ouvrir_rubrique=None, parent=None):
    """Crée la barre supérieure : logo AS, nom, engrenage et rôle de l'utilisateur."""
    barre = QFrame()
    barre.setObjectName("barreSuperieure")
    barre.setFixedHeight(62)

    layout = QHBoxLayout(barre)
    layout.setContentsMargins(20, 0, 20, 0)
    layout.setSpacing(12)

    logo = QLabel("AS")
    logo.setObjectName("logoAS")
    logo.setFixedSize(40, 40)
    logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
    logo.setToolTip(VERSION_LOGICIEL)

    titre = QLabel("ANA-STAT.abt")
    titre.setObjectName("titreApplication")

    bouton_parametres = QToolButton()
    bouton_parametres.setObjectName("boutonParametres")
    bouton_parametres.setText("⚙")
    bouton_parametres.setToolTip("Paramètres et accès rapides")
    bouton_parametres.setCursor(Qt.CursorShape.PointingHandCursor)
    bouton_parametres.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)

    menu = bouton_parametres.menu()
    if menu is None:
        menu = QMenu(bouton_parametres)
        bouton_parametres.setMenu(menu)

    action_apparence = menu.addAction("Apparence…")
    action_apparence.triggered.connect(
        lambda: ouvrir_parametres_apparence(parent)
    )
    menu.addSeparator()

    action_aide = menu.addAction("Aide")
    if ouvrir_rubrique is not None:
        action_aide.triggered.connect(lambda: ouvrir_rubrique("Aide"))

    action_ia = menu.addAction("Module IA")
    if ouvrir_rubrique is not None:
        action_ia.triggered.connect(lambda: ouvrir_rubrique("Module IA"))

    label_profil = QLabel(_libelle_role(role))
    label_profil.setObjectName("nomUtilisateur")
    label_profil.setToolTip(nom_utilisateur or "")

    layout.addWidget(logo)
    layout.addWidget(titre)
    layout.addStretch()
    layout.addWidget(bouton_parametres)
    layout.addWidget(label_profil)

    barre.setLayout(layout)
    return barre


# ---------- ACCUEIL : GRILLE DE 12 TUILES ----------

def creer_tuile(nom, sous_titre, icone, ouvrir_rubrique):
    """Crée une grande tuile cliquable avec icône, nom et sous-titre."""
    tuile = QPushButton()
    tuile.setObjectName("tuileAccueil")
    tuile.setCursor(Qt.CursorShape.PointingHandCursor)
    tuile.setMinimumHeight(78)
    tuile.setSizePolicy(
        QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
    )
    tuile.setAccessibleName(f"{nom} — {sous_titre}")

    layout = QHBoxLayout(tuile)
    layout.setContentsMargins(18, 12, 18, 12)
    layout.setSpacing(16)

    carte_icone = QFrame()
    carte_icone.setObjectName("carteIcone")
    carte_icone.setFixedSize(52, 52)
    carte_icone.setAttribute(
        Qt.WidgetAttribute.WA_TransparentForMouseEvents, True
    )
    layout_icone = QVBoxLayout(carte_icone)
    layout_icone.setContentsMargins(0, 0, 0, 0)
    label_icone = QLabel(icone)
    label_icone.setObjectName("iconeTuile")
    label_icone.setAlignment(Qt.AlignmentFlag.AlignCenter)
    label_icone.setAttribute(
        Qt.WidgetAttribute.WA_TransparentForMouseEvents, True
    )
    layout_icone.addWidget(label_icone)

    textes = QVBoxLayout()
    textes.setSpacing(2)
    label_nom = QLabel(nom)
    label_nom.setObjectName("nomTuile")
    label_nom.setAttribute(
        Qt.WidgetAttribute.WA_TransparentForMouseEvents, True
    )
    label_sous_titre = QLabel(sous_titre)
    label_sous_titre.setObjectName("sousTitreTuile")
    label_sous_titre.setAttribute(
        Qt.WidgetAttribute.WA_TransparentForMouseEvents, True
    )
    textes.addWidget(label_nom)
    textes.addWidget(label_sous_titre)

    fleche = QLabel("›")
    fleche.setObjectName("flecheTuile")
    fleche.setFixedWidth(18)
    fleche.setAlignment(Qt.AlignmentFlag.AlignCenter)
    fleche.setAttribute(
        Qt.WidgetAttribute.WA_TransparentForMouseEvents, True
    )

    layout.addWidget(carte_icone)
    layout.addLayout(textes)
    layout.addStretch()
    layout.addWidget(fleche)

    tuile.clicked.connect(lambda checked=False, n=nom: ouvrir_rubrique(n))
    return tuile


def creer_page_accueil(ouvrir_rubrique):
    """Crée l'accueil : une grille de 12 tuiles sur 2 colonnes et 6 lignes."""
    contenu = QWidget()
    contenu.setObjectName("pageAccueil")

    layout = QVBoxLayout(contenu)
    layout.setContentsMargins(26, 24, 26, 24)
    layout.setSpacing(0)

    grille = QGridLayout()
    grille.setHorizontalSpacing(16)
    grille.setVerticalSpacing(14)
    for index, (nom, sous_titre, icone) in enumerate(TUILLES):
        grille.addWidget(
            creer_tuile(nom, sous_titre, icone, ouvrir_rubrique),
            index // 2,
            index % 2,
        )
    grille.setColumnStretch(0, 1)
    grille.setColumnStretch(1, 1)
    for ligne in range(6):
        grille.setRowStretch(ligne, 1)
    layout.addLayout(grille)

    zone = QScrollArea()
    zone.setObjectName("zoneTuiles")
    zone.setWidgetResizable(True)
    zone.setFrameShape(QFrame.Shape.NoFrame)
    zone.setHorizontalScrollBarPolicy(
        Qt.ScrollBarPolicy.ScrollBarAlwaysOff
    )
    zone.setWidget(contenu)
    return zone


# ---------- RUBRIQUE PLEIN ÉCRAN ----------

class PileSouple(QStackedWidget):
    """Pile qui n'impose pas la taille de ses pages à la fenêtre principale.

    Sans cela, la page la plus haute des modules fixerait la hauteur minimale
    de la fenêtre, même lorsque l'accueil est affiché.
    """

    def minimumSizeHint(self):
        return QSize(0, 0)


def creer_vue_rubrique():
    """Crée le conteneur plein écran d'une rubrique, avec son en-tête et son retour."""
    vue = QWidget()
    vue.setObjectName("vueRubrique")

    layout = QVBoxLayout(vue)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(0)

    entete = QFrame()
    entete.setObjectName("enteteRubrique")
    entete.setFixedHeight(50)
    layout_entete = QHBoxLayout(entete)
    layout_entete.setContentsMargins(18, 0, 22, 0)
    layout_entete.setSpacing(10)

    bouton_retour = QPushButton("←  Accueil")
    bouton_retour.setObjectName("boutonRetour")
    bouton_retour.setCursor(Qt.CursorShape.PointingHandCursor)
    bouton_retour.setToolTip("Revenir à la grille des rubriques")

    titre = QLabel()
    titre.setObjectName("titreRubrique")
    separateur = QLabel("·")
    separateur.setObjectName("separateurRubrique")
    sous_titre = QLabel()
    sous_titre.setObjectName("sousTitreRubrique")

    layout_entete.addWidget(bouton_retour)
    layout_entete.addWidget(titre)
    layout_entete.addWidget(separateur)
    layout_entete.addWidget(sous_titre)
    layout_entete.addStretch()

    pile = PileSouple()
    pile.setObjectName("pileRubriques")

    conteneur = QWidget()
    conteneur.setObjectName("conteneurRubrique")
    layout_contenu = QVBoxLayout(conteneur)
    layout_contenu.setContentsMargins(14, 14, 14, 12)
    layout_contenu.addWidget(pile)

    layout.addWidget(entete)
    layout.addWidget(conteneur, 1)
    return vue, pile, titre, sous_titre, bouton_retour


# ---------- FENÊTRE TABLEAU DE BORD ----------

def creer_fenetre_tableau_de_bord(nom_utilisateur, role, mode_test=False):
    """Assemble la barre supérieure, l'accueil en tuiles, les rubriques et le pied de page."""
    fenetre = QMainWindow()
    if mode_test:
        fenetre.setWindowTitle(
            f"ANA-STAT.abt — MODE TEST SANS CONNEXION — Tableau de bord ({nom_utilisateur})"
        )
    else:
        fenetre.setWindowTitle(
            f"ANA-STAT.abt - Tableau de bord ({nom_utilisateur})"
        )
    fenetre.setGeometry(80, 80, 1220, 800)
    fenetre.setMinimumSize(900, 600)

    chemin_logo = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "Assets", "logo.png"
    )
    if os.path.exists(chemin_logo):
        fenetre.setWindowIcon(QIcon(chemin_logo))

    # Imports paresseux des modules sectoriels (accélère le démarrage).
    from Administration.administration import creer_page_administration
    from Agriculture.agriculture import creer_page_agriculture
    from Aide.aide import creer_page_aide
    from Commerce.commerce import creer_page_commerce
    from Demographie.demographie import creer_page_demographie
    from Economie.economie import creer_page_economie
    from Education.education import creer_page_education
    from Emploi_social.emploi_social import creer_page_emploi_social
    from Environnement.environnement import creer_page_environnement
    from Prix.prix import creer_page_prix
    from Sante.sante import creer_page_sante
    from Securite.securite_module import creer_page_securite
    from Transport.transport import creer_page_transport

    widget_central = QWidget()
    layout_principal = QVBoxLayout()
    layout_principal.setContentsMargins(0, 0, 0, 0)
    layout_principal.setSpacing(0)

    # ---- Données partagées par les modules ----

    donnees_actuelles = {"valeur": None, "domaine": None}

    def obtenir_donnees_actuelles_brut():
        return donnees_actuelles["valeur"]

    def definir_donnees_actuelles_brut(nouvelles_donnees):
        donnees_actuelles["valeur"] = nouvelles_donnees
        donnees_actuelles["domaine"] = (
            detecter_domaine(nouvelles_donnees)
            if nouvelles_donnees is not None
            else None
        )

    onglet_donnees, bouton_importer, label_statut, tableau = creer_onglet_donnees(
        obtenir_donnees_actuelles_brut, definir_donnees_actuelles_brut
    )
    onglet_stats, bouton_stats, conteneur_stats = creer_onglet_statistiques()

    def gerer_import():
        resultat = importer_donnees(label_statut, tableau)
        donnees_actuelles["valeur"] = resultat
        donnees_actuelles["domaine"] = detecter_domaine(resultat)

    def gerer_import_sql():
        resultat = importer_depuis_sql(label_statut, tableau)
        if resultat is not None:
            donnees_actuelles["valeur"] = resultat
            donnees_actuelles["domaine"] = detecter_domaine(resultat)

    def gerer_stats():
        calculer_statistiques(donnees_actuelles["valeur"], conteneur_stats)

    bouton_importer.clicked.connect(gerer_import)
    bouton_stats.clicked.connect(gerer_stats)

    def obtenir_donnees_actuelles():
        return donnees_actuelles["valeur"]

    def obtenir_domaine_actuel():
        return donnees_actuelles["domaine"]

    # ---- Création des pages (une seule fois, réutilisées à chaque ouverture) ----

    page_demographie = creer_page_demographie(
        obtenir_donnees_actuelles, obtenir_domaine_actuel, gerer_import, gerer_import_sql
    )
    page_sante = creer_page_sante(
        obtenir_donnees_actuelles, obtenir_domaine_actuel, gerer_import, gerer_import_sql
    )
    page_education = creer_page_education(
        obtenir_donnees_actuelles, obtenir_domaine_actuel, gerer_import, gerer_import_sql
    )
    page_economie = creer_page_economie(
        obtenir_donnees_actuelles, obtenir_domaine_actuel, gerer_import, gerer_import_sql
    )
    page_agriculture = creer_page_agriculture(
        obtenir_donnees_actuelles, obtenir_domaine_actuel, gerer_import, gerer_import_sql
    )
    page_environnement = creer_page_environnement(
        obtenir_donnees_actuelles, obtenir_domaine_actuel, gerer_import, gerer_import_sql
    )
    page_commerce = creer_page_commerce(
        obtenir_donnees_actuelles, obtenir_domaine_actuel, gerer_import, gerer_import_sql
    )
    page_transport = creer_page_transport(
        obtenir_donnees_actuelles, obtenir_domaine_actuel, gerer_import, gerer_import_sql
    )
    page_prix = creer_page_prix(
        obtenir_donnees_actuelles, obtenir_domaine_actuel, gerer_import, gerer_import_sql
    )
    page_emploi_social = creer_page_emploi_social(
        obtenir_donnees_actuelles, obtenir_domaine_actuel, gerer_import, gerer_import_sql
    )
    page_securite = creer_page_securite(
        obtenir_donnees_actuelles, obtenir_domaine_actuel, gerer_import, gerer_import_sql
    )
    page_administration = creer_page_administration(nom_utilisateur, role)
    page_aide = creer_page_aide()

    pages_disponibles = {
        "Démographie": page_demographie,
        "Santé": page_sante,
        "Éducation": page_education,
        "Économie": page_economie,
        "Agriculture": page_agriculture,
        "Commerce": page_commerce,
        "Transport": page_transport,
        "Prix": page_prix,
        "Environnement": page_environnement,
        "Emploi et Social": page_emploi_social,
        "Sécurité": page_securite,
        "Administration": page_administration,
        "Aide": page_aide,
    }

    # ---- Navigation : accueil <-> rubrique plein écran ----

    pile_principale = QStackedWidget()
    pile_principale.setObjectName("pilePrincipale")

    vue_rubrique, pile_rubriques, titre_rubrique, sous_titre_rubrique, bouton_retour = (
        creer_vue_rubrique()
    )

    def ouvrir_rubrique(nom_section):
        """Affiche la rubrique demandée en plein écran."""
        page = pages_disponibles.get(nom_section)
        if page is None:
            return
        pile_rubriques.setCurrentWidget(page)
        titre_rubrique.setText(nom_section)
        sous_titre_rubrique.setText(SOUS_TITRES.get(nom_section, ""))
        pile_principale.setCurrentWidget(vue_rubrique)
        bouton_retour.setFocus()

    # Le Module IA a besoin de la navigation pour rediriger vers les domaines.
    from IA.module_ia import creer_page_module_ia

    page_ia = creer_page_module_ia(
        obtenir_donnees_actuelles, obtenir_domaine_actuel, ouvrir_rubrique
    )
    pages_disponibles["Module IA"] = page_ia

    for page in pages_disponibles.values():
        pile_rubriques.addWidget(page)

    page_accueil = creer_page_accueil(ouvrir_rubrique)

    def revenir_accueil():
        pile_principale.setCurrentWidget(page_accueil)
        page_accueil.setFocus()

    bouton_retour.clicked.connect(revenir_accueil)

    pile_principale.addWidget(page_accueil)
    pile_principale.addWidget(vue_rubrique)
    pile_principale.setCurrentWidget(page_accueil)

    # ---- Assemblage ----

    barre_superieure = creer_barre_superieure(
        nom_utilisateur, role, ouvrir_rubrique, parent=fenetre
    )
    pied_de_page = creer_pied_de_page(VERSION_LOGICIEL, mode_test=mode_test)

    layout_principal.addWidget(barre_superieure)
    layout_principal.addWidget(pile_principale, 1)
    layout_principal.addWidget(pied_de_page)

    widget_central.setLayout(layout_principal)
    fenetre.setCentralWidget(widget_central)

    return fenetre
