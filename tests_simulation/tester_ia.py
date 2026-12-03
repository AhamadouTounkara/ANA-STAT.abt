# -*- coding: utf-8 -*-
"""
Test 4 : module IA.

Vérifie l'analyse automatique, le nettoyage, l'imputation, la détection de
problèmes, la prévision avec incertitude, l'assistant-guide (dont la réponse
exacte sur le créateur) et la génération du rapport Word.
"""

from __future__ import annotations

import tempfile
import traceback
from pathlib import Path

import pandas as pd

from harnais import CompteurResultats, lire_csv_simulation

CREATOR_REPONSE = "Cette plateforme a été créée par ABT."


def tester_analyse_automatique(compteur: CompteurResultats, donnees) -> None:
    from IA.module_ia import analyser_donnees_automatiquement

    try:
        texte = analyser_donnees_automatiquement(donnees)
        if "20 lignes" in texte and "34 colonnes" in texte:
            compteur.ok("Analyse automatique : dimensions et résumé présents")
        else:
            compteur.echec("Analyse automatique : dimensions absentes", texte[:300])
        for attendu in ("valeurs manquantes", "colonnes numériques", "double"):
            if attendu not in texte:
                compteur.avertissement(f"Analyse automatique : '{attendu}' absent du résumé")
    except Exception:
        compteur.echec("Analyse automatique : exception", traceback.format_exc())

    try:
        vide = analyser_donnees_automatiquement(None)
        if "Aucune donnée" in vide:
            compteur.ok("Analyse automatique : cas sans données géré")
        else:
            compteur.echec("Analyse automatique : cas sans données incorrect", vide)
    except Exception:
        compteur.echec("Analyse automatique : cas sans données en erreur", traceback.format_exc())


def tester_nettoyage(compteur: CompteurResultats) -> None:
    from IA.module_ia import nettoyer_donnees

    try:
        base = pd.DataFrame({
            "Région": ["Kayes", "Kayes", "Ségou", None],
            "Population": [1000, 1000, 2000, None],
        })
        nettoye, rapport = nettoyer_donnees(base)
        if nettoye is None:
            compteur.echec("Nettoyage : aucun résultat")
            return
        if len(nettoye) == 3:
            compteur.ok("Nettoyage : doublon supprimé (4 -> 3 lignes)")
        else:
            compteur.echec("Nettoyage : doublon non supprimé", f"{len(nettoye)} lignes")
        if "1 doublons supprimés" in rapport or "1 doublon" in rapport:
            compteur.ok("Nettoyage : rapport des doublons présent")
        else:
            compteur.avertissement("Nettoyage : rapport des doublons inattendu", rapport)
        if "Valeurs manquantes restantes" in rapport:
            compteur.ok("Nettoyage : valeurs manquantes signalées sans invention")
        else:
            compteur.echec("Nettoyage : valeurs manquantes non signalées", rapport)
    except Exception:
        compteur.echec("Nettoyage : exception", traceback.format_exc())


def tester_imputation(compteur: CompteurResultats) -> None:
    from IA.module_ia import imputer_donnees

    try:
        base = pd.DataFrame({
            "Valeur": [10.0, None, 30.0, 40.0],
            "Texte": ["A", None, "A", "B"],
        })
        copie = base.copy(deep=True)
        imputee, rapport = imputer_donnees(base, "mediane")
        if imputee is None:
            compteur.echec("Imputation : aucun résultat")
            return
        if not imputee.isnull().any().any():
            compteur.ok("Imputation : plus aucune valeur manquante")
        else:
            compteur.echec("Imputation : valeurs manquantes restantes", rapport)
        if base.isnull().sum().sum() == copie.isnull().sum().sum():
            compteur.ok("Imputation : données d'origine non modifiées")
        else:
            compteur.echec("Imputation : données d'origine modifiées")
        if "mode" in rapport and "mediane" in rapport.lower():
            compteur.ok("Imputation : numérique par médiane et texte par mode")
        else:
            compteur.avertissement("Imputation : rapport inattendu", rapport)

        imputee_moyenne, _ = imputer_donnees(base, "moyenne")
        if imputee_moyenne is not None and abs(float(imputee_moyenne["Valeur"].iloc[1]) - (10 + 30 + 40) / 3) < 1e-6:
            compteur.ok("Imputation : méthode moyenne correcte")
        else:
            compteur.echec("Imputation : méthode moyenne incorrecte")
    except Exception:
        compteur.echec("Imputation : exception", traceback.format_exc())


def tester_problemes(compteur: CompteurResultats) -> None:
    from IA.module_ia import detecter_problemes

    try:
        probleme = pd.DataFrame({
            "Constante": ["X", "X", "X", "X"],
            "Texte": ["A", "B", None, "A"],
        })
        liste = detecter_problemes(probleme)
        texte = " ".join(liste)
        attendus = ["manquante", "constante", "numérique", "peu de lignes"]
        manquants = [a for a in attendus if a not in texte]
        if not manquants:
            compteur.ok("Détection de problèmes : manquants, constantes, colonnes et taille signalés")
        else:
            compteur.echec("Détection de problèmes : signalements manquants", ", ".join(manquants))

        sain = detecter_problemes(pd.DataFrame({"A": range(10), "B": range(10)}))
        if any("Aucun problème majeur" in p for p in sain):
            compteur.ok("Détection de problèmes : jeu sain reconnu")
        else:
            compteur.avertissement("Détection de problèmes : jeu sain non reconnu", str(sain))
    except Exception:
        compteur.echec("Détection de problèmes : exception", traceback.format_exc())


def tester_prevision(compteur: CompteurResultats, donnees) -> None:
    from IA.module_ia import calculer_prevision_avec_incertitude

    try:
        resultat = calculer_prevision_avec_incertitude(
            donnees, "Région", "Population passée", "Population récente", 10, 5
        )
        if resultat is None:
            compteur.echec("Prévision : aucun résultat")
            return
        colonnes_attendues = {"Région", "Estimation basse", "Projection (+5)", "Estimation haute"}
        if colonnes_attendues.issubset(set(resultat.columns)):
            compteur.ok(f"Prévision : {resultat.shape[0]} lignes et fourchette d'incertitude")
        else:
            compteur.echec("Prévision : colonnes inattendues", str(list(resultat.columns)))
            return
        valide = (
            (resultat["Estimation basse"] <= resultat["Projection (+5)"]).all()
            and (resultat["Projection (+5)"] <= resultat["Estimation haute"]).all()
        )
        if valide:
            compteur.ok("Prévision : bornes cohérentes (basse <= projection <= haute)")
        else:
            compteur.echec("Prévision : bornes incohérentes")

        if calculer_prevision_avec_incertitude(None, "A", "B", "C", 5) is None:
            compteur.ok("Prévision : cas sans données géré")
        else:
            compteur.echec("Prévision : cas sans données non géré")
    except Exception:
        compteur.echec("Prévision : exception", traceback.format_exc())


def tester_assistant(compteur: CompteurResultats, donnees) -> None:
    from IA.module_ia import repondre_assistant_guide

    questions_createur = [
        "Qui a créé cette plateforme ?",
        "Qui est le créateur de cette plateforme ?",
        "Qui est l'auteur du logiciel ?",
        "Qui est le développeur ?",
    ]
    for question in questions_createur:
        try:
            reponse = repondre_assistant_guide(question)
            if reponse.strip() == CREATOR_REPONSE:
                compteur.ok(f"Assistant créateur : réponse exacte pour « {question} »")
            else:
                compteur.echec(
                    f"Assistant créateur : réponse incorrecte pour « {question} »",
                    f"obtenu : {reponse!r}",
                )
        except Exception:
            compteur.echec(f"Assistant créateur : exception pour « {question} »", traceback.format_exc())

    try:
        reponse = repondre_assistant_guide("Comment calcule-t-on le taux de mortalité ?")
        if "décès" in reponse.lower() and "1000" in reponse:
            compteur.ok("Assistant : formule du taux de mortalité trouvée")
        else:
            compteur.echec("Assistant : formule du taux de mortalité absente", reponse[:300])
    except Exception:
        compteur.echec("Assistant : formule en erreur", traceback.format_exc())

    try:
        reponse = repondre_assistant_guide("Comment utiliser le module Santé ?")
        if "module Santé" in reponse:
            compteur.ok("Assistant : aide du module Santé trouvée")
        else:
            compteur.echec("Assistant : aide du module Santé absente", reponse[:300])
    except Exception:
        compteur.echec("Assistant : aide module en erreur", traceback.format_exc())

    try:
        reponse = repondre_assistant_guide("Fais-moi un résumé de mes données", donnees)
        if "Aperçu de tes données" in reponse and "20 lignes" in reponse:
            compteur.ok("Assistant : aperçu des données ajouté à la demande")
        else:
            compteur.echec("Assistant : aperçu des données absent", reponse[:300])
    except Exception:
        compteur.echec("Assistant : aperçu des données en erreur", traceback.format_exc())

    try:
        reponse = repondre_assistant_guide("Quelle est la recette du thiéboudienne ?")
        if "base de connaissances" in reponse or "reformuler" in reponse:
            compteur.ok("Assistant : question inconnue traitée sans plantage")
        else:
            compteur.avertissement("Assistant : question inconnue, réponse inattendue", reponse[:200])
    except Exception:
        compteur.echec("Assistant : question inconnue en erreur", traceback.format_exc())


def tester_rapport_word(compteur: CompteurResultats, donnees) -> None:
    from IA.module_ia import generer_rapport_word

    dossier = Path(tempfile.gettempdir()) / "ana_stat_tests_ia"
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / "rapport_word.docx"
    try:
        generer_rapport_word(donnees, "Démographie", str(chemin))
        if not chemin.exists() or chemin.stat().st_size < 5000:
            compteur.echec("Rapport Word : fichier absent ou trop petit")
            return
        compteur.ok(f"Rapport Word : généré ({chemin.stat().st_size} octets)")
        from docx import Document

        document = Document(str(chemin))
        titres = [p.text for p in document.paragraphs if p.style.name.startswith(("Heading", "Title"))]
        if any("Rapport d'analyse automatique" in t for t in titres):
            compteur.ok("Rapport Word : titre principal présent")
        else:
            compteur.echec("Rapport Word : titre principal absent", str(titres[:5]))
        sections = ["Introduction", "Source des données", "Méthodologie", "Résultats"]
        manquantes = [s for s in sections if not any(s in t for t in titres)]
        if not manquantes:
            compteur.ok("Rapport Word : sections principales présentes")
        else:
            compteur.echec("Rapport Word : sections manquantes", ", ".join(manquantes))
        if len(document.tables) >= 1:
            compteur.ok("Rapport Word : tableau statistique présent")
        else:
            compteur.echec("Rapport Word : tableau statistique absent")
    except Exception:
        compteur.echec("Rapport Word : exception", traceback.format_exc())


def main() -> None:
    compteur = CompteurResultats("TEST 4 — Module IA")
    donnees = lire_csv_simulation("Demographie_regions.csv")
    tester_analyse_automatique(compteur, donnees)
    tester_nettoyage(compteur)
    tester_imputation(compteur)
    tester_problemes(compteur)
    tester_prevision(compteur, donnees)
    tester_assistant(compteur, donnees)
    tester_rapport_word(compteur, donnees)
    compteur.finaliser("04_ia.txt")
    if compteur.echecs:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
