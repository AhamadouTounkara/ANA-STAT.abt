"""Module Prix - statistiques des prix et de l'inflation au Mali.

Le module couvre les prix à la consommation, l'inflation, l'indice des prix
(IPC), les produits de base, le pouvoir d'achat, les comparaisons de prix et
l'économie des prix. Il utilise le moteur générique partagé
(ModuleGenerique/module_generique.py).
"""
from ModuleGenerique.module_generique import creer_page_module

CATEGORIES_ANALYSES = {
    "Prix à la consommation": [
        "Prix des produits",
        "Panier de consommation",
        "Prix par marché",
    ],
    "Inflation": [
        "Inflation annuelle",
        "Inflation mensuelle",
        "Croissance des prix",
    ],
    "Indice des prix (IPC)": [
        "IPC global",
        "IPC par fonction",
        "Variation de l'IPC",
    ],
    "Produits de base": [
        "Céréales",
        "Produits alimentaires",
        "Produits pétroliers",
    ],
    "Pouvoir d'achat": [
        "Pouvoir d'achat",
        "Salaire réel",
    ],
    "Comparaisons de prix": [
        "Écart de prix",
        "Prix relatif",
    ],
    "Économie des prix": [
        "Recettes",
        "Subventions",
    ],
}

INDICATEURS_CONFIG = {
    # ---- Prix à la consommation ----
    "Prix des produits": {
        "colonnes": ["Produit", "Prix (FCFA)"], "famille": "classement",
        "mots_cles": {"Prix (FCFA)": ["prix", "tarif"]},
    },
    "Panier de consommation": {
        "colonnes": ["Produit", "Prix (FCFA)"], "famille": "classement",
        "mots_cles": {"Prix (FCFA)": ["panier", "prix", "depense", "dépense"]},
    },
    "Prix par marché": {
        "colonnes": ["Marché", "Prix (FCFA)"], "famille": "classement",
        "mots_cles": {"Prix (FCFA)": ["marche", "marché", "prix"]},
    },

    # ---- Inflation ----
    "Inflation annuelle": {
        "colonnes": ["Catégorie", "Inflation (%)"], "famille": "classement",
        "mots_cles": {"Inflation (%)": ["inflation", "annuel"]},
    },
    "Inflation mensuelle": {
        "colonnes": ["Catégorie", "Inflation (%)"], "famille": "classement",
        "mots_cles": {"Inflation (%)": ["inflation", "mensuel", "mois"]},
    },
    "Croissance des prix": {
        "colonnes": ["Produit", "Prix période 1", "Prix période 2"], "famille": "taux_evolution",
        "nom_taux": "Variation des prix (%)",
        "mots_cles": {
            "Prix période 1": ["periode 1", "période 1", "debut", "début", "ancien"],
            "Prix période 2": ["periode 2", "période 2", "recent", "récent", "nouveau"],
        },
    },

    # ---- Indice des prix (IPC) ----
    "IPC global": {
        "colonnes": ["Année", "IPC"], "famille": "classement",
        "mots_cles": {"IPC": ["ipc", "indice des prix", "indice"]},
    },
    "IPC par fonction": {
        "colonnes": ["Fonction", "IPC"], "famille": "classement",
        "mots_cles": {"IPC": ["ipc", "indice", "fonction"]},
    },
    "Variation de l'IPC": {
        "colonnes": ["Catégorie", "IPC début", "IPC fin"], "famille": "taux_evolution",
        "nom_taux": "Variation de l'IPC (%)",
        "mots_cles": {
            "IPC début": ["ipc debut", "ipc début", "debut", "début"],
            "IPC fin": ["ipc fin", "recent", "récent", "fin"],
        },
    },

    # ---- Produits de base ----
    "Céréales": {
        "colonnes": ["Produit", "Prix (FCFA/kg)"], "famille": "classement",
        "mots_cles": {"Prix (FCFA/kg)": ["cereale", "céréale", "riz", "mil", "mais", "maïs", "sorgho", "prix"]},
    },
    "Produits alimentaires": {
        "colonnes": ["Produit", "Prix (FCFA)"], "famille": "classement",
        "mots_cles": {"Prix (FCFA)": ["alimentaire", "aliment", "prix"]},
    },
    "Produits pétroliers": {
        "colonnes": ["Produit", "Prix (FCFA/litre)"], "famille": "classement",
        "mots_cles": {"Prix (FCFA/litre)": ["petrolier", "pétrolier", "carburant", "essence", "gasoil", "prix"]},
    },

    # ---- Pouvoir d'achat ----
    "Pouvoir d'achat": {
        "colonnes": ["Catégorie", "Salaire", "Indice des prix"], "famille": "taux",
        "facteur": 100, "nom_taux": "Pouvoir d'achat (indice)",
        "mots_cles": {
            "Salaire": ["salaire", "revenu", "remuneration", "rémunération"],
            "Indice des prix": ["indice des prix", "ipc", "prix"],
        },
    },
    "Salaire réel": {
        "colonnes": ["Catégorie", "Salaire nominal", "IPC"], "famille": "taux",
        "facteur": 100, "nom_taux": "Salaire réel (indice)",
        "mots_cles": {
            "Salaire nominal": ["salaire nominal", "salaire", "nominal"],
            "IPC": ["ipc", "indice des prix"],
        },
    },

    # ---- Comparaisons de prix ----
    "Écart de prix": {
        "colonnes": ["Produit", "Prix zone A", "Prix zone B"], "famille": "solde",
        "nom_resultat": "Écart de prix (FCFA)",
        "mots_cles": {
            "Prix zone A": ["zone a", "prix a", "prix zone a", "marche a", "marché a"],
            "Prix zone B": ["zone b", "prix b", "prix zone b", "marche b", "marché b"],
        },
    },
    "Prix relatif": {
        "colonnes": ["Produit", "Prix du produit", "Prix de référence"], "famille": "taux",
        "facteur": 100, "nom_taux": "Prix relatif (%)",
        "mots_cles": {
            "Prix du produit": ["prix du produit", "prix produit"],
            "Prix de référence": ["reference", "référence", "prix de reference", "prix moyen"],
        },
    },

    # ---- Économie des prix ----
    "Recettes": {
        "colonnes": ["Catégorie", "Recettes (FCFA)"], "famille": "classement",
        "mots_cles": {"Recettes (FCFA)": ["recette", "revenu", "chiffre d'affaires"]},
    },
    "Subventions": {
        "colonnes": ["Catégorie", "Montant (FCFA)"], "famille": "classement",
        "mots_cles": {"Montant (FCFA)": ["subvention", "montant", "aide"]},
    },
}

SOURCES_SUPPLEMENTAIRES = ["INSTAT", "DNSI", "Marchés", "Enquête", "API"]

CORRESPONDANCES_FILTRES = {
    "Région": ["region", "région"], "Cercle": ["cercle"], "Commune": ["commune"],
    "Marché": ["marche", "marché"], "Produit": ["produit", "article"],
    "Année": ["annee", "année", "year"], "Mois": ["mois", "month"],
    "Période": ["periode", "période"], "Fonction": ["fonction", "categorie", "catégorie"],
}


def creer_page_prix(obtenir_donnees_actuelles, obtenir_domaine_actuel, fonction_import, fonction_import_sql):
    """Assemble la page Prix, avec la même structure que les autres modules."""
    return creer_page_module(
        "Prix", CATEGORIES_ANALYSES, INDICATEURS_CONFIG, SOURCES_SUPPLEMENTAIRES,
        CORRESPONDANCES_FILTRES, obtenir_donnees_actuelles, obtenir_domaine_actuel,
        fonction_import, fonction_import_sql
    )
