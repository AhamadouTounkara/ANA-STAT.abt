"""Conteneurs qui exécutent un rafraîchissement quand ils deviennent visibles.

Les pages Tableaux croisés, Graphiques et Analyse statistique sont créées une
seule fois au démarrage. Quand l'utilisateur importe des données puis ouvre
l'une de ces pages, les menus de colonnes doivent se remplir automatiquement.
Ces deux classes évitent de dupliquer ce comportement dans chaque module.
"""

from PyQt6.QtWidgets import QScrollArea, QWidget


class _RafraichissementMixin:
    """Stocke et appelle la fonction de rafraîchissement de la page."""

    def initialiser_rafraichissement(self, fonction=None):
        self._rafraichir = fonction

    def definir_rafraichissement(self, fonction):
        self._rafraichir = fonction

    def showEvent(self, evenement):
        super().showEvent(evenement)
        fonction = getattr(self, "_rafraichir", None)
        if callable(fonction):
            fonction()


class PageRafraichissable(_RafraichissementMixin, QWidget):
    """Page simple qui se rafraîchit à chaque affichage."""


class ZoneRafraichissable(_RafraichissementMixin, QScrollArea):
    """Zone défilante qui se rafraîchit à chaque affichage."""
