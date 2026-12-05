"""Génération et application de la feuille de style Qt (QSS) d'ANA-STAT.abt."""

from .couleurs import (
    COULEURS_CLAIR,
    COULEURS_SOMBRE,
    MODE_PAR_DEFAUT,
    POLICE,
    RAYON_COINS,
    obtenir_couleur_statut,
    obtenir_palette,
)


def generer_feuille_style(mode=MODE_PAR_DEFAUT):
    """Génère la feuille de style Qt (QSS) complète pour le mode demandé ('clair' ou 'sombre')."""
    c = obtenir_palette(mode)

    return f"""
    /* ---- Base ---- */
    QWidget {{
        background-color: {c['fond']};
        color: {c['texte']};
        font-family: "{POLICE}";
        font-size: 10.5pt;
    }}

    QMainWindow {{
        background-color: {c['fond']};
    }}

    QLabel {{
        background: transparent;
    }}
    QCheckBox {{
        background: transparent;
    }}

    /* ---- Titres de section ---- */
    QLabel#titreSection {{
        font-weight: bold;
        font-size: 13px;
    }}
    QLabel#texteSecondaire {{
        background: transparent;
        color: {c['texte_secondaire']};
    }}

    /* ---- Boutons ---- */
    QPushButton {{
        background-color: {c['bleu_action']};
        color: white;
        border: none;
        border-radius: {RAYON_COINS};
        padding: 6px 14px;
    }}
    QPushButton:hover {{
        background-color: {c['bleu_action_survol']};
    }}
    QPushButton:disabled {{
        background-color: {c['bordure']};
        color: {c['texte_secondaire']};
    }}

    /* ---- Barre supérieure ---- */
    QFrame#barreSuperieure {{
        background-color: {c['fond_widget']};
        border: none;
        border-bottom: 1px solid {c['bordure']};
        border-radius: 0;
    }}
    QLabel#logoAS {{
        background-color: {c['bleu_action']};
        color: white;
        border-radius: 10px;
        font-size: 15px;
        font-weight: bold;
    }}
    QLabel#titreApplication {{
        background: transparent;
        color: {c['texte']};
        font-size: 15px;
        font-weight: bold;
    }}
    QLabel#nomUtilisateur {{
        background: transparent;
        color: {c['texte']};
        font-weight: bold;
        padding-left: 4px;
    }}
    QToolButton#boutonParametres {{
        background: transparent;
        border: none;
        border-radius: 8px;
        padding: 4px 8px;
        color: {c['texte_secondaire']};
        font-family: "Segoe UI Symbol";
        font-size: 19px;
    }}
    QToolButton#boutonParametres:hover {{
        background-color: {c['fond']};
        color: {c['bleu_action']};
    }}
    QToolButton#boutonParametres::menu-indicator {{
        image: none;
        width: 0px;
    }}

    /* ---- Accueil : grille de tuiles ---- */
    QScrollArea#zoneTuiles {{
        background: transparent;
        border: none;
    }}
    QWidget#pageAccueil {{
        background-color: {c['fond']};
    }}
    QPushButton#tuileAccueil {{
        background-color: {c['fond_widget']};
        color: {c['texte']};
        border: 1px solid {c['bordure']};
        border-radius: 12px;
        padding: 0px;
        text-align: left;
    }}
    QPushButton#tuileAccueil:hover {{
        background-color: {c['fond_survol']};
        border: 1px solid {c['bleu_action']};
    }}
    QPushButton#tuileAccueil:pressed {{
        background-color: {c['bleu_clair']};
    }}
    QPushButton#tuileAccueil:focus {{
        border: 1px solid {c['bleu_action']};
    }}
    QFrame#carteIcone {{
        background-color: {c['bleu_clair']};
        border: none;
        border-radius: 12px;
    }}
    QLabel#iconeTuile {{
        background: transparent;
        font-size: 23px;
    }}
    QLabel#nomTuile {{
        background: transparent;
        color: {c['texte']};
        font-size: 13px;
        font-weight: bold;
    }}
    QLabel#sousTitreTuile {{
        background: transparent;
        color: {c['texte_secondaire']};
        font-size: 10px;
    }}
    QLabel#flecheTuile {{
        background: transparent;
        color: {c['texte_secondaire']};
        font-size: 20px;
    }}

    /* ---- Rubrique plein écran ---- */
    QWidget#vueRubrique, QWidget#conteneurRubrique {{
        background-color: {c['fond']};
    }}
    QFrame#enteteRubrique {{
        background-color: {c['fond_widget']};
        border: none;
        border-bottom: 1px solid {c['bordure']};
        border-radius: 0;
    }}
    QPushButton#boutonRetour {{
        background: transparent;
        color: {c['bleu_action']};
        border: none;
        border-radius: 6px;
        padding: 6px 10px;
        font-weight: bold;
    }}
    QPushButton#boutonRetour:hover {{
        background-color: {c['bleu_clair']};
    }}
    QLabel#titreRubrique {{
        background: transparent;
        color: {c['texte']};
        font-size: 15px;
        font-weight: bold;
    }}
    QLabel#sousTitreRubrique {{
        background: transparent;
        color: {c['texte_secondaire']};
        font-size: 10.5px;
    }}
    QLabel#separateurRubrique {{
        background: transparent;
        color: {c['texte_secondaire']};
        font-size: 14px;
        padding: 0 2px;
    }}

    /* ---- Pied de page ---- */
    QFrame#piedDePage {{
        background-color: {c['fond_widget']};
        border: none;
        border-top: 1px solid {c['bordure']};
        border-radius: 0;
    }}
    QLabel#piedVersion, QLabel#piedMode {{
        background: transparent;
        color: {c['texte_secondaire']};
        font-size: 9px;
    }}

    /* ---- Menus contextuels ---- */
    QMenu {{
        background-color: {c['fond_widget']};
        border: 1px solid {c['bordure']};
        border-radius: 8px;
        padding: 4px;
    }}
    QMenu::item {{
        padding: 7px 26px 7px 12px;
        border-radius: 5px;
    }}
    QMenu::item:selected {{
        background-color: {c['bleu_clair']};
        color: {c['texte']};
    }}
    QMenu::separator {{
        height: 1px;
        background-color: {c['bordure']};
        margin: 4px 8px;
    }}

    /* ---- Onglets ---- */
    QTabWidget::pane {{
        border: 1px solid {c['bordure']};
        border-radius: {RAYON_COINS};
        background-color: {c['fond_widget']};
        top: -1px;
    }}
    QTabBar::tab {{
        background-color: {c['fond']};
        color: {c['texte_secondaire']};
        padding: 5px 13px;
        border-top-left-radius: 8px;
        border-top-right-radius: 8px;
        margin-right: 2px;
    }}
    QTabBar::tab:selected {{
        background-color: {c['fond_widget']};
        color: {c['bleu_action']};
        font-weight: bold;
        border: 1px solid {c['bordure']};
        border-bottom: none;
    }}

    /* ---- Cadres, groupes ---- */
    QGroupBox {{
        background-color: {c['fond_widget']};
        border: 1px solid {c['bordure']};
        border-radius: {RAYON_COINS};
        margin-top: 12px;
        padding-top: 10px;
        font-weight: bold;
    }}
    QGroupBox::title {{
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 4px;
        color: {c['bleu_nuit']};
    }}
    QFrame {{
        border-radius: {RAYON_COINS};
    }}

    /* ---- Boutons radio ---- */
    QRadioButton {{
        background: transparent;
        spacing: 8px;
    }}
    QRadioButton::indicator {{
        width: 16px;
        height: 16px;
        border: 1px solid {c['bordure']};
        border-radius: 8px;
        background-color: {c['fond_widget']};
    }}
    QRadioButton::indicator:checked {{
        border: 1px solid {c['bleu_action']};
        background-color: {c['bleu_action']};
    }}

    /* ---- Champs de saisie ---- */
    QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {{
        background-color: {c['fond_widget']};
        border: 1px solid {c['bordure']};
        border-radius: 6px;
        padding: 4px 8px;
    }}
    QLineEdit:focus, QComboBox:focus {{
        border: 1px solid {c['bleu_action']};
    }}

    /* ---- Tableaux et arborescences ---- */
    QTableWidget, QTreeWidget {{
        background-color: {c['fond_widget']};
        alternate-background-color: {c['fond']};
        border: 1px solid {c['bordure']};
        border-radius: 6px;
        gridline-color: {c['bordure']};
    }}
    QHeaderView::section {{
        background-color: {c['bleu_nuit']};
        color: white;
        padding: 4px 8px;
        border: none;
        font-size: 9.5pt;
    }}

    /* ---- Barres de défilement ---- */
    QScrollArea {{
        background: transparent;
        border: none;
    }}
    QAbstractScrollArea::corner {{
        background: transparent;
        border: none;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 10px;
        margin: 0px;
    }}
    QScrollBar:horizontal {{
        background: transparent;
        height: 10px;
        margin: 0px;
    }}
    QScrollBar::handle:vertical {{
        background: {c['bordure']};
        border-radius: 5px;
        min-height: 20px;
    }}
    QScrollBar::handle:horizontal {{
        background: {c['bordure']};
        border-radius: 5px;
        min-width: 20px;
    }}
    QScrollBar::handle:vertical:hover, QScrollBar::handle:horizontal:hover {{
        background: {c['texte_secondaire']};
    }}
    QScrollBar::add-line, QScrollBar::sub-line {{
        width: 0px;
        height: 0px;
        background: transparent;
        border: none;
    }}
    QScrollBar::add-page, QScrollBar::sub-page {{
        background: transparent;
    }}

    /* ---- Boîtes de dialogue ---- */
    QDialog {{
        background-color: {c['fond']};
    }}
    QMessageBox {{
        background-color: {c['fond_widget']};
    }}
    """


def appliquer_theme(app, mode=MODE_PAR_DEFAUT):
    """Applique la feuille de style à une QApplication (ou à l'instance courante)."""
    if app is not None:
        app.setProperty("mode_theme", mode)
        app.setStyleSheet(generer_feuille_style(mode))
