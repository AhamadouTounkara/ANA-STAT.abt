# -*- coding: utf-8 -*-
"""
Test 7 : tableau de bord complet.

Crée la fenêtre principale en mode test, vérifie le menu latéral, ouvre les
11 modules et contrôle que chaque page apparaît bien dans les onglets.
"""

from __future__ import annotations

import traceback

from harnais import CompteurResultats, installer_application
from tester_pages import _neutraliser_boites

MODULES_MENU = [
    "Démographie", "Santé", "Éducation", "Économie", "Agriculture",
    "Environnement", "Commerce", "Transport", "Prix", "Emploi et Social", "Sécurité",
]


def trouver_onglets_principaux(fenetre):
    from PyQt6.QtWidgets import QTabWidget

    candidats = []
    for onglets in fenetre.findChildren(QTabWidget):
        if onglets.tabsClosable():
            candidats.append(onglets)
    if not candidats:
        return None
    return max(candidats, key=lambda o: o.count())


def main() -> None:
    application = installer_application()
    messages = _neutraliser_boites()
    compteur = CompteurResultats("TEST 7 — Tableau de bord et navigation")

    try:
        from tableau_bord import creer_fenetre_tableau_de_bord

        fenetre = creer_fenetre_tableau_de_bord("Test", "admin", mode_test=True)
        fenetre.resize(1400, 900)
        fenetre.show()
        application.processEvents()
        compteur.ok("Tableau de bord : fenêtre créée en mode test")

        if "MODE TEST" in fenetre.windowTitle():
            compteur.ok("Tableau de bord : titre du mode test correct")
        else:
            compteur.echec("Tableau de bord : titre du mode test absent", fenetre.windowTitle())

        onglets = trouver_onglets_principaux(fenetre)
        if onglets is None:
            compteur.echec("Tableau de bord : onglets principaux introuvables")
            return
        if onglets.tabText(0) == "Accueil":
            compteur.ok("Tableau de bord : onglet Accueil ouvert par défaut")
        else:
            compteur.echec("Tableau de bord : Accueil absent", str([onglets.tabText(i) for i in range(onglets.count())]))

        from PyQt6.QtWidgets import QPushButton

        boutons = {
            b.text(): b for b in fenetre.findChildren(QPushButton)
            if b.objectName() == "boutonMenuLateral"
        }
        attendus = ["Accueil"] + MODULES_MENU + ["Administration", "Aide", "Module IA"]
        manquants = [nom for nom in attendus if nom not in boutons]
        if not manquants:
            compteur.ok(f"Menu latéral : {len(boutons)} sections présentes")
        else:
            compteur.echec("Menu latéral : sections manquantes", ", ".join(manquants))

        for nom in MODULES_MENU:
            bouton = boutons.get(nom)
            if bouton is None:
                compteur.echec(f"Navigation {nom} : bouton absent")
                continue
            avant = onglets.count()
            bouton.click()
            application.processEvents()
            noms = [onglets.tabText(i) for i in range(onglets.count())]
            if nom in noms:
                compteur.ok(f"Navigation {nom} : onglet ouvert ({avant} -> {onglets.count()})")
            else:
                compteur.echec(f"Navigation {nom} : onglet non ouvert", str(noms))

        for nom in ("Administration", "Aide", "Module IA"):
            bouton = boutons.get(nom)
            if bouton is None:
                compteur.echec(f"Navigation {nom} : bouton absent")
                continue
            bouton.click()
            application.processEvents()
            noms = [onglets.tabText(i) for i in range(onglets.count())]
            if nom in noms:
                compteur.ok(f"Navigation {nom} : onglet ouvert")
            else:
                compteur.echec(f"Navigation {nom} : onglet non ouvert", str(noms))

        # Réouverture : pas de doublon d'onglet.
        boutons["Démographie"].click()
        application.processEvents()
        noms = [onglets.tabText(i) for i in range(onglets.count())]
        if noms.count("Démographie") == 1:
            compteur.ok("Navigation : réouverture sans doublon")
        else:
            compteur.echec("Navigation : onglet dupliqué à la réouverture", str(noms))

        fenetre.close()
    except Exception:
        compteur.echec("Tableau de bord : exception", traceback.format_exc())

    if messages:
        compteur.avertissement("Tableau de bord : messages affichés", " | ".join(messages[:5]))

    compteur.finaliser("07_tableau_bord.txt")
    if compteur.echecs:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
