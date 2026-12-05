# -*- coding: utf-8 -*-
"""
Test 7 : tableau de bord et navigation par tuiles.

Crée la fenêtre principale en mode test, vérifie la barre supérieure, la
grille de 12 tuiles (2 colonnes × 6 lignes), le pied de page, l'ouverture de
chaque rubrique en plein écran, le retour à l'accueil et les accès Aide /
Module IA depuis le menu de l'engrenage.
"""

from __future__ import annotations

import traceback

from harnais import CompteurResultats, installer_application
from tester_pages import _neutraliser_boites

TUILLES_ATTENDUES = [
    ("Démographie", "Population"),
    ("Santé", "Indicateurs"),
    ("Éducation", "Scolarisation"),
    ("Économie", "Production"),
    ("Agriculture", "Récoltes"),
    ("Commerce", "Échanges"),
    ("Transport", "Flux"),
    ("Prix", "Inflation"),
    ("Environnement", "Climat"),
    ("Emploi et Social", "Marché du travail"),
    ("Sécurité", "Accès"),
    ("Administration", "Paramètres"),
]


def _par_nom(fenetre, classe, nom):
    """Retourne les widgets de la classe donnée portant cet objectName."""
    return [widget for widget in fenetre.findChildren(classe) if widget.objectName() == nom]


def _texte_enfant(widget, nom):
    """Retourne le texte du premier enfant portant cet objectName."""
    from PyQt6.QtWidgets import QLabel

    for label in widget.findChildren(QLabel):
        if label.objectName() == nom:
            return label.text()
    return ""


def main() -> None:
    application = installer_application()
    messages = _neutraliser_boites()
    compteur = CompteurResultats("TEST 7 — Tableau de bord et navigation")

    try:
        from PyQt6.QtWidgets import (
            QFrame,
            QGridLayout,
            QLabel,
            QPushButton,
            QStackedWidget,
            QTabWidget,
            QToolButton,
            QWidget,
        )

        from tableau_bord import VERSION_LOGICIEL, creer_fenetre_tableau_de_bord

        fenetre = creer_fenetre_tableau_de_bord("Test", "admin", mode_test=True)
        fenetre.resize(1400, 900)
        fenetre.show()
        application.processEvents()
        compteur.ok("Tableau de bord : fenêtre créée en mode test")

        if "MODE TEST" in fenetre.windowTitle():
            compteur.ok("Tableau de bord : titre du mode test correct")
        else:
            compteur.echec(
                "Tableau de bord : titre du mode test absent",
                fenetre.windowTitle(),
            )

        # ---------- Barre supérieure ----------
        barres = _par_nom(fenetre, QFrame, "barreSuperieure")
        if len(barres) == 1:
            compteur.ok("Barre supérieure : présente")
        else:
            compteur.echec("Barre supérieure : absente ou dupliquée", str(len(barres)))

        logos = _par_nom(fenetre, QLabel, "logoAS")
        if logos and logos[0].text() == "AS":
            compteur.ok("Barre supérieure : logo AS présent")
        else:
            compteur.echec("Barre supérieure : logo AS absent")

        titres = _par_nom(fenetre, QLabel, "titreApplication")
        if titres and titres[0].text() == "ANA-STAT.abt":
            compteur.ok("Barre supérieure : nom ANA-STAT.abt présent")
        else:
            compteur.echec("Barre supérieure : nom ANA-STAT.abt absent")

        profils = _par_nom(fenetre, QLabel, "nomUtilisateur")
        if profils and profils[0].text() == "Administrateur":
            compteur.ok("Barre supérieure : rôle Administrateur affiché")
        else:
            compteur.echec(
                "Barre supérieure : rôle Administrateur absent",
                profils[0].text() if profils else "",
            )

        engrenages = _par_nom(fenetre, QToolButton, "boutonParametres")
        if len(engrenages) == 1:
            compteur.ok("Barre supérieure : engrenage des paramètres présent")
        else:
            compteur.echec("Barre supérieure : engrenage absent")
        if not engrenages:
            compteur.finaliser("07_tableau_bord.txt")
            raise SystemExit(1)

        menu = engrenages[0].menu()
        actions = [a.text() for a in menu.actions() if not a.isSeparator()] if menu else []
        attendues = ["Apparence…", "Aide", "Module IA"]
        if actions == attendues:
            compteur.ok("Engrenage : menu Apparence, Aide et Module IA complet")
        else:
            compteur.echec("Engrenage : menu incomplet", str(actions))

        # ---------- Accueil : 12 tuiles ----------
        tuiles = _par_nom(fenetre, QPushButton, "tuileAccueil")
        if len(tuiles) == 12:
            compteur.ok("Accueil : 12 tuiles présentes")
        else:
            compteur.echec("Accueil : nombre de tuiles incorrect", str(len(tuiles)))

        paires = [
            (_texte_enfant(tuile, "nomTuile"), _texte_enfant(tuile, "sousTitreTuile"))
            for tuile in tuiles
        ]
        if paires == TUILLES_ATTENDUES:
            compteur.ok("Accueil : noms et sous-titres des 12 tuiles corrects")
        else:
            compteur.echec("Accueil : noms ou sous-titres incorrects", str(paires))

        if tuiles and all(_texte_enfant(tuile, "iconeTuile") for tuile in tuiles):
            compteur.ok("Accueil : chaque tuile possède une icône")
        else:
            compteur.echec("Accueil : une tuile au moins n'a pas d'icône")

        pages_accueil = _par_nom(fenetre, QWidget, "pageAccueil")
        grille = None
        if pages_accueil:
            layout_page = pages_accueil[0].layout()
            if layout_page is not None and layout_page.count() > 0:
                grille = layout_page.itemAt(0).layout()
        if isinstance(grille, QGridLayout) and grille.count() == 12:
            positions = [grille.getItemPosition(i)[:2] for i in range(grille.count())]
            attendues_positions = [(i // 2, i % 2) for i in range(12)]
            if positions == attendues_positions:
                compteur.ok("Accueil : grille 2 colonnes × 6 lignes")
            else:
                compteur.echec("Accueil : disposition de la grille incorrecte", str(positions))
        else:
            compteur.echec("Accueil : grille de tuiles introuvable")

        # ---------- Pied de page ----------
        pieds = _par_nom(fenetre, QFrame, "piedDePage")
        if len(pieds) == 1:
            compteur.ok("Pied de page : présent")
        else:
            compteur.echec("Pied de page : absent ou dupliqué", str(len(pieds)))

        versions = _par_nom(fenetre, QLabel, "piedVersion")
        if versions and versions[0].text() == VERSION_LOGICIEL:
            compteur.ok("Pied de page : version à gauche")
        else:
            compteur.echec(
                "Pied de page : version absente",
                versions[0].text() if versions else "",
            )

        modes = _par_nom(fenetre, QLabel, "piedMode")
        if modes and modes[0].text() == "Mode test, sans connexion":
            compteur.ok("Pied de page : mode test à droite")
        else:
            compteur.echec(
                "Pied de page : mode test absent",
                modes[0].text() if modes else "",
            )

        # ---------- Navigation plein écran ----------
        piles = _par_nom(fenetre, QStackedWidget, "pilePrincipale")
        piles_rubriques = _par_nom(fenetre, QStackedWidget, "pileRubriques")
        if not piles or not piles_rubriques:
            compteur.echec("Navigation : piles de pages introuvables")
            fenetre.close()
            compteur.finaliser("07_tableau_bord.txt")
            raise SystemExit(1)

        pile = piles[0]
        pile_rubriques = piles_rubriques[0]
        accueil = pile.currentWidget()
        if accueil is not None and accueil.objectName() == "zoneTuiles":
            compteur.ok("Navigation : l'accueil est affiché au démarrage")
        else:
            compteur.echec(
                "Navigation : l'accueil n'est pas affiché au démarrage",
                accueil.objectName() if accueil else "",
            )

        titres_rubrique = _par_nom(fenetre, QLabel, "titreRubrique")
        sous_titres_rubrique = _par_nom(fenetre, QLabel, "sousTitreRubrique")
        boutons_retour = _par_nom(fenetre, QPushButton, "boutonRetour")
        if not titres_rubrique or not sous_titres_rubrique or not boutons_retour:
            compteur.echec("Navigation : en-tête de rubrique incomplet")
            fenetre.close()
            compteur.finaliser("07_tableau_bord.txt")
            raise SystemExit(1)

        titre_rubrique = titres_rubrique[0]
        sous_titre_rubrique = sous_titres_rubrique[0]
        bouton_retour = boutons_retour[0]

        tuiles_par_nom = {
            _texte_enfant(tuile, "nomTuile"): tuile for tuile in tuiles
        }

        for nom, sous_titre in TUILLES_ATTENDUES:
            tuile = tuiles_par_nom.get(nom)
            if tuile is None:
                compteur.echec(f"Navigation {nom} : tuile introuvable")
                continue

            tuile.click()
            application.processEvents()
            vue = pile.currentWidget()
            page = pile_rubriques.currentWidget()
            if (
                vue is not None
                and vue.objectName() == "vueRubrique"
                and titre_rubrique.text() == nom
                and sous_titre_rubrique.text() == sous_titre
                and page is not None
                and page.isVisible()
            ):
                compteur.ok(f"Navigation {nom} : rubrique ouverte en plein écran")
            else:
                compteur.echec(
                    f"Navigation {nom} : rubrique non affichée",
                    f"vue={vue.objectName() if vue else ''} titre={titre_rubrique.text()}",
                )

            bouton_retour.click()
            application.processEvents()
            if pile.currentWidget() is accueil:
                compteur.ok(f"Navigation {nom} : retour à l'accueil")
            else:
                compteur.echec(f"Navigation {nom} : retour à l'accueil impossible")

        # Réouverture : la même page est réutilisée, sans doublon.
        tuiles_par_nom["Démographie"].click()
        application.processEvents()
        premiere_page = pile_rubriques.currentWidget()
        bouton_retour.click()
        application.processEvents()
        tuiles_par_nom["Démographie"].click()
        application.processEvents()
        if pile_rubriques.currentWidget() is premiere_page:
            compteur.ok("Navigation : réouverture sans doublon de page")
        else:
            compteur.echec("Navigation : page dupliquée à la réouverture")
        bouton_retour.click()
        application.processEvents()

        # ---------- Aide et Module IA depuis l'engrenage ----------
        for nom in ("Aide", "Module IA"):
            action = next((a for a in menu.actions() if a.text() == nom), None)
            if action is None:
                compteur.echec(f"Engrenage : action {nom} absente")
                continue
            action.trigger()
            application.processEvents()
            vue = pile.currentWidget()
            page = pile_rubriques.currentWidget()
            if (
                vue is not None
                and vue.objectName() == "vueRubrique"
                and titre_rubrique.text() == nom
                and page is not None
                and page.isVisible()
            ):
                compteur.ok(f"Engrenage : {nom} ouvert en plein écran")
            else:
                compteur.echec(
                    f"Engrenage : {nom} non affiché",
                    f"vue={vue.objectName() if vue else ''} titre={titre_rubrique.text()}",
                )
            bouton_retour.click()
            application.processEvents()

        # ---------- Ancienne navigation supprimée ----------
        if not _par_nom(fenetre, QPushButton, "boutonMenuLateral"):
            compteur.ok("Interface : menu latéral supprimé")
        else:
            compteur.echec("Interface : ancien menu latéral encore présent")

        onglets_fermables = [
            onglet for onglet in fenetre.findChildren(QTabWidget) if onglet.tabsClosable()
        ]
        if not onglets_fermables:
            compteur.ok("Interface : anciens onglets fermables supprimés")
        else:
            compteur.echec(
                "Interface : onglets fermables encore présents",
                str(len(onglets_fermables)),
            )

        fenetre.close()
    except Exception:
        compteur.echec("Tableau de bord : exception", traceback.format_exc())

    if messages:
        compteur.avertissement(
            "Tableau de bord : messages affichés", " | ".join(messages[:5])
        )

    compteur.finaliser("07_tableau_bord.txt")
    if compteur.echecs:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
