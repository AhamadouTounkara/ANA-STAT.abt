# -*- coding: utf-8 -*-
"""
Génère des jeux de données de simulation réalistes pour tester ANA-STAT.abt.

Les données sont fictives mais construites avec des ordres de grandeur plausibles
pour le Mali (populations, taux de natalité, prix, etc.). Elles couvrent les
11 domaines du logiciel et les 20 régions utilisées par la carte SIG.

Usage :
    .venv\Scripts\python.exe tests_simulation\generer_donnees.py
"""

from __future__ import annotations

import random
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parent
DOSSIER_DONNEES = RACINE / "donnees"
GRAINE = 2026
random.seed(GRAINE)

# Les 20 régions du découpage utilisé par le SIG (avec population et superficie plausibles).
REGIONS = [
    ("Kayes", 2_000_000, 120_760),
    ("Koulikoro", 2_300_000, 95_848),
    ("Sikasso", 2_900_000, 70_280),
    ("Ségou", 2_500_000, 64_947),
    ("Mopti", 2_200_000, 79_017),
    ("Tombouctou", 800_000, 496_611),
    ("Gao", 700_000, 170_572),
    ("Kidal", 70_000, 151_430),
    ("Taoudénit", 40_000, 323_326),
    ("Ménaka", 80_000, 81_750),
    ("Bougouni", 1_400_000, 20_000),
    ("Dioïla", 800_000, 12_000),
    ("Nioro", 700_000, 15_000),
    ("Nara", 350_000, 12_000),
    ("Kita", 600_000, 35_000),
    ("Koutiala", 1_000_000, 15_000),
    ("San", 700_000, 15_000),
    ("Bandiagara", 600_000, 12_000),
    ("Douentza", 350_000, 25_000),
    ("Bamako", 2_800_000, 245),
]

NOMS_REGIONS = [r[0] for r in REGIONS]
POPULATIONS = {r[0]: r[1] for r in REGIONS}
SUPERFICIES = {r[0]: r[2] for r in REGIONS}


def jitter(valeur: float, amplitude: float = 0.08) -> float:
    """Ajoute une petite variation réaliste autour d'une valeur."""
    return valeur * (1 + random.uniform(-amplitude, amplitude))


def arrondi(valeur: float, decimales: int = 0) -> float | int:
    valeur = round(float(valeur), decimales)
    return int(valeur) if decimales == 0 else valeur


def base_region() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Région": NOMS_REGIONS,
            "Population": [POPULATIONS[r] for r in NOMS_REGIONS],
            "Superficie": [SUPERFICIES[r] for r in NOMS_REGIONS],
        }
    )


def enregistrer(df: pd.DataFrame, nom: str) -> None:
    """Enregistre un jeu de données en CSV (UTF-8 BOM) et en Excel."""
    DOSSIER_DONNEES.mkdir(parents=True, exist_ok=True)
    csv = DOSSIER_DONNEES / f"{nom}.csv"
    xlsx = DOSSIER_DONNEES / f"{nom}.xlsx"
    df.to_csv(csv, index=False, encoding="utf-8-sig")
    df.to_excel(xlsx, index=False)
    print(f"  {nom}: {len(df)} lignes x {len(df.columns)} colonnes")


# ---------------------------------------------------------------------------
# 1. Démographie
# ---------------------------------------------------------------------------
def generer_demographie() -> None:
    print("Démographie")
    df = base_region()
    df["Naissances"] = [arrondi(jitter(p * 0.045)) for p in df["Population"]]
    df["Population féminine 15-49 ans"] = [arrondi(jitter(p * 0.225)) for p in df["Population"]]
    df["Décès"] = [arrondi(jitter(p * 0.0095)) for p in df["Population"]]
    df["Décès d'enfants -1 an"] = [arrondi(jitter(n * 0.055)) for n in df["Naissances"]]
    df["Naissances vivantes"] = df["Naissances"]
    df["Décès maternels"] = [arrondi(jitter(n * 0.0022)) for n in df["Naissances"]]
    df["Espérance de vie (ans)"] = [arrondi(random.uniform(55.0, 67.0), 1) for _ in df.index]
    df["ISF"] = [arrondi(random.uniform(4.2, 6.7), 2) for _ in df.index]
    df["Descendance finale"] = [arrondi(random.uniform(4.0, 6.5), 2) for _ in df.index]
    df["Immigrants"] = [arrondi(jitter(p * 0.004)) for p in df["Population"]]
    df["Émigrants"] = [arrondi(jitter(p * 0.0035)) for p in df["Population"]]
    df["Migrants internes"] = [arrondi(jitter(p * 0.006)) for p in df["Population"]]
    df["Migrants internationaux"] = [arrondi(jitter(p * 0.002)) for p in df["Population"]]
    df["Mariages"] = [arrondi(jitter(p * 0.008)) for p in df["Population"]]
    df["Divorces"] = [arrondi(jitter(p * 0.001)) for p in df["Population"]]
    df["Célibataires"] = [arrondi(jitter(p * 0.38)) for p in df["Population"]]
    df["Veufs / veuves"] = [arrondi(jitter(p * 0.032)) for p in df["Population"]]
    df["Population passée"] = [arrondi(p / random.uniform(1.25, 1.42)) for p in df["Population"]]
    df["Population récente"] = df["Population"]
    df["Écart (années)"] = 10
    df["Projection (+ années)"] = 10
    df["Ménages passés"] = [arrondi(p / 8.2) for p in df["Population passée"]]
    df["Ménages récents"] = [arrondi(p / 7.1) for p in df["Population"]]
    df["Naissances passées"] = [arrondi(n * 0.78) for n in df["Naissances"]]
    df["Naissances récentes"] = df["Naissances"]
    df["Décès passés"] = [arrondi(d * 0.80) for d in df["Décès"]]
    df["Décès récents"] = df["Décès"]
    df["Migration passée"] = [arrondi(m * 0.65) for m in df["Migrants internes"]]
    df["Migration récente"] = df["Migrants internes"]
    df["Population début"] = df["Population passée"]
    df["Population fin"] = df["Population"]
    enregistrer(df, "Demographie_regions")

    lignes = []
    tranches = [
        ("0-14", "0-14", 0.47),
        ("15-29", "15-64", 0.27),
        ("30-44", "15-64", 0.15),
        ("45-64", "15-64", 0.07),
        ("65+", "65+", 0.04),
    ]
    for region, population, _ in REGIONS:
        for sexe in ("Hommes", "Femmes"):
            for tranche, tranche_legal, part in tranches:
                effectif = arrondi(population * part * (0.505 if sexe == "Hommes" else 0.495), 0)
                lignes.append(
                    {
                        "Région": region,
                        "Sexe": sexe,
                        "Tranche d'âge": tranche,
                        "Tranche d'âge (0-14, 15-64, 65+)": tranche_legal,
                        "Population": effectif,
                        "Décès": arrondi(effectif * (0.002 if tranche == "0-14" else 0.011)),
                        "Naissances": arrondi(effectif * 0.03) if tranche == "15-29" and sexe == "Femmes" else 0,
                        "ISF": arrondi(random.uniform(4.0, 6.8), 2) if sexe == "Femmes" else 0,
                    }
                )
    structure = pd.DataFrame(lignes)
    enregistrer(structure, "Demographie_structure")


# ---------------------------------------------------------------------------
# 2. Santé
# ---------------------------------------------------------------------------
def generer_sante() -> None:
    print("Santé")
    df = base_region()
    df.insert(1, "Maladie", "Toutes causes")
    df["Cas"] = [arrondi(jitter(p * 0.018)) for p in df["Population"]]
    df["Décès"] = [arrondi(c * random.uniform(0.012, 0.035)) for c in df["Cas"]]
    df["Nouveaux cas"] = [arrondi(c * random.uniform(0.55, 0.8)) for c in df["Cas"]]
    df["Cas existants"] = [arrondi(c * random.uniform(0.25, 0.45)) for c in df["Cas"]]
    df["Population cible"] = [arrondi(p * 0.18) for p in df["Population"]]
    df["Vaccinés"] = [arrondi(cible * random.uniform(0.55, 0.92)) for cible in df["Population cible"]]
    df["Décès maternels"] = [arrondi(p * 0.000045) for p in df["Population"]]
    df["Naissances vivantes"] = [arrondi(p * 0.045) for p in df["Population"]]
    df["Décès infantiles"] = [arrondi(n * 0.05) for n in df["Naissances vivantes"]]
    df["Cas de malnutrition"] = [arrondi(p * 0.004) for p in df["Population"]]
    df["Hospitalisations"] = [arrondi(c * 0.08) for c in df["Cas"]]
    df["Consultations"] = [arrondi(p * 0.12) for p in df["Population"]]
    enregistrer(df, "Sante_regions")

    maladies = [
        ("Paludisme", 0.42),
        ("Tuberculose", 0.05),
        ("VIH/SIDA", 0.03),
        ("Diarrhée", 0.09),
        ("Infection respiratoire aiguë", 0.15),
        ("Rougeole", 0.03),
        ("Tétanos", 0.01),
        ("Malnutrition aiguë", 0.07),
        ("Anémie", 0.09),
        ("Hypertension artérielle", 0.06),
    ]
    population_nationale = sum(POPULATIONS.values())
    lignes = []
    for maladie, part in maladies:
        cas = arrondi(population_nationale * part * 0.018)
        cible = arrondi(population_nationale * part * 1.5)
        lignes.append(
            {
                "Maladie": maladie,
                "Population": arrondi(population_nationale * part),
                "Cas": cas,
                "Décès": arrondi(cas * random.uniform(0.01, 0.08)),
                "Nouveaux cas": arrondi(cas * 0.7),
                "Cas existants": arrondi(cas * 0.3),
                "Population cible": cible,
                "Vaccinés": arrondi(cible * random.uniform(0.4, 0.9)),
                "Décès maternels": 0,
                "Naissances vivantes": 0,
                "Décès infantiles": 0,
                "Cas de malnutrition": arrondi(cas * 0.1) if "nutri" in maladie.lower() else 0,
                "Hospitalisations": arrondi(cas * 0.08),
                "Consultations": arrondi(cas * 1.4),
            }
        )
    enregistrer(pd.DataFrame(lignes), "Sante_pathologies")


# ---------------------------------------------------------------------------
# 3. Éducation
# ---------------------------------------------------------------------------
def generer_education() -> None:
    print("Éducation")
    df = base_region()
    df["Population"] = df["Population"]
    df["Élèves"] = [arrondi(p * random.uniform(0.20, 0.27)) for p in df["Population"]]
    df["Inscriptions"] = [arrondi(e * random.uniform(0.92, 1.05)) for e in df["Élèves"]]
    df["Fréquentation"] = [arrondi(e * random.uniform(0.82, 0.96)) for e in df["Élèves"]]
    df["Candidats"] = [arrondi(e * 0.11) for e in df["Élèves"]]
    df["Admis"] = [arrondi(c * random.uniform(0.55, 0.86)) for c in df["Candidats"]]
    df["Redoublants"] = [arrondi(e * random.uniform(0.05, 0.14)) for e in df["Élèves"]]
    df["Abandons"] = [arrondi(e * random.uniform(0.02, 0.08)) for e in df["Élèves"]]
    df["Transitions"] = [arrondi(e * random.uniform(0.70, 0.92)) for e in df["Élèves"]]
    df["Enseignants"] = [max(20, arrondi(e / random.uniform(35, 55))) for e in df["Élèves"]]
    df["Infrastructures"] = [max(10, arrondi(e / random.uniform(120, 220))) for e in df["Élèves"]]
    df["Alphabétisés"] = [arrondi(p * random.uniform(0.22, 0.55)) for p in df["Population"]]
    enregistrer(df, "Education_regions")

    matieres = [
        ("Mathématiques", 11.2), ("Français", 12.4), ("Anglais", 10.8),
        ("Histoire-Géographie", 12.0), ("Sciences naturelles", 11.6),
        ("Physique-Chimie", 10.4), ("Éducation civique", 13.1),
    ]
    lignes = []
    for matiere, moyenne in matieres:
        eleves = arrondi(sum(POPULATIONS.values()) * 0.06)
        candidats = arrondi(eleves * 0.12)
        lignes.append(
            {
                "Matière": matiere,
                "Moyenne": arrondi(jitter(moyenne, 0.06), 2),
                "Élèves": eleves,
                "Candidats": candidats,
                "Admis": arrondi(candidats * random.uniform(0.6, 0.9)),
            }
        )
    enregistrer(pd.DataFrame(lignes), "Education_matieres")


# ---------------------------------------------------------------------------
# 4. Économie
# ---------------------------------------------------------------------------
def generer_economie() -> None:
    print("Économie")
    df = base_region()
    df["PIB"] = [arrondi(p * random.uniform(0.45, 0.75), 1) for p in df["Population"]]
    df["Inflation (%)"] = [arrondi(random.uniform(1.2, 9.5), 1) for _ in df.index]
    df["Valeur début"] = [arrondi(v * random.uniform(0.78, 0.92), 1) for v in df["PIB"]]
    df["Valeur fin"] = df["PIB"]
    df["Population active"] = [arrondi(p * random.uniform(0.40, 0.52)) for p in df["Population"]]
    df["Emplois"] = [arrondi(a * random.uniform(0.82, 0.94)) for a in df["Population active"]]
    df["Chômeurs"] = df["Population active"] - df["Emplois"]
    df["Revenus"] = [arrondi(v * random.uniform(0.55, 0.75), 1) for v in df["PIB"]]
    df["Dépenses"] = [arrondi(v * random.uniform(0.60, 0.85), 1) for v in df["PIB"]]
    df["Consommation"] = [arrondi(v * random.uniform(0.55, 0.80), 1) for v in df["PIB"]]
    df["Investissements"] = [arrondi(v * random.uniform(0.15, 0.28), 1) for v in df["PIB"]]
    df["Entreprises"] = [arrondi(p / random.uniform(80, 180)) for p in df["Population"]]
    df["Commerce intérieur"] = [arrondi(v * random.uniform(0.35, 0.55), 1) for v in df["PIB"]]
    df["Commerce extérieur"] = [arrondi(v * random.uniform(0.25, 0.45), 1) for v in df["PIB"]]
    df["Importations"] = [arrondi(v * random.uniform(0.18, 0.32), 1) for v in df["PIB"]]
    df["Exportations"] = [arrondi(v * random.uniform(0.12, 0.25), 1) for v in df["PIB"]]
    df["Taux de pauvreté (%)"] = [arrondi(random.uniform(18, 68), 1) for _ in df.index]
    df["Indice d'inégalité"] = [arrondi(random.uniform(0.28, 0.52), 2) for _ in df.index]
    enregistrer(df, "Economie_regions")


# ---------------------------------------------------------------------------
# 5. Agriculture
# ---------------------------------------------------------------------------
def generer_agriculture() -> None:
    print("Agriculture")
    df = base_region()
    df.insert(1, "Culture", "Toutes cultures")
    df["Production"] = [arrondi(p * random.uniform(0.35, 0.65)) for p in df["Population"]]
    df["Superficie"] = [arrondi(p * random.uniform(0.20, 0.40)) for p in df["Population"]]
    df["Cheptel"] = [arrondi(p * random.uniform(0.25, 0.55)) for p in df["Population"]]
    df["Production halieutique"] = [arrondi(p * random.uniform(0.004, 0.012)) for p in df["Population"]]
    df["Production maraîchère"] = [arrondi(p * random.uniform(0.01, 0.025)) for p in df["Population"]]
    df["Production arboricole"] = [arrondi(p * random.uniform(0.015, 0.04)) for p in df["Population"]]
    df["Engrais utilisés"] = [arrondi(s * random.uniform(0.2, 0.6)) for s in df["Superficie"]]
    df["Superficie irriguée"] = [arrondi(s * random.uniform(0.03, 0.12)) for s in df["Superficie"]]
    df["Prix"] = [arrondi(random.uniform(170, 330)) for _ in df.index]
    df["Stocks"] = [arrondi(prod * random.uniform(0.08, 0.22)) for prod in df["Production"]]
    df["Indice de sécurité alimentaire"] = [arrondi(random.uniform(35, 88), 1) for _ in df.index]
    df["Production récente"] = df["Production"]
    df["Production passée"] = [arrondi(p * random.uniform(0.72, 0.88)) for p in df["Production"]]
    df["Écart (années)"] = 10
    df["Projection (+ années)"] = 10
    enregistrer(df, "Agriculture_regions")

    cultures = [
        ("Mil", 0.28, 210), ("Sorgho", 0.22, 195), ("Riz", 0.18, 300),
        ("Maïs", 0.12, 185), ("Coton", 0.10, 275), ("Arachide", 0.06, 320),
        ("Niébé", 0.03, 350), ("Fonio", 0.01, 400),
    ]
    production_totale = 8_500_000
    lignes = []
    for culture, part, prix in cultures:
        production = arrondi(production_totale * part)
        superficie = arrondi(production / random.uniform(1.1, 2.8))
        lignes.append(
            {
                "Culture": culture,
                "Production": production,
                "Superficie": superficie,
                "Prix": prix,
                "Stocks": arrondi(production * random.uniform(0.05, 0.18)),
                "Production passée": arrondi(production * random.uniform(0.72, 0.9)),
                "Production récente": production,
                "Écart (années)": 10,
                "Projection (+ années)": 10,
            }
        )
    enregistrer(pd.DataFrame(lignes), "Agriculture_cultures")


# ---------------------------------------------------------------------------
# 6. Environnement
# ---------------------------------------------------------------------------
def generer_environnement() -> None:
    print("Environnement")
    df = base_region()
    df["Température (°C)"] = [arrondi(random.uniform(27.0, 31.0), 1) for _ in df.index]
    df["Précipitations (mm)"] = [arrondi(random.uniform(180, 950)) for _ in df.index]
    df["Humidité (%)"] = [arrondi(random.uniform(32, 78), 1) for _ in df.index]
    df["Indice de qualité de l'air"] = [arrondi(random.uniform(45, 125), 1) for _ in df.index]
    df["Indice de qualité de l'eau"] = [arrondi(random.uniform(40, 95), 1) for _ in df.index]
    df["Surface déforestée (ha)"] = [arrondi(random.uniform(150, 12000)) for _ in df.index]
    df["Surface reboisée (ha)"] = [arrondi(random.uniform(80, 6000)) for _ in df.index]
    df["Indice de biodiversité"] = [arrondi(random.uniform(0.30, 0.88), 2) for _ in df.index]
    df["Surface touchée (ha)"] = [arrondi(random.uniform(5000, 120000)) for _ in df.index]
    df["Surface érodée (ha)"] = [arrondi(random.uniform(100, 15000)) for _ in df.index]
    df["Déchets (tonnes)"] = [arrondi(p * random.uniform(0.08, 0.22)) for p in df["Population"]]
    df["Émissions (tonnes CO2)"] = [arrondi(p * random.uniform(0.12, 0.35)) for p in df["Population"]]
    df["Catastrophes"] = [random.randint(0, 9) for _ in df.index]
    df["Indice climatique"] = [arrondi(random.uniform(0.20, 0.85), 2) for _ in df.index]
    enregistrer(df, "Environnement_regions")


# ---------------------------------------------------------------------------
# 7. Commerce
# ---------------------------------------------------------------------------
def generer_commerce() -> None:
    print("Commerce")
    df = base_region()
    df["Commerce intérieur"] = [arrondi(p * random.uniform(0.35, 0.6), 1) for p in df["Population"]]
    df["Commerce extérieur"] = [arrondi(p * random.uniform(0.25, 0.5), 1) for p in df["Population"]]
    df["Importations"] = [arrondi(p * random.uniform(0.18, 0.35), 1) for p in df["Population"]]
    df["Exportations"] = [arrondi(p * random.uniform(0.12, 0.28), 1) for p in df["Population"]]
    df["Chiffre d'affaires"] = [arrondi(p * random.uniform(0.15, 0.38), 1) for p in df["Population"]]
    df["Entreprises"] = [arrondi(p / random.uniform(90, 200)) for p in df["Population"]]
    df["PME/PMI"] = [arrondi(e * random.uniform(0.75, 0.95)) for e in df["Entreprises"]]
    df["Marchés"] = [max(3, arrondi(p / random.uniform(30000, 80000))) for p in df["Population"]]
    df["Stocks"] = [arrondi(p * random.uniform(0.01, 0.05)) for p in df["Population"]]
    df["Flux"] = [arrondi(p * random.uniform(0.05, 0.18)) for p in df["Population"]]
    enregistrer(df, "Commerce_regions")

    produits = [
        ("Mil", "Céréales", 250), ("Riz", "Céréales", 325), ("Maïs", "Céréales", 200),
        ("Sucre", "Produits alimentaires", 650), ("Huile", "Produits alimentaires", 900),
        ("Savon", "Hygiène", 350), ("Ciment", "Matériaux", 4500), ("Thé", "Boissons", 2500),
    ]
    lignes = []
    for produit, secteur, prix in produits:
        ventes = arrondi(random.uniform(20000, 250000))
        achats = arrondi(ventes * random.uniform(0.55, 0.85))
        lignes.append(
            {
                "Produit": produit,
                "Secteur": secteur,
                "Prix": prix,
                "Ventes": ventes,
                "Achats": achats,
                "Stocks": arrondi(ventes * random.uniform(0.08, 0.25)),
                "Chiffre d'affaires": arrondi(ventes * prix / 1_000_000, 1),
            }
        )
    enregistrer(pd.DataFrame(lignes), "Commerce_produits")


# ---------------------------------------------------------------------------
# 8. Transport
# ---------------------------------------------------------------------------
def generer_transport() -> None:
    print("Transport")
    df = base_region()
    df["Longueur (km)"] = [arrondi(random.uniform(250, 3200)) for _ in df.index]
    df["Routes bitumées (km)"] = [arrondi(l * random.uniform(0.12, 0.55)) for l in df["Longueur (km)"]]
    df["Véhicules"] = [arrondi(p * random.uniform(0.015, 0.055)) for p in df["Population"]]
    df["Passagers"] = [arrondi(p * random.uniform(0.8, 2.5)) for p in df["Population"]]
    df["Tonnes"] = [arrondi(p * random.uniform(0.15, 0.5)) for p in df["Population"]]
    df["Accidents"] = [max(5, arrondi(p / random.uniform(8000, 25000))) for p in df["Population"]]
    df["Blessés"] = [arrondi(a * random.uniform(1.0, 2.5)) for a in df["Accidents"]]
    df["Décès"] = [max(0, arrondi(a * random.uniform(0.05, 0.18))) for a in df["Accidents"]]
    df["Recettes (FCFA)"] = [arrondi(p * random.uniform(800, 2200)) for p in df["Population"]]
    df["Montant (FCFA)"] = [arrondi(p * random.uniform(400, 1500)) for p in df["Population"]]
    df["Coût (FCFA)"] = [arrondi(p * random.uniform(500, 1800)) for p in df["Population"]]
    df["Trafic année N-1"] = [arrondi(p * random.uniform(0.7, 1.3)) for p in df["Population"]]
    df["Trafic année N"] = [arrondi(t * random.uniform(1.01, 1.15)) for t in df["Trafic année N-1"]]
    enregistrer(df, "Transport_regions")

    modes = [
        ("Route", "Transport routier", 0.72),
        ("Rail", "Transport ferroviaire", 0.08),
        ("Air", "Transport aérien", 0.05),
        ("Fluvial", "Transport fluvial", 0.15),
    ]
    trafic_total = 12_000_000
    lignes = []
    for mode, categorie, part in modes:
        trafic = arrondi(trafic_total * part)
        lignes.append(
            {
                "Mode de transport": mode,
                "Catégorie": categorie,
                "Trafic du mode": trafic,
                "Trafic total": trafic_total,
                "Passagers": arrondi(trafic * random.uniform(1.2, 2.0)),
                "Tonnes": arrondi(trafic * random.uniform(0.1, 0.4)),
                "Véhicules": arrondi(trafic * random.uniform(0.01, 0.04)),
                "Voyageurs": arrondi(trafic * random.uniform(0.3, 0.8)),
                "Vols": arrondi(trafic * random.uniform(0.001, 0.006)),
                "Aéroport": "Bamako-Modibo Keïta" if mode == "Air" else "",
            }
        )
    enregistrer(pd.DataFrame(lignes), "Transport_modes")


# ---------------------------------------------------------------------------
# 9. Prix
# ---------------------------------------------------------------------------
def generer_prix() -> None:
    print("Prix")
    produits = [
        ("Mil", "Céréales", 250, 210, 290),
        ("Riz", "Céréales", 325, 280, 370),
        ("Maïs", "Céréales", 200, 170, 240),
        ("Sorgho", "Céréales", 220, 185, 260),
        ("Niébé", "Légumineuses", 400, 350, 460),
        ("Arachide", "Légumineuses", 450, 390, 520),
        ("Huile", "Produits alimentaires", 900, 800, 1050),
        ("Sucre", "Produits alimentaires", 650, 580, 720),
    ]
    marches = [
        ("Bamako", 1.00), ("Ségou", 0.94), ("Sikasso", 0.92),
        ("Mopti", 0.98), ("Kayes", 0.96), ("Gao", 1.08),
    ]
    annees = [2022, 2023, 2024]
    lignes = []
    for produit, categorie, prix_base, prix_min, prix_max in produits:
        for marche, coefficient in marches:
            for annee in annees:
                variation = 1 + (annee - 2022) * random.uniform(0.02, 0.07)
                prix = arrondi(prix_base * coefficient * variation)
                prix = max(prix_min, min(prix_max, prix))
                ipc = arrondi(100 + (annee - 2022) * random.uniform(2, 6), 1)
                lignes.append(
                    {
                        "Produit": produit,
                        "Catégorie": categorie,
                        "Marché": marche,
                        "Année": annee,
                        "Prix (FCFA)": prix,
                        "Prix (FCFA/kg)": prix,
                        "Prix (FCFA/litre)": prix if produit == "Huile" else "",
                        "Inflation (%)": arrondi(random.uniform(1.5, 9.0), 1),
                        "IPC": ipc,
                        "Prix période 1": arrondi(prix * random.uniform(0.82, 0.95)),
                        "Prix période 2": prix,
                        "Prix zone A": arrondi(prix * random.uniform(0.92, 1.02)),
                        "Prix zone B": arrondi(prix * random.uniform(1.00, 1.12)),
                        "Prix du produit": prix,
                        "Prix de référence": arrondi(prix * random.uniform(0.88, 1.05)),
                        "Recettes (FCFA)": arrondi(random.uniform(5_000_000, 80_000_000)),
                        "Montant (FCFA)": arrondi(random.uniform(2_000_000, 40_000_000)),
                    }
                )
    enregistrer(pd.DataFrame(lignes), "Prix_produits")

    fonctions = [
        ("Alimentation", 0.42), ("Logement", 0.18), ("Transport", 0.12),
        ("Santé", 0.08), ("Éducation", 0.07), ("Habillement", 0.06),
        ("Énergie", 0.04), ("Autres", 0.03),
    ]
    lignes = []
    for fonction, part in fonctions:
        ipc = arrondi(100 + random.uniform(5, 28), 1)
        lignes.append(
            {
                "Fonction": fonction,
                "IPC": ipc,
                "Inflation (%)": arrondi(random.uniform(1.5, 9.0), 1),
                "Prix (FCFA)": arrondi(random.uniform(150, 1200)),
                "Indice des prix": ipc,
                "Poids (%)": arrondi(part * 100, 1),
            }
        )
    enregistrer(pd.DataFrame(lignes), "Prix_fonctions")

    lignes = []
    ipc_precedent = 100.0
    for annee in range(2015, 2025):
        ipc = arrondi(ipc_precedent * (1 + random.uniform(0.01, 0.045)), 1)
        lignes.append(
            {
                "Année": annee,
                "IPC": ipc,
                "Inflation (%)": arrondi((ipc / ipc_precedent - 1) * 100, 1),
                "Catégorie": "Moyenne annuelle",
                "IPC début": ipc_precedent,
                "IPC fin": ipc,
                "Salaire": arrondi(random.uniform(60_000, 180_000)),
                "Indice des prix": ipc,
                "Salaire nominal": arrondi(random.uniform(65_000, 200_000)),
            }
        )
        ipc_precedent = ipc
    enregistrer(pd.DataFrame(lignes), "Prix_ipc")


# ---------------------------------------------------------------------------
# 10. Emploi et Social
# ---------------------------------------------------------------------------
def generer_emploi_social() -> None:
    print("Emploi et Social")
    df = base_region()
    df["Population active"] = [arrondi(p * random.uniform(0.40, 0.55)) for p in df["Population"]]
    df["Emplois"] = [arrondi(a * random.uniform(0.80, 0.93)) for a in df["Population active"]]
    df["Chômeurs"] = df["Population active"] - df["Emplois"]
    df["Sous-employés"] = [arrondi(e * random.uniform(0.08, 0.22)) for e in df["Emplois"]]
    df["Salaire moyen"] = [arrondi(random.uniform(55_000, 185_000)) for _ in df.index]
    df["Bénéficiaires"] = [arrondi(p * random.uniform(0.06, 0.18)) for p in df["Population"]]
    df["Retraités"] = [arrondi(p * random.uniform(0.012, 0.035)) for p in df["Population"]]
    df["Taux de pauvreté (%)"] = [arrondi(random.uniform(18, 70), 1) for _ in df.index]
    df["Indice d'inégalité"] = [arrondi(random.uniform(0.27, 0.54), 2) for _ in df.index]
    df["Population en situation de handicap"] = [arrondi(p * random.uniform(0.015, 0.04)) for p in df["Population"]]
    df["Jeunes en emploi"] = [arrondi(e * random.uniform(0.32, 0.48)) for e in df["Emplois"]]
    df["Femmes en emploi"] = [arrondi(e * random.uniform(0.38, 0.52)) for e in df["Emplois"]]
    enregistrer(df, "Emploi_regions")

    secteurs = [
        ("Primaire", 0.55, 45_000), ("Secondaire", 0.12, 85_000),
        ("Tertiaire", 0.25, 120_000), ("Informel", 0.08, 55_000),
    ]
    population_active = sum(df["Population active"])
    lignes = []
    for secteur, part, salaire in secteurs:
        actifs = arrondi(population_active * part)
        emplois = arrondi(actifs * random.uniform(0.82, 0.95))
        lignes.append(
            {
                "Secteur": secteur,
                "Population active": actifs,
                "Emplois": emplois,
                "Chômeurs": actifs - emplois,
                "Sous-employés": arrondi(emplois * random.uniform(0.08, 0.22)),
                "Salaire moyen": arrondi(jitter(salaire, 0.06)),
            }
        )
    enregistrer(pd.DataFrame(lignes), "Emploi_secteurs")


# ---------------------------------------------------------------------------
# 11. Sécurité
# ---------------------------------------------------------------------------
def generer_securite() -> None:
    print("Sécurité")
    df = base_region()
    df["Accidents"] = [max(5, arrondi(p / random.uniform(7000, 22000))) for p in df["Population"]]
    df["Cas"] = [arrondi(p / random.uniform(2000, 8000)) for p in df["Population"]]
    df["Vols"] = [arrondi(p / random.uniform(4000, 12000)) for p in df["Population"]]
    df["Cambriolages"] = [arrondi(p / random.uniform(9000, 25000)) for p in df["Population"]]
    df["Incendies"] = [max(1, arrondi(p / random.uniform(12000, 40000))) for p in df["Population"]]
    df["Catastrophes"] = [random.randint(0, 12) for _ in df.index]
    df["Indice de risque"] = [arrondi(random.uniform(0.15, 0.88), 2) for _ in df.index]
    df["Interventions"] = [arrondi(p / random.uniform(3000, 9000)) for p in df["Population"]]
    df["Incidents"] = [arrondi(p / random.uniform(2500, 8000)) for p in df["Population"]]
    enregistrer(df, "Securite_regions")

    categories = [
        ("Vols", 0.30), ("Cambriolages", 0.18), ("Incendies", 0.12),
        ("Accidents", 0.22), ("Catastrophes", 0.08), ("Incidents divers", 0.10),
    ]
    population_nationale = sum(POPULATIONS.values())
    lignes = []
    for categorie, part in categories:
        cas = arrondi(population_nationale / 5000 * part)
        lignes.append(
            {
                "Catégorie": categorie,
                "Accidents": arrondi(cas * 0.35),
                "Cas": cas,
                "Vols": arrondi(cas * 0.55) if "Vol" in categorie else arrondi(cas * 0.1),
                "Cambriolages": arrondi(cas * 0.5) if "Cambriolage" in categorie else arrondi(cas * 0.05),
                "Incendies": arrondi(cas * 0.5) if "Incendie" in categorie else arrondi(cas * 0.03),
                "Catastrophes": arrondi(cas * 0.2) if "Catastrophe" in categorie else random.randint(0, 5),
                "Indice de risque": arrondi(random.uniform(0.2, 0.9), 2),
                "Interventions": arrondi(cas * random.uniform(0.6, 1.3)),
                "Incidents": arrondi(cas * random.uniform(0.7, 1.2)),
            }
        )
    enregistrer(pd.DataFrame(lignes), "Securite_incidents")


def ecrire_lisezmoi() -> None:
    contenu = """# Données de simulation ANA-STAT.abt

Ces fichiers sont **fictifs**. Ils servent uniquement à tester le logiciel avec des
ordres de grandeur réalistes pour le Mali. Ils ne doivent pas être utilisés pour
des décisions réelles.

Chaque domaine possède :

- un fichier `*_regions` : 20 régions du découpage utilisé par le SIG ;
- un ou plusieurs fichiers thématiques (`*_structure`, `*_pathologies`,
  `*_matieres`, `*_cultures`, `*_produits`, `*_modes`, `*_secteurs`,
  `*_incidents`, `*_ipc`, `*_fonctions`).

Les fichiers sont fournis en CSV (UTF-8 avec BOM) et en Excel.
"""
    (DOSSIER_DONNEES / "LISEZMOI.md").write_text(contenu, encoding="utf-8")


def main() -> None:
    print(f"Génération des données de simulation dans : {DOSSIER_DONNEES}")
    DOSSIER_DONNEES.mkdir(parents=True, exist_ok=True)
    generer_demographie()
    generer_sante()
    generer_education()
    generer_economie()
    generer_agriculture()
    generer_environnement()
    generer_commerce()
    generer_transport()
    generer_prix()
    generer_emploi_social()
    generer_securite()
    ecrire_lisezmoi()
    print("Terminé.")


if __name__ == "__main__":
    main()
