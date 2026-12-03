# -*- coding: utf-8 -*-
"""
Test 3 : bouton « Remplir depuis mes données importées ».

On simule un fichier importé qui contient exactement les colonnes attendues par
chaque indicateur, puis on passe par la vraie fonction de remplissage du module
et par le vrai moteur de calcul.
"""

from __future__ import annotations

import traceback

from harnais import (
    CompteurResultats,
    ajouter_colonnes_numeriques,
    charger_configs,
    creer_entree_indicateur,
    installer_application,
    trouver_fonction_calcul,
)

from tester_pages import _neutraliser_boites


def main() -> None:
    application = installer_application()
    messages = _neutraliser_boites()
    compteur = CompteurResultats("TEST 3 — Remplissage depuis les données importées")
    configs = charger_configs()

    from PyQt6.QtWidgets import QTableWidget

    for domaine, contenu in configs.items():
        module = contenu["module"]
        if domaine == "Démographie":
            source_fonctions = module
        else:
            from ModuleGenerique import module_generique as source_fonctions
        creer_tableau = getattr(source_fonctions, "creer_tableau_saisie")
        remplir = getattr(source_fonctions, "remplir_depuis_donnees_importees")
        lire = getattr(source_fonctions, "lire_tableau_en_donnees")
        calculer = trouver_fonction_calcul(domaine)

        for nom_indicateur, config in contenu["indicateurs"].items():
            libelle = f"{domaine} / {nom_indicateur}"
            try:
                entree = creer_entree_indicateur(config)
                tableau = creer_tableau(config["colonnes"])
                avant = len(messages)
                remplir(tableau, config["colonnes"], config.get("mots_cles", {}), entree)
                application.processEvents()
                nouveaux = messages[avant:]
                if nouveaux:
                    compteur.echec(libelle, "message de remplissage : " + " | ".join(nouveaux))
                    continue

                donnees_saisies = lire(tableau, config["colonnes"])
                if donnees_saisies is None:
                    compteur.echec(libelle, "tableau vide après remplissage")
                    continue
                donnees_saisies = ajouter_colonnes_numeriques(donnees_saisies, config)
                resultat, message = calculer(nom_indicateur, config, donnees_saisies)
                if resultat is None:
                    compteur.echec(libelle, f"calcul impossible après remplissage : {message}")
                    continue
                compteur.ok(f"{libelle} : remplissage et calcul réussis")
            except Exception:
                compteur.echec(libelle, traceback.format_exc())

    compteur.finaliser("03_remplissage.txt")
    if compteur.echecs:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
