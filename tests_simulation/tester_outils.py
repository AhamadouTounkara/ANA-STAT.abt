# -*- coding: utf-8 -*-
"""
Test 9 : pages transversales — Tableaux croisés, Graphiques et Analyse.

Ces pages sont créées avant l'import des données. Le test vérifie qu'elles se
remplissent automatiquement au premier affichage, que les calculs produisent
des résultats non vides et que l'export image des tableaux fonctionne.
"""

from __future__ import annotations

import tempfile
import traceback
from pathlib import Path

from harnais import CompteurResultats, installer_application, lire_csv_simulation
from tester_pages import _neutraliser_boites


def _bouton(widget, texte: str):
    from PyQt6.QtWidgets import QPushButton

    for bouton in widget.findChildren(QPushButton):
        if bouton.text().strip() == texte:
            return bouton
    return None


def _afficher(widget, application) -> None:
    widget.resize(1100, 850)
    widget.show()
    application.processEvents()


def _fermer(widget) -> None:
    if widget is not None:
        widget.close()


def tester_tableaux(compteur: CompteurResultats, donnees, application) -> None:
    from PyQt6.QtWidgets import QComboBox, QFileDialog, QTableWidget

    from Tableaux.tableaux_croises import creer_page_tableaux_croises

    etat = {"donnees": None}
    page = None
    try:
        page = creer_page_tableaux_croises(lambda: etat["donnees"])
        etat["donnees"] = donnees
        _afficher(page, application)

        combos = page.findChildren(QComboBox)
        if len(combos) >= 4 and all(combo.count() > 0 for combo in combos[:4]):
            compteur.ok("Tableaux croisés : menus remplis automatiquement au premier affichage")
        else:
            compteur.echec(
                "Tableaux croisés : menus vides",
                str([combo.count() for combo in combos]),
            )
            return

        if combos[0].findText("Population") >= 0 and combos[2].findText("Région") >= 0:
            compteur.ok("Tableaux croisés : variable numérique et désagrégation par région proposées")
        else:
            compteur.echec(
                "Tableaux croisés : choix initiaux inadaptés",
                f"variable={combos[0].currentText()}, ligne={combos[2].currentText()}",
            )

        bouton = _bouton(page, "Générer le tableau")
        if bouton is None:
            compteur.echec("Tableaux croisés : bouton de génération absent")
            return
        bouton.click()
        application.processEvents()

        tableau = page.findChildren(QTableWidget)[0]
        if tableau.rowCount() > 0 and tableau.columnCount() > 0 and tableau.item(0, 0) is not None:
            compteur.ok(
                f"Tableaux croisés : tableau généré ({tableau.rowCount()} lignes x "
                f"{tableau.columnCount()} colonnes)"
            )
        else:
            compteur.echec(
                "Tableaux croisés : résultat vide",
                f"{tableau.rowCount()} x {tableau.columnCount()}",
            )

        dossier = Path(tempfile.gettempdir()) / "ana_stat_tests_outils"
        dossier.mkdir(parents=True, exist_ok=True)
        chemin = dossier / "tableau_croise.png"
        if chemin.exists():
            chemin.unlink()
        original = QFileDialog.getSaveFileName
        QFileDialog.getSaveFileName = staticmethod(
            lambda *args, **kwargs: (str(chemin), "Images PNG (*.png)")
        )
        try:
            export = _bouton(page, "Image")
            if export is None:
                compteur.echec("Tableaux croisés : bouton d'export image absent")
            else:
                export.click()
                application.processEvents()
        finally:
            QFileDialog.getSaveFileName = original

        if chemin.exists() and chemin.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n" and chemin.stat().st_size > 1000:
            compteur.ok(f"Tableaux croisés : export image PNG valide ({chemin.stat().st_size} octets)")
        else:
            compteur.echec(
                "Tableaux croisés : export image invalide",
                str(chemin.stat().st_size if chemin.exists() else "absent"),
            )
    except Exception:
        compteur.echec("Tableaux croisés : exception", traceback.format_exc())
    finally:
        _fermer(page)


def tester_graphiques(compteur: CompteurResultats, donnees, application) -> None:
    from PyQt6.QtWidgets import QComboBox, QListWidget

    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

    from Graphiques.graphiques import creer_page_graphiques

    etat = {"donnees": None}
    page = None
    try:
        page = creer_page_graphiques(lambda: etat["donnees"])
        etat["donnees"] = donnees
        _afficher(page, application)

        combos = page.findChildren(QComboBox)
        if len(combos) >= 4 and all(combo.count() > 0 for combo in combos[1:4]):
            compteur.ok("Graphiques : colonnes X, Y et effectif remplies automatiquement")
        else:
            compteur.echec(
                "Graphiques : menus vides",
                str([combo.count() for combo in combos]),
            )
            return

        combos[0].setCurrentText("Boxplot")
        application.processEvents()
        liste = page.findChildren(QListWidget)[0]
        selection = {"Population", "Naissances"}
        for index in range(liste.count()):
            item = liste.item(index)
            if item.text() in selection:
                item.setSelected(True)
        application.processEvents()

        bouton = _bouton(page, "Générer le graphique")
        if bouton is None:
            compteur.echec("Graphiques : bouton de génération absent")
            return
        bouton.click()
        application.processEvents()

        canvas = page.findChildren(FigureCanvasQTAgg)[0]
        axes = canvas.figure.axes
        if not axes:
            compteur.echec("Graphiques : aucun graphique produit")
            return
        ax = axes[0]
        etiquettes = [etiquette.get_text() for etiquette in ax.get_xticklabels()]
        if "Population" in etiquettes and "Naissances" in etiquettes:
            compteur.ok("Graphiques : boxplot avec étiquettes des colonnes")
        else:
            compteur.echec("Graphiques : étiquettes du boxplot absentes", str(etiquettes))
        if ax.artists or ax.lines or ax.patches:
            compteur.ok("Graphiques : boxplot dessiné")
        else:
            compteur.echec("Graphiques : boxplot vide")
    except Exception:
        compteur.echec("Graphiques : exception", traceback.format_exc())
    finally:
        _fermer(page)


def tester_analyse(compteur: CompteurResultats, donnees, application) -> None:
    from PyQt6.QtWidgets import QComboBox, QTabWidget

    from Analyse.analyse_avancee import creer_page_analyse_avancee

    etat = {"donnees": None}
    page = None
    try:
        page = creer_page_analyse_avancee(
            lambda: etat["donnees"],
            lambda: "Démographie",
            lambda *args, **kwargs: None,
        )
        etat["donnees"] = donnees
        _afficher(page, application)

        onglets = page.findChildren(QTabWidget)[0]
        if onglets.count() == 8:
            compteur.ok("Analyse : 8 onglets, sans doublon")
        else:
            compteur.echec(
                "Analyse : nombre d'onglets incorrect",
                str([onglets.tabText(i) for i in range(onglets.count())]),
            )

        onglet = onglets.widget(0)
        combos = onglet.findChildren(QComboBox)
        if len(combos) >= 2 and combos[0].count() > 0 and combos[1].count() > 0:
            compteur.ok("Analyse : menus de corrélation remplis au premier affichage")
        else:
            compteur.echec("Analyse : menus de corrélation vides")
            return

        bouton = _bouton(onglet, "Calculer la corrélation")
        if bouton is None:
            compteur.echec("Analyse : bouton de corrélation absent")
            return
        combos[0].setCurrentText("Population")
        combos[1].setCurrentText("Naissances")
        bouton.click()
        application.processEvents()

        from PyQt6.QtWidgets import QLabel

        textes = [label.text() for label in onglet.findChildren(QLabel)]
        if any("corrélation" in texte.lower() and "population" not in texte.lower() for texte in textes):
            compteur.ok("Analyse : résultat de corrélation affiché")
        else:
            compteur.echec("Analyse : résultat de corrélation absent", " | ".join(textes[-3:]))
    except Exception:
        compteur.echec("Analyse : exception", traceback.format_exc())
    finally:
        _fermer(page)


def main() -> None:
    application = installer_application()
    messages = _neutraliser_boites()
    compteur = CompteurResultats("TEST 9 — Outils transversaux")
    donnees = lire_csv_simulation("Demographie_regions.csv")

    tester_tableaux(compteur, donnees, application)
    tester_graphiques(compteur, donnees, application)
    tester_analyse(compteur, donnees, application)

    if messages:
        restants = [message for message in messages if "Export réussi" not in message]
        if restants:
            compteur.avertissement("Outils : messages affichés", " | ".join(restants[:5]))

    compteur.finaliser("09_outils.txt")
    if compteur.echecs:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
