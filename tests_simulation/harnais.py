# -*- coding: utf-8 -*-
"""
Harnais commun des tests de simulation ANA-STAT.abt.

Il construit, pour chaque indicateur, un petit jeu de données réaliste qui
respecte les colonnes attendues par le moteur de calcul, puis fournit des
utilitaires pour les tests de calcul, d'interface et d'export.
"""

from __future__ import annotations

import os
import random
import sys
from pathlib import Path

# Le mode hors écran doit être choisi avant l'import de PyQt6.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

RACINE_PROJET = Path(__file__).resolve().parents[1]
DOSSIER_SOURCE = RACINE_PROJET / "Donnée complet du projet"
DOSSIER_DONNEES = Path(__file__).resolve().parent / "donnees"
DOSSIER_RESULTATS = Path(__file__).resolve().parent / "resultats"
DOSSIER_RESULTATS.mkdir(parents=True, exist_ok=True)

if str(DOSSIER_SOURCE) not in sys.path:
    sys.path.insert(0, str(DOSSIER_SOURCE))

REGIONS = [
    "Kayes", "Koulikoro", "Sikasso", "Ségou", "Mopti", "Tombouctou", "Gao",
    "Kidal", "Taoudénit", "Ménaka", "Bougouni", "Dioïla", "Nioro", "Nara",
    "Kita", "Koutiala", "San", "Bandiagara", "Douentza", "Bamako",
]

MODULES = {
    "Démographie": "Demographie.demographie",
    "Santé": "Sante.sante",
    "Éducation": "Education.education",
    "Économie": "Economie.economie",
    "Agriculture": "Agriculture.agriculture",
    "Environnement": "Environnement.environnement",
    "Commerce": "Commerce.commerce",
    "Transport": "Transport.transport",
    "Prix": "Prix.prix",
    "Emploi et Social": "Emploi_social.emploi_social",
    "Sécurité": "Securite.securite_module",
}

FICHIERS_PRINCIPAUX = {
    "Démographie": "Demographie_regions.csv",
    "Santé": "Sante_regions.csv",
    "Éducation": "Education_regions.csv",
    "Économie": "Economie_regions.csv",
    "Agriculture": "Agriculture_regions.csv",
    "Environnement": "Environnement_regions.csv",
    "Commerce": "Commerce_regions.csv",
    "Transport": "Transport_regions.csv",
    "Prix": "Prix_produits.csv",
    "Emploi et Social": "Emploi_regions.csv",
    "Sécurité": "Securite_regions.csv",
}

CATEGORIES = {
    "Sexe": ["Hommes", "Femmes"],
    "Zone": ["Urbaine", "Rurale"],
    "Tranche d'âge": ["0-14", "15-29", "30-44", "45-64", "65+"],
    "Tranche d'âge (0-14, 15-64, 65+)": ["0-14", "15-64", "65+"],
    "Période": ["2018", "2019", "2020", "2021", "2022", "2023", "2024"],
    "Année": [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024],
    "Statut matrimonial": ["Marié", "Célibataire", "Veuf", "Divorcé", "Union libre"],
    "Matière": ["Mathématiques", "Français", "Anglais", "Histoire-Géographie",
                "Sciences naturelles", "Physique-Chimie", "Éducation civique"],
    "Culture": ["Mil", "Sorgho", "Riz", "Maïs", "Coton", "Arachide", "Niébé", "Fonio"],
    "Produit": ["Mil", "Riz", "Maïs", "Sorgho", "Niébé", "Arachide", "Huile", "Sucre"],
    "Marché": ["Bamako", "Ségou", "Sikasso", "Mopti", "Kayes", "Gao"],
    "Fonction": ["Alimentation", "Logement", "Transport", "Santé", "Éducation",
                 "Habillement", "Énergie", "Autres"],
    "Secteur": ["Primaire", "Secondaire", "Tertiaire", "Informel"],
    "Mode de transport": ["Route", "Rail", "Air", "Fluvial"],
    "Aéroport": ["Bamako-Modibo Keïta", "Ségou", "Mopti", "Gao", "Kayes"],
}

# Bornes (minimum, maximum, décimales) pour les colonnes numériques.
BORNES = {
    "Population": (200_000, 3_000_000, 0),
    "Superficie": (245, 120_760, 0),
    "Naissances": (10_000, 150_000, 0),
    "Population féminine 15-49 ans": (50_000, 700_000, 0),
    "Décès": (1_000, 30_000, 0),
    "Décès d'enfants -1 an": (500, 10_000, 0),
    "Naissances vivantes": (10_000, 150_000, 0),
    "Décès maternels": (10, 600, 0),
    "Espérance de vie (ans)": (55, 67, 1),
    "ISF": (4, 7, 2),
    "Descendance finale": (4, 7, 2),
    "Immigrants": (500, 50_000, 0),
    "Émigrants": (500, 50_000, 0),
    "Migrants internes": (1_000, 80_000, 0),
    "Migrants internationaux": (500, 30_000, 0),
    "Mariages": (1_000, 30_000, 0),
    "Divorces": (100, 5_000, 0),
    "Célibataires": (100_000, 1_000_000, 0),
    "Veufs / veuves": (5_000, 100_000, 0),
    "Population passée": (100_000, 2_000_000, 0),
    "Population récente": (150_000, 2_500_000, 0),
    "Écart (années)": (5, 10, 0),
    "Projection (+ années)": (5, 10, 0),
    "Ménages passés": (20_000, 300_000, 0),
    "Ménages récents": (25_000, 350_000, 0),
    "Naissances passées": (5_000, 100_000, 0),
    "Naissances récentes": (10_000, 150_000, 0),
    "Décès passés": (1_000, 30_000, 0),
    "Décès récents": (1_500, 40_000, 0),
    "Migration passée": (500, 30_000, 0),
    "Migration récente": (1_000, 50_000, 0),
    "Population début": (100_000, 2_000_000, 0),
    "Population fin": (150_000, 2_500_000, 0),
    "Âge": (0, 80, 0),
    "Effectif": (1_000, 500_000, 0),
    "Cas": (100, 250_000, 0),
    "Nouveaux cas": (50, 200_000, 0),
    "Cas existants": (20, 100_000, 0),
    "Vaccinés": (1_000, 500_000, 0),
    "Population cible": (10_000, 1_000_000, 0),
    "Décès infantiles": (100, 10_000, 0),
    "Cas de malnutrition": (100, 30_000, 0),
    "Hospitalisations": (50, 20_000, 0),
    "Consultations": (1_000, 300_000, 0),
    "Élèves": (10_000, 500_000, 0),
    "Inscriptions": (10_000, 550_000, 0),
    "Fréquentation": (8_000, 450_000, 0),
    "Admis": (500, 50_000, 0),
    "Candidats": (1_000, 80_000, 0),
    "Redoublants": (500, 60_000, 0),
    "Abandons": (100, 40_000, 0),
    "Transitions": (8_000, 400_000, 0),
    "Moyenne": (8.0, 16.5, 2),
    "Enseignants": (100, 15_000, 0),
    "Infrastructures": (10, 3_000, 0),
    "Alphabétisés": (20_000, 1_000_000, 0),
    "PIB": (200, 3_000, 1),
    "Inflation (%)": (1.0, 9.5, 1),
    "Valeur début": (200, 2_500, 1),
    "Valeur fin": (250, 3_000, 1),
    "Emplois": (20_000, 1_500_000, 0),
    "Chômeurs": (2_000, 250_000, 0),
    "Population active": (30_000, 2_000_000, 0),
    "Revenus": (100, 2_000, 1),
    "Dépenses": (100, 2_500, 1),
    "Consommation": (100, 2_200, 1),
    "Investissements": (20, 800, 1),
    "Entreprises": (500, 50_000, 0),
    "Commerce intérieur": (100, 2_000, 1),
    "Commerce extérieur": (100, 2_000, 1),
    "Importations": (50, 1_500, 1),
    "Exportations": (30, 1_200, 1),
    "Taux de pauvreté (%)": (10, 70, 1),
    "Indice d'inégalité": (0.25, 0.55, 2),
    "Production": (10_000, 1_500_000, 0),
    "Cheptel": (20_000, 2_000_000, 0),
    "Production halieutique": (500, 60_000, 0),
    "Production maraîchère": (1_000, 150_000, 0),
    "Production arboricole": (1_000, 200_000, 0),
    "Engrais utilisés": (100, 30_000, 0),
    "Superficie irriguée": (100, 30_000, 0),
    "Prix": (150, 4_500, 0),
    "Stocks": (1_000, 200_000, 0),
    "Indice de sécurité alimentaire": (25, 95, 1),
    "Production passée": (10_000, 1_200_000, 0),
    "Production récente": (15_000, 1_500_000, 0),
    "Température (°C)": (26.0, 32.0, 1),
    "Précipitations (mm)": (150, 1_000, 0),
    "Humidité (%)": (30, 85, 1),
    "Indice de qualité de l'air": (40, 130, 1),
    "Indice de qualité de l'eau": (35, 100, 1),
    "Surface déforestée (ha)": (100, 15_000, 0),
    "Surface reboisée (ha)": (50, 8_000, 0),
    "Indice de biodiversité": (0.25, 0.95, 2),
    "Surface touchée (ha)": (1_000, 150_000, 0),
    "Surface érodée (ha)": (100, 20_000, 0),
    "Déchets (tonnes)": (1_000, 300_000, 0),
    "Émissions (tonnes CO2)": (1_000, 500_000, 0),
    "Catastrophes": (0, 20, 0),
    "Indice climatique": (0.15, 0.9, 2),
    "Ventes": (10_000, 300_000, 0),
    "Achats": (5_000, 250_000, 0),
    "Chiffre d'affaires": (100, 5_000, 1),
    "PME/PMI": (100, 40_000, 0),
    "Marchés": (3, 150, 0),
    "Flux": (1_000, 500_000, 0),
    "Longueur (km)": (100, 3_500, 0),
    "Routes bitumées (km)": (20, 2_000, 0),
    "Nombre": (1, 100, 0),
    "Véhicules": (1_000, 200_000, 0),
    "Passagers": (10_000, 3_000_000, 0),
    "Tonnes": (1_000, 800_000, 0),
    "Voyageurs": (10_000, 1_000_000, 0),
    "Vols": (50, 10_000, 0),
    "Accidents": (5, 800, 0),
    "Blessés": (5, 1_200, 0),
    "Recettes (FCFA)": (1_000_000, 100_000_000, 0),
    "Montant (FCFA)": (500_000, 80_000_000, 0),
    "Coût (FCFA)": (500_000, 90_000_000, 0),
    "Trafic du mode": (100_000, 5_000_000, 0),
    "Trafic total": (200_000, 8_000_000, 0),
    "Trafic année N-1": (100_000, 5_000_000, 0),
    "Trafic année N": (110_000, 6_000_000, 0),
    "Prix (FCFA)": (150, 5_000, 0),
    "Prix période 1": (150, 4_000, 0),
    "Prix période 2": (160, 5_000, 0),
    "IPC": (100, 140, 1),
    "IPC début": (100, 125, 1),
    "IPC fin": (105, 140, 1),
    "Prix (FCFA/kg)": (150, 600, 0),
    "Prix (FCFA/litre)": (600, 1_200, 0),
    "Salaire": (50_000, 250_000, 0),
    "Indice des prix": (100, 140, 1),
    "Salaire nominal": (55_000, 300_000, 0),
    "Prix zone A": (150, 5_000, 0),
    "Prix zone B": (150, 5_500, 0),
    "Prix du produit": (150, 5_000, 0),
    "Prix de référence": (100, 4_500, 0),
    "Sous-employés": (2_000, 300_000, 0),
    "Salaire moyen": (50_000, 250_000, 0),
    "Indicateur": (1, 100, 1),
    "Bénéficiaires": (1_000, 600_000, 0),
    "Retraités": (500, 120_000, 0),
    "Population en situation de handicap": (500, 80_000, 0),
    "Jeunes en emploi": (10_000, 700_000, 0),
    "Femmes en emploi": (10_000, 700_000, 0),
    "Vols": (10, 5_000, 0),
    "Cambriolages": (5, 2_000, 0),
    "Incendies": (1, 1_000, 0),
    "Indice de risque": (0.1, 0.95, 2),
    "Interventions": (20, 2_000, 0),
    "Incidents": (10, 3_000, 0),
}


def _valeur_numerique(colonne: str, position: int, total: int) -> float:
    """Produit une valeur réaliste et déterministe pour une colonne numérique."""
    minimum, maximum, decimales = BORNES.get(colonne, (10, 10_000, 0))
    if colonne == "Âge":
        return float(position * 5)
    fraction = position / max(total - 1, 1)
    base = minimum + (maximum - minimum) * fraction
    # Variation reproductible autour de la tendance.
    base *= 1 + (((position * 37) % 11) - 5) / 100
    base = max(minimum, min(maximum, base))
    return round(base, decimales)


def _liste_categorielle(colonne: str, total: int) -> list:
    if colonne in ("Catégorie", "Région"):
        return [REGIONS[i % len(REGIONS)] for i in range(total)]
    valeurs = CATEGORIES.get(colonne, [f"Modalité {i + 1}" for i in range(total)])
    return [valeurs[i % len(valeurs)] for i in range(total)]


def creer_entree_indicateur(config: dict) -> "pd.DataFrame":
    """Construit un DataFrame d'entrée réaliste pour un indicateur donné."""
    import pandas as pd

    colonnes = list(config["colonnes"])
    famille = config.get("famille")
    if famille in ("moyenne_simple", "moyenne_ponderee", "mediane_ponderee"):
        total = 17 if "Âge" in colonnes else 20
    elif famille in ("masculinite", "dependance"):
        total = 6
    elif colonnes and colonnes[0] in ("Sexe", "Tranche d'âge"):
        total = 20
    else:
        total = 20

    donnees = {}
    for index, colonne in enumerate(colonnes):
        if colonne in ("Catégorie", "Région"):
            donnees[colonne] = _liste_categorielle(colonne, total)
        elif colonne in CATEGORIES or colonne in (
            "Sexe", "Zone", "Tranche d'âge", "Tranche d'âge (0-14, 15-64, 65+)",
            "Période", "Année", "Statut matrimonial", "Matière", "Culture",
            "Produit", "Marché", "Fonction", "Secteur", "Mode de transport", "Aéroport",
        ):
            donnees[colonne] = _liste_categorielle(colonne, total)
        else:
            donnees[colonne] = [_valeur_numerique(colonne, i, total) for i in range(total)]

    df = pd.DataFrame(donnees)

    # --- Cohérence des principaux couples de colonnes ---
    if "Population" in df.columns:
        df["Population"] = df["Population"].clip(lower=200_000)
        if "Naissances" in df.columns:
            df["Naissances"] = (df["Population"] * 0.045).round()
        if "Naissances vivantes" in df.columns:
            df["Naissances vivantes"] = (df["Population"] * 0.045).round()
        if "Décès" in df.columns:
            df["Décès"] = (df["Population"] * 0.0095).round()
        if "Population féminine 15-49 ans" in df.columns:
            df["Population féminine 15-49 ans"] = (df["Population"] * 0.225).round()
        if "Population active" in df.columns:
            df["Population active"] = (df["Population"] * 0.46).round()
        if "Élèves" in df.columns:
            df["Élèves"] = (df["Population"] * 0.24).round()
        if "Alphabétisés" in df.columns:
            df["Alphabétisés"] = (df["Population"] * 0.42).round()
        if "Véhicules" in df.columns:
            df["Véhicules"] = (df["Population"] * 0.03).round()

    if "Naissances vivantes" in df.columns:
        if "Décès d'enfants -1 an" in df.columns:
            df["Décès d'enfants -1 an"] = (df["Naissances vivantes"] * 0.05).round()
        if "Décès infantiles" in df.columns:
            df["Décès infantiles"] = (df["Naissances vivantes"] * 0.05).round()
        if "Décès maternels" in df.columns:
            df["Décès maternels"] = (df["Naissances vivantes"] * 0.002).round()

    if "Population active" in df.columns:
        if "Chômeurs" in df.columns:
            df["Chômeurs"] = (df["Population active"] * 0.12).round()
        if "Emplois" in df.columns:
            df["Emplois"] = (df["Population active"] - df["Chômeurs"]).round()
        if "Sous-employés" in df.columns:
            df["Sous-employés"] = (df["Population active"] * 0.08).round()

    if "Élèves" in df.columns:
        if "Inscriptions" in df.columns:
            df["Inscriptions"] = (df["Élèves"] * 1.02).round()
        if "Fréquentation" in df.columns:
            df["Fréquentation"] = (df["Élèves"] * 0.9).round()
        if "Redoublants" in df.columns:
            df["Redoublants"] = (df["Élèves"] * 0.1).round()
        if "Abandons" in df.columns:
            df["Abandons"] = (df["Élèves"] * 0.05).round()
        if "Transitions" in df.columns:
            df["Transitions"] = (df["Élèves"] * 0.85).round()
        if "Candidats" in df.columns:
            df["Candidats"] = (df["Élèves"] * 0.12).round()
        if "Admis" in df.columns:
            df["Admis"] = (df["Candidats"] * 0.7).round() if "Candidats" in df.columns else (df["Élèves"] * 0.08).round()
        if "Enseignants" in df.columns:
            df["Enseignants"] = (df["Élèves"] / 45).round()

    if "Production" in df.columns and "Superficie" in df.columns:
        df["Superficie"] = (df["Production"] / 1.6).round()
        df["Superficie"] = df["Superficie"].clip(lower=1)
    if "Production" in df.columns:
        for col in ("Production passée", "Production récente"):
            if col in df.columns:
                df["Production passée"] = (df["Production"] * 0.85).round()
                df["Production récente"] = df["Production"].round()

    if "Prix période 1" in df.columns and "Prix période 2" in df.columns:
        df["Prix période 1"] = df["Prix période 1"].clip(lower=1)
        df["Prix période 2"] = (df["Prix période 1"] * 1.12).round()
    if "IPC début" in df.columns and "IPC fin" in df.columns:
        df["IPC début"] = df["IPC début"].clip(lower=1)
        df["IPC fin"] = (df["IPC début"] * 1.08).round(1)
    if "Valeur début" in df.columns and "Valeur fin" in df.columns:
        df["Valeur début"] = df["Valeur début"].clip(lower=1)
        df["Valeur fin"] = (df["Valeur début"] * 1.25).round(1)
    if "Population début" in df.columns and "Population fin" in df.columns:
        df["Population début"] = df["Population début"].clip(lower=1)
        df["Population fin"] = (df["Population début"] * 1.3).round()
    if "Trafic année N-1" in df.columns and "Trafic année N" in df.columns:
        df["Trafic année N-1"] = df["Trafic année N-1"].clip(lower=1)
        df["Trafic année N"] = (df["Trafic année N-1"] * 1.08).round()
    if "Trafic du mode" in df.columns and "Trafic total" in df.columns:
        df["Trafic du mode"] = df["Trafic du mode"].clip(lower=1)
        df["Trafic total"] = (df["Trafic du mode"] * 1.5).round()

    # Projections : passé -> récent en croissance, écart et horizon positifs.
    for passe, recent in (
        ("Population passée", "Population récente"),
        ("Ménages passés", "Ménages récents"),
        ("Naissances passées", "Naissances récentes"),
        ("Décès passés", "Décès récents"),
        ("Migration passée", "Migration récente"),
        ("Production passée", "Production récente"),
    ):
        if passe in df.columns and recent in df.columns:
            df[passe] = df[passe].clip(lower=1)
            df[recent] = (df[passe] * 1.25).round()
    for colonne in ("Écart (années)", "Projection (+ années)"):
        if colonne in df.columns:
            df[colonne] = 10

    return df


def ajouter_colonnes_numeriques(df, config: dict):
    """Ajoute les colonnes '__num' attendues par le moteur générique."""
    import pandas as pd

    df = df.copy()
    for colonne in config["colonnes"]:
        if colonne in df.columns:
            df[colonne + "__num"] = pd.to_numeric(df[colonne], errors="coerce")
    return df


def charger_module(nom_domaine: str):
    import importlib

    return importlib.import_module(MODULES[nom_domaine])


def trouver_fonction_calcul(nom_domaine: str):
    module = charger_module(nom_domaine)
    if nom_domaine == "Démographie":
        return module.calculer_selon_famille
    from ModuleGenerique.module_generique import calculer_selon_famille

    return calculer_selon_famille


def charger_configs() -> dict:
    """Retourne {domaine: {"categories": ..., "indicateurs": ...}}."""
    resultat = {}
    for domaine, chemin in MODULES.items():
        module = charger_module(domaine)
        resultat[domaine] = {
            "module": module,
            "categories": getattr(module, "CATEGORIES_ANALYSES", {}),
            "indicateurs": getattr(module, "INDICATEURS_CONFIG", {}),
        }
    return resultat


def lire_csv_simulation(nom_fichier: str):
    import pandas as pd

    chemin = DOSSIER_DONNEES / nom_fichier
    return pd.read_csv(chemin, encoding="utf-8-sig")


def ecrire_rapport(nom_fichier: str, lignes: list[str]) -> Path:
    chemin = DOSSIER_RESULTATS / nom_fichier
    chemin.write_text("\n".join(lignes), encoding="utf-8")
    return chemin


class CompteurResultats:
    """Petit compteur PASS/FAIL/AVERTISSEMENT avec journal lisible."""

    def __init__(self, titre: str):
        self.titre = titre
        self.reussis = 0
        self.echecs = 0
        self.avertissements = 0
        self.lignes = [f"=== {titre} ===", ""]

    def ok(self, message: str) -> None:
        self.reussis += 1
        self.lignes.append(f"[OK]   {message}")

    def echec(self, message: str, detail: str = "") -> None:
        self.echecs += 1
        self.lignes.append(f"[ECHEC] {message}")
        if detail:
            for ligne in detail.strip().splitlines():
                self.lignes.append(f"        {ligne}")

    def avertissement(self, message: str, detail: str = "") -> None:
        self.avertissements += 1
        self.lignes.append(f"[ATTENTION] {message}")
        if detail:
            for ligne in detail.strip().splitlines():
                self.lignes.append(f"        {ligne}")

    def finaliser(self, nom_fichier: str) -> Path:
        self.lignes.append("")
        self.lignes.append(
            f"Résumé : {self.reussis} réussis, {self.echecs} échecs, "
            f"{self.avertissements} avertissements."
        )
        chemin = ecrire_rapport(nom_fichier, self.lignes)
        print("\n".join(self.lignes[-8:]))
        print(f"Rapport écrit : {chemin}")
        return chemin


def installer_application():
    """Crée l'application Qt unique utilisée par les tests."""
    from PyQt6.QtWidgets import QApplication

    application = QApplication.instance()
    if application is None:
        application = QApplication([])
    return application
