# -*- coding: utf-8 -*-
"""
Test 6 : analyse statistique avancée.

Contrôle les onglets de la page, les fonctions pures déjà couvertes, puis
exécute réellement ANOVA, régression logistique, ACP et classification via
l'interface (actualisation, sélection, clic sur le bouton de calcul).
"""

from __future__ import annotations

import traceback

from harnais import CompteurResultats, installer_application, lire_csv_simulation
from tester_pages import _neutraliser_boites

ONGLETS_ATTENDUS = [
    "Corrélation", "Régression", "Tests d'hypothèses", "Séries temporelles",
    "ANOVA", "Régression logistique", "ACP", "Classification",
]


def _onglet_par_nom(onglets, nom: str):
    for index in range(onglets.count()):
        if onglets.tabText(index) == nom:
            return onglets.widget(index)
    return None


def _bouton(onglet, texte: str):
    from PyQt6.QtWidgets import QPushButton

    for bouton in onglet.findChildren(QPushButton):
        if bouton.text().strip() == texte:
            return bouton
    return None


def _selectionner(liste, noms: list[str]) -> None:
    for index in range(liste.count()):
        item = liste.item(index)
        if item.text() in noms:
            item.setSelected(True)


def _verifier_onglets(compteur: CompteurResultats, onglets) -> None:
    noms = [onglets.tabText(i) for i in range(onglets.count())]
    if noms == ONGLETS_ATTENDUS:
        compteur.ok(f"Analyse avancée : {len(noms)} onglets, sans doublon")
        return
    doublons = sorted({n for n in noms if noms.count(n) > 1})
    if doublons:
        compteur.echec(
            "Analyse avancée : onglets en double",
            f"onglets : {noms}\ndoublons : {doublons}",
        )
    else:
        compteur.echec("Analyse avancée : liste d'onglets inattendue", str(noms))


def tester_fonctions_pures(compteur: CompteurResultats, donnees) -> None:
    from Analyse.analyse_avancee import (
        calculer_matrice_correlation,
        calculer_regression_lineaire,
        calculer_tendance_temporelle,
        interpreter_correlation,
        test_chi_deux,
        test_t_deux_groupes,
    )

    try:
        matrice = calculer_matrice_correlation(donnees, ["Population", "Naissances", "Décès"])
        if matrice.shape == (3, 3) and abs(float(matrice.loc["Population", "Population"]) - 1) < 1e-9:
            compteur.ok("Analyse : matrice de corrélation 3 x 3 correcte")
        else:
            compteur.echec("Analyse : matrice de corrélation incorrecte", str(matrice.shape))
    except Exception:
        compteur.echec("Analyse : matrice de corrélation en erreur", traceback.format_exc())

    try:
        texte = interpreter_correlation(0.85)
        if "forte" in texte:
            compteur.ok("Analyse : interprétation d'une corrélation forte")
        else:
            compteur.echec("Analyse : interprétation de corrélation inattendue", texte)
    except Exception:
        compteur.echec("Analyse : interprétation de corrélation en erreur", traceback.format_exc())

    try:
        regression = calculer_regression_lineaire(donnees, "Population", "Naissances")
        attendus = ("pente", "ordonnee_origine", "r_carre", "p_valeur")
        if all(cle in regression for cle in attendus):
            compteur.ok("Analyse : régression linéaire complète")
        else:
            compteur.echec("Analyse : régression linéaire incomplète", str(regression.keys()))
    except Exception:
        compteur.echec("Analyse : régression linéaire en erreur", traceback.format_exc())

    try:
        resultat = test_t_deux_groupes(donnees, "Sexe", "Population", "Femmes", "Hommes")
        if "statistique_t" in resultat and "p_valeur" in resultat:
            compteur.ok("Analyse : test t de Student complet")
        else:
            compteur.echec("Analyse : test t incomplet", str(resultat.keys()))
    except Exception:
        compteur.echec("Analyse : test t en erreur", traceback.format_exc())

    try:
        resultat = test_chi_deux(donnees, "Sexe", "Tranche d'âge")
        if resultat["table_contingence"].shape == (2, 5):
            compteur.ok("Analyse : test du chi² 2 x 5 correct")
        else:
            compteur.echec("Analyse : table du chi² incorrecte", str(resultat["table_contingence"].shape))
    except Exception:
        compteur.echec("Analyse : test du chi² en erreur", traceback.format_exc())

    try:
        resultat = calculer_tendance_temporelle(donnees, ["Population", "Naissances", "Décès"])
        if "pente" in resultat and "r_carre" in resultat:
            compteur.ok("Analyse : tendance temporelle complète")
        else:
            compteur.echec("Analyse : tendance temporelle incomplète", str(resultat.keys()))
    except Exception:
        compteur.echec("Analyse : tendance temporelle en erreur", traceback.format_exc())


def tester_anova(compteur: CompteurResultats, onglet) -> None:
    try:
        from PyQt6.QtWidgets import QComboBox, QTableWidget

        if onglet is None:
            compteur.echec("ANOVA : onglet introuvable")
            return
        actualiser = _bouton(onglet, "Actualiser les colonnes")
        calculer = _bouton(onglet, "Lancer l'ANOVA")
        if actualiser is None or calculer is None:
            compteur.echec("ANOVA : boutons introuvables")
            return
        actualiser.click()
        combos = onglet.findChildren(QComboBox)
        if len(combos) < 2 or combos[0].count() == 0 or combos[1].count() == 0:
            compteur.echec("ANOVA : menus non remplis après actualisation")
            return
        combos[0].setCurrentText("Sexe")
        combos[1].setCurrentText("Population")
        calculer.click()
        tableau = onglet.findChildren(QTableWidget)[0]
        if tableau.rowCount() > 0:
            compteur.ok(f"ANOVA : tableau de résultats ({tableau.rowCount()} lignes)")
        else:
            compteur.echec("ANOVA : tableau de résultats vide")
    except Exception:
        compteur.echec("ANOVA : exception", traceback.format_exc())


def tester_regression_logistique(compteur: CompteurResultats, onglet) -> None:
    try:
        from PyQt6.QtWidgets import QComboBox, QListWidget, QTableWidget

        if onglet is None:
            compteur.echec("Régression logistique : onglet introuvable")
            return
        actualiser = _bouton(onglet, "Actualiser les colonnes")
        calculer = _bouton(onglet, "Lancer la régression logistique")
        if actualiser is None or calculer is None:
            compteur.echec("Régression logistique : boutons introuvables")
            return
        actualiser.click()
        combo_y = onglet.findChildren(QComboBox)[0]
        liste_x = onglet.findChildren(QListWidget)[0]
        combo_y.setCurrentText("Sexe")
        _selectionner(liste_x, ["Population", "Naissances"])
        calculer.click()
        tableau = onglet.findChildren(QTableWidget)[0]
        if tableau.rowCount() >= 2:
            compteur.ok(f"Régression logistique : {tableau.rowCount()} coefficients calculés")
        else:
            compteur.echec("Régression logistique : tableau de résultats vide")
    except Exception:
        compteur.echec("Régression logistique : exception", traceback.format_exc())


def _tester_projection(compteur: CompteurResultats, onglet, nom: str, texte_bouton: str,
                       variables: list[str], marqueur: str) -> None:
    try:
        from PyQt6.QtWidgets import QListWidget
        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

        if onglet is None:
            compteur.echec(f"{nom} : onglet introuvable")
            return
        actualiser = _bouton(onglet, "Actualiser les colonnes")
        calculer = _bouton(onglet, texte_bouton)
        if actualiser is None or calculer is None:
            compteur.echec(f"{nom} : boutons introuvables")
            return
        actualiser.click()
        liste = onglet.findChildren(QListWidget)[0]
        _selectionner(liste, variables)
        calculer.click()
        canvas = onglet.findChildren(FigureCanvasQTAgg)[0]
        axes = canvas.figure.axes
        labels = " ".join(label.text() for label in onglet.findChildren(__import__("PyQt6.QtWidgets", fromlist=["QLabel"]).QLabel))
        if marqueur in labels and axes and (axes[0].collections or axes[0].patches):
            compteur.ok(f"{nom} : calcul et graphique produits")
        else:
            compteur.echec(
                f"{nom} : résultat incomplet",
                f"marqueur={marqueur in labels}, axes={len(axes)}",
            )
    except Exception:
        compteur.echec(f"{nom} : exception", traceback.format_exc())


def main() -> None:
    application = installer_application()
    messages = _neutraliser_boites()
    compteur = CompteurResultats("TEST 6 — Analyse statistique avancée")
    donnees = lire_csv_simulation("Demographie_structure.csv")
    tester_fonctions_pures(compteur, donnees)

    from Analyse.analyse_avancee import creer_page_analyse_avancee

    try:
        page = creer_page_analyse_avancee(lambda: donnees, lambda: "Démographie", lambda *a, **k: None)
        page.resize(1200, 900)
        page.show()
        application.processEvents()
        from PyQt6.QtWidgets import QTabWidget

        onglets = page.findChildren(QTabWidget)[0]
        _verifier_onglets(compteur, onglets)
        tester_anova(compteur, _onglet_par_nom(onglets, "ANOVA"))
        tester_regression_logistique(compteur, _onglet_par_nom(onglets, "Régression logistique"))
        _tester_projection(compteur, _onglet_par_nom(onglets, "ACP"), "ACP", "Lancer l'ACP",
                           ["Population", "Naissances"], "Axe 1 explique")
        _tester_projection(compteur, _onglet_par_nom(onglets, "Classification"),
                           "Classification", "Lancer la classification",
                           ["Population", "Décès"], "Taille de chaque groupe")
        page.close()
    except Exception:
        compteur.echec("Analyse avancée : page en erreur", traceback.format_exc())

    if messages:
        compteur.avertissement("Analyse avancée : messages affichés", " | ".join(messages))

    compteur.finaliser("06_analyse.txt")
    if compteur.echecs:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
