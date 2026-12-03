# -*- coding: utf-8 -*-
"""
Test 2 : pages de modules, onglets, arbre des analyses et calcul via l'interface.

Chaque page est créée hors écran. Trois indicateurs représentatifs par domaine
sont ensuite sélectionnés dans l'arbre, remplis avec les données de simulation,
puis calculés en cliquant réellement sur le bouton « Calculer ».
"""

from __future__ import annotations

import traceback

from harnais import (
    CompteurResultats,
    FICHIERS_PRINCIPAUX,
    MODULES,
    charger_configs,
    creer_entree_indicateur,
    installer_application,
    lire_csv_simulation,
)

ONGLETS_ATTENDUS = [
    "Accueil", "Données", "Analyses", "Visualisations", "Analyse statistique",
    "Graphiques", "Tableaux croisés", "SIG", "Rapports",
]


def _neutraliser_boites() -> list[str]:
    """Remplace les QMessageBox par un journal, pour que les tests ne bloquent pas."""
    from PyQt6.QtWidgets import QMessageBox

    messages: list[str] = []

    def journaliser(titre, texte, *args, **kwargs):
        messages.append(f"{titre} : {texte}")
        return QMessageBox.StandardButton.Ok

    QMessageBox.information = staticmethod(journaliser)
    QMessageBox.warning = staticmethod(journaliser)
    QMessageBox.critical = staticmethod(journaliser)
    QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Yes)
    return messages


def _creer_page(domaine: str, donnees, module):
    """Appelle la fonction creer_page_* du module avec des callbacks de test."""
    fonctions = {
        "Démographie": "creer_page_demographie",
        "Santé": "creer_page_sante",
        "Éducation": "creer_page_education",
        "Économie": "creer_page_economie",
        "Agriculture": "creer_page_agriculture",
        "Environnement": "creer_page_environnement",
        "Commerce": "creer_page_commerce",
        "Transport": "creer_page_transport",
        "Prix": "creer_page_prix",
        "Emploi et Social": "creer_page_emploi_social",
        "Sécurité": "creer_page_securite",
    }
    fonction = getattr(module, fonctions[domaine])
    return fonction(
        lambda: donnees,
        lambda: domaine,
        lambda *a, **k: None,
        lambda *a, **k: None,
    )


def _choisir_indicateurs(categories: dict, indicateurs: dict) -> list[str]:
    """Prend trois indicateurs répartis dans l'arbre (début, milieu, fin)."""
    tous = [item for items in categories.values() for item in items if item in indicateurs]
    if not tous:
        return []
    positions = [0, len(tous) // 2, len(tous) - 1]
    choix = []
    for position in positions:
        nom = tous[position]
        if nom not in choix:
            choix.append(nom)
    return choix[:3]


def _trouver_tableau_saisie(page, colonnes: list[str]):
    from PyQt6.QtWidgets import QTableWidget

    candidats = []
    for tableau in page.findChildren(QTableWidget):
        entetes = [tableau.horizontalHeaderItem(i).text() if tableau.horizontalHeaderItem(i) else ""
                   for i in range(tableau.columnCount())]
        if entetes == colonnes and tableau.isVisible():
            candidats.append(tableau)
    return candidats[-1] if candidats else None


def _remplir_tableau(tableau, donnees) -> None:
    from PyQt6.QtWidgets import QTableWidgetItem

    tableau.setRowCount(len(donnees))
    for ligne in range(len(donnees)):
        for colonne, nom in enumerate(donnees.columns):
            tableau.setItem(ligne, colonne, QTableWidgetItem(str(donnees.iloc[ligne][nom])))


def _tester_calcul_interface(page, tree, nom_indicateur, config, messages: list[str]) -> tuple[bool, str]:
    from PyQt6.QtWidgets import QApplication, QPushButton, QTableWidget

    item = None
    for i in range(tree.topLevelItemCount()):
        categorie = tree.topLevelItem(i)
        for j in range(categorie.childCount()):
            enfant = categorie.child(j)
            if enfant.text(0) == nom_indicateur:
                item = enfant
                break
        if item:
            break
    if item is None:
        return False, f"indicateur introuvable dans l'arbre : {nom_indicateur}"

    tree.itemClicked.emit(item, 0)
    QApplication.processEvents()

    tableau_saisie = _trouver_tableau_saisie(page, config["colonnes"])
    if tableau_saisie is None:
        return False, "tableau de saisie introuvable ou invisible"

    donnees = creer_entree_indicateur(config)
    _remplir_tableau(tableau_saisie, donnees)
    QApplication.processEvents()

    bouton = None
    for candidat in page.findChildren(QPushButton):
        if candidat.text().strip() == "Calculer" and candidat.isVisible():
            bouton = candidat
            break
    if bouton is None:
        return False, "bouton Calculer introuvable"

    avant = len(messages)
    bouton.click()
    QApplication.processEvents()

    nouveaux = messages[avant:]
    if nouveaux:
        return False, "message pendant le calcul : " + " | ".join(nouveaux)

    resultat = None
    for tableau in page.findChildren(QTableWidget):
        if (
            tableau.parent() is not None
            and type(tableau.parent()).__name__ == "QStackedWidget"
            and tableau.isVisible()
            and tableau.rowCount() > 0
            and tableau.columnCount() >= 2
        ):
            resultat = tableau
            break
    if resultat is None:
        return False, "aucun tableau de résultat rempli"
    return True, f"{resultat.rowCount()} ligne(s) x {resultat.columnCount()} colonne(s)"


def main() -> None:
    application = installer_application()
    messages = _neutraliser_boites()
    compteur = CompteurResultats("TEST 2 — Pages et interface")
    configs = charger_configs()

    for domaine, contenu in configs.items():
        libelle = f"Page {domaine}"
        try:
            donnees = lire_csv_simulation(FICHIERS_PRINCIPAUX[domaine])
            page = _creer_page(domaine, donnees, contenu["module"])
            page.show()
            application.processEvents()

            from PyQt6.QtWidgets import QTabWidget

            if not isinstance(page, QTabWidget):
                compteur.echec(libelle, f"la page n'est pas un QTabWidget : {type(page)}")
                continue
            noms_onglets = [page.tabText(i) for i in range(page.count())]
            if noms_onglets != ONGLETS_ATTENDUS:
                compteur.avertissement(
                    libelle,
                    f"onglets obtenus : {noms_onglets}",
                )
            else:
                compteur.ok(f"{libelle} : 9 onglets présents")

            page.setCurrentIndex(2)
            application.processEvents()

            from PyQt6.QtWidgets import QTreeWidget

            arbres = page.findChildren(QTreeWidget)
            if not arbres:
                compteur.echec(libelle, "arbre des analyses absent")
                continue
            tree = arbres[0]
            if tree.topLevelItemCount() != len(contenu["categories"]):
                compteur.avertissement(
                    libelle,
                    f"{tree.topLevelItemCount()} catégories dans l'arbre pour "
                    f"{len(contenu['categories'])} attendues",
                )

            choix = _choisir_indicateurs(contenu["categories"], contenu["indicateurs"])
            for nom_indicateur in choix:
                try:
                    reussi, detail = _tester_calcul_interface(
                        page, tree, nom_indicateur, contenu["indicateurs"][nom_indicateur], messages
                    )
                    if reussi:
                        compteur.ok(f"{libelle} / {nom_indicateur} : {detail}")
                    else:
                        compteur.echec(f"{libelle} / {nom_indicateur}", detail)
                except Exception:
                    compteur.echec(f"{libelle} / {nom_indicateur}", traceback.format_exc())

            page.close()
        except Exception:
            compteur.echec(libelle, traceback.format_exc())

    compteur.finaliser("02_pages.txt")
    if compteur.echecs:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
