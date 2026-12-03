# -*- coding: utf-8 -*-
"""
Test 1 : imports, détection de domaine et calcul de tous les indicateurs.

Chaque indicateur reçoit un jeu de données de simulation construit pour ses
colonnes, puis le moteur de calcul réel du module est exécuté.
"""

from __future__ import annotations

import traceback

from harnais import (
    CompteurResultats,
    FICHIERS_PRINCIPAUX,
    MODULES,
    ajouter_colonnes_numeriques,
    creer_entree_indicateur,
    charger_configs,
    charger_module,
    lire_csv_simulation,
    trouver_fonction_calcul,
)

DOMAINES_ATTENDUS = {
    "Démographie": "Démographie",
    "Santé": "Santé",
    "Éducation": "Éducation",
    "Économie": "Économie",
    "Agriculture": "Agriculture",
    "Environnement": "Environnement",
    "Commerce": "Commerce",
    "Transport": "Transport",
    "Prix": "Prix",
    "Emploi et Social": "Emploi et Social",
    "Sécurité": "Sécurité",
}


def tester_imports(compteur: CompteurResultats) -> dict:
    """Vérifie que chaque module s'importe et expose ses catégories/indicateurs."""
    configs = {}
    for domaine, chemin in MODULES.items():
        try:
            module = charger_module(domaine)
            categories = getattr(module, "CATEGORIES_ANALYSES", {})
            indicateurs = getattr(module, "INDICATEURS_CONFIG", {})
            if not categories or not indicateurs:
                compteur.echec(f"{domaine} : catégories ou indicateurs absents", chemin)
                continue
            nombre_items = sum(len(items) for items in categories.values())
            if nombre_items != len(indicateurs):
                compteur.avertissement(
                    f"{domaine} : {nombre_items} entrées dans l'arbre pour "
                    f"{len(indicateurs)} indicateurs configurés"
                )
            else:
                compteur.ok(f"{domaine} : module importé ({len(categories)} catégories, {len(indicateurs)} indicateurs)")
            configs[domaine] = {"module": module, "categories": categories, "indicateurs": indicateurs}
        except Exception:
            compteur.echec(f"{domaine} : échec d'import", traceback.format_exc())
    return configs


def tester_detection(compteur: CompteurResultats) -> None:
    """Vérifie la détection de domaine sur les fichiers de simulation."""
    from donnees import detecter_domaine

    for domaine, nom_fichier in FICHIERS_PRINCIPAUX.items():
        try:
            donnees = lire_csv_simulation(nom_fichier)
            detecte = detecter_domaine(donnees)
            attendu = DOMAINES_ATTENDUS[domaine]
            if detecte == attendu:
                compteur.ok(f"Détection {domaine} : {nom_fichier} ({donnees.shape[0]} x {donnees.shape[1]}) -> {detecte}")
            else:
                compteur.echec(
                    f"Détection {domaine} : attendu '{attendu}', obtenu '{detecte}' "
                    f"pour {nom_fichier}"
                )
        except Exception:
            compteur.echec(f"Détection {domaine} : erreur avec {nom_fichier}", traceback.format_exc())


def tester_calculs(compteur: CompteurResultats, configs: dict) -> None:
    """Exécute le moteur de calcul sur chaque indicateur configuré."""
    for domaine, contenu in configs.items():
        module = contenu["module"]
        indicateurs = contenu["indicateurs"]
        fonction = trouver_fonction_calcul(domaine)
        obtenir_formule = getattr(module, "obtenir_formule_texte", None)
        generer_interpretation = getattr(module, "generer_interpretation", None)

        for nom_indicateur, config in indicateurs.items():
            libelle = f"{domaine} / {nom_indicateur}"
            try:
                entree = creer_entree_indicateur(config)
                entree = ajouter_colonnes_numeriques(entree, config)
                resultat, message = fonction(nom_indicateur, config, entree)

                if resultat is None:
                    compteur.echec(libelle, f"Calcul retourné None : {message}")
                    continue
                if getattr(resultat, "empty", True):
                    compteur.echec(libelle, "Résultat vide")
                    continue

                colonne_valeur = resultat.columns[-1]
                valeurs = resultat[colonne_valeur]
                if valeurs.isna().all():
                    compteur.echec(libelle, f"Toutes les valeurs sont NaN dans '{colonne_valeur}'")
                    continue
                if valeurs.isna().any():
                    compteur.avertissement(
                        libelle,
                        f"{int(valeurs.isna().sum())} valeur(s) NaN dans '{colonne_valeur}'",
                    )
                else:
                    compteur.ok(f"{libelle} : {resultat.shape[0]} ligne(s) calculée(s)")

                if obtenir_formule:
                    try:
                        formule = obtenir_formule(config)
                        if not formule or len(formule) < 5:
                            compteur.avertissement(f"{libelle} : formule vide ou trop courte")
                    except Exception:
                        compteur.echec(f"{libelle} : échec de la formule", traceback.format_exc())

                if generer_interpretation:
                    try:
                        interpretation = generer_interpretation(nom_indicateur, resultat)
                        if not interpretation:
                            compteur.avertissement(f"{libelle} : interprétation vide")
                    except Exception:
                        compteur.echec(f"{libelle} : échec de l'interprétation", traceback.format_exc())

            except Exception:
                compteur.echec(libelle, traceback.format_exc())


def main() -> None:
    compteur = CompteurResultats("TEST 1 — Imports, détection et calculs")
    configs = tester_imports(compteur)
    tester_detection(compteur)
    tester_calculs(compteur, configs)
    compteur.finaliser("01_calculs.txt")
    if compteur.echecs:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
