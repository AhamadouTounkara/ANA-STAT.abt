"""Composants d'interface réutilisables d'ANA-STAT.abt.

Ces widgets sont partagés par les différentes fenêtres du logiciel. Ils ne
contiennent pas de logique métier : uniquement de la présentation.
"""

from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel


def creer_pied_de_page(version, mode_test=False):
    """Crée le pied de page discret : version à gauche, mode d'exécution à droite.

    mode_test=True affiche « Mode test, sans connexion » pour distinguer
    clairement le lancement par ABT.py du lancement normal par main.py.
    """
    pied = QFrame()
    pied.setObjectName("piedDePage")
    pied.setFixedHeight(26)
    layout = QHBoxLayout()
    layout.setContentsMargins(20, 0, 20, 0)

    label_version = QLabel(version)
    label_version.setObjectName("piedVersion")
    texte_mode = (
        "Mode test, sans connexion" if mode_test else "Connecté en local"
    )
    label_mode = QLabel(texte_mode)
    label_mode.setObjectName("piedMode")

    layout.addWidget(label_version)
    layout.addStretch()
    layout.addWidget(label_mode)

    pied.setLayout(layout)
    return pied


def creer_titre_section(texte):
    """Crée un titre de section avec le style visuel commun."""
    titre = QLabel(texte)
    titre.setObjectName("titreSection")
    return titre
