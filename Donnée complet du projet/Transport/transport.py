"""Module Transport - statistiques du transport au Mali.

Le module couvre les infrastructures, le trafic routier, ferroviaire,
aérien et fluvial, la sécurité routière et l'économie du transport.
Il utilise le moteur générique partagé (ModuleGenerique/module_generique.py).
"""
from ModuleGenerique.module_generique import creer_page_module

CATEGORIES_ANALYSES = {
    "Infrastructures": [
        "Réseau routier",
        "Routes bitumées",
        "Ouvrages d'art",
        "Infrastructures ferroviaires",
        "Aéroports et pistes",
    ],
    "Trafic routier": [
        "Véhicules immatriculés",
        "Parc automobile",
        "Passagers transportés",
        "Marchandises transportées",
        "Taux de motorisation",
    ],
    "Transport ferroviaire": [
        "Voyageurs ferroviaires",
        "Fret ferroviaire",
    ],
    "Transport aérien": [
        "Passagers aériens",
        "Fret aérien",
        "Mouvements d'avions",
    ],
    "Transport fluvial": [
        "Passagers fluviaux",
        "Fret fluvial",
    ],
    "Sécurité routière": [
        "Accidents de la route",
        "Blessés sur la route",
        "Décès sur la route",
        "Taux de mortalité routière",
    ],
    "Économie du transport": [
        "Recettes du transport",
        "Investissements",
        "Coûts d'exploitation",
        "Part modale",
        "Croissance du trafic",
    ],
}

INDICATEURS_CONFIG = {
    # ---- Infrastructures ----
    "Réseau routier": {
        "colonnes": ["Région", "Longueur (km)"], "famille": "classement",
        "mots_cles": {"Longueur (km)": ["longueur", "km", "reseau routier", "réseau routier"]},
    },
    "Routes bitumées": {
        "colonnes": ["Région", "Routes bitumées (km)"], "famille": "classement",
        "mots_cles": {"Routes bitumées (km)": ["bitume", "bitumé", "bitumee", "bitumée"]},
    },
    "Ouvrages d'art": {
        "colonnes": ["Catégorie", "Nombre"], "famille": "classement",
        "mots_cles": {"Nombre": ["nombre", "ouvrage", "pont", "dalot"]},
    },
    "Infrastructures ferroviaires": {
        "colonnes": ["Catégorie", "Longueur (km)"], "famille": "classement",
        "mots_cles": {"Longueur (km)": ["ferroviaire", "voie", "rail", "longueur"]},
    },
    "Aéroports et pistes": {
        "colonnes": ["Catégorie", "Nombre"], "famille": "classement",
        "mots_cles": {"Nombre": ["aeroport", "aéroport", "piste", "nombre"]},
    },

    # ---- Trafic routier ----
    "Véhicules immatriculés": {
        "colonnes": ["Catégorie", "Véhicules"], "famille": "classement",
        "mots_cles": {"Véhicules": ["vehicule", "véhicule", "immatricul", "immatriculation"]},
    },
    "Parc automobile": {
        "colonnes": ["Catégorie", "Véhicules"], "famille": "classement",
        "mots_cles": {"Véhicules": ["parc", "automobile", "vehicule", "véhicule"]},
    },
    "Passagers transportés": {
        "colonnes": ["Catégorie", "Passagers"], "famille": "classement",
        "mots_cles": {"Passagers": ["passager", "voyageur"]},
    },
    "Marchandises transportées": {
        "colonnes": ["Catégorie", "Tonnes"], "famille": "classement",
        "mots_cles": {"Tonnes": ["marchandise", "tonne", "fret", "tonnage"]},
    },
    "Taux de motorisation": {
        "colonnes": ["Région", "Véhicules", "Population"], "famille": "taux",
        "facteur": 1000, "nom_taux": "Véhicules pour 1 000 habitants",
        "mots_cles": {
            "Véhicules": ["vehicule", "véhicule", "immatricul"],
            "Population": ["population", "habitant"],
        },
    },

    # ---- Transport ferroviaire ----
    "Voyageurs ferroviaires": {
        "colonnes": ["Catégorie", "Voyageurs"], "famille": "classement",
        "mots_cles": {"Voyageurs": ["ferroviaire", "voyageur", "passager", "train"]},
    },
    "Fret ferroviaire": {
        "colonnes": ["Catégorie", "Tonnes"], "famille": "classement",
        "mots_cles": {"Tonnes": ["ferroviaire", "fret", "tonne", "train"]},
    },

    # ---- Transport aérien ----
    "Passagers aériens": {
        "colonnes": ["Aéroport", "Passagers"], "famille": "classement",
        "mots_cles": {"Passagers": ["aeroport", "aéroport", "passager", "aerien", "aérien"]},
    },
    "Fret aérien": {
        "colonnes": ["Aéroport", "Tonnes"], "famille": "classement",
        "mots_cles": {"Tonnes": ["aerien", "aérien", "fret", "tonne"]},
    },
    "Mouvements d'avions": {
        "colonnes": ["Aéroport", "Vols"], "famille": "classement",
        "mots_cles": {"Vols": ["vol", "avion", "mouvement", "atterrissage"]},
    },

    # ---- Transport fluvial ----
    "Passagers fluviaux": {
        "colonnes": ["Catégorie", "Passagers"], "famille": "classement",
        "mots_cles": {"Passagers": ["fluvial", "fleuve", "passager", "pinasse"]},
    },
    "Fret fluvial": {
        "colonnes": ["Catégorie", "Tonnes"], "famille": "classement",
        "mots_cles": {"Tonnes": ["fluvial", "fleuve", "fret", "tonne"]},
    },

    # ---- Sécurité routière ----
    "Accidents de la route": {
        "colonnes": ["Catégorie", "Accidents"], "famille": "classement",
        "mots_cles": {"Accidents": ["accident"]},
    },
    "Blessés sur la route": {
        "colonnes": ["Catégorie", "Blessés"], "famille": "classement",
        "mots_cles": {"Blessés": ["blesse", "blessé", "blessure"]},
    },
    "Décès sur la route": {
        "colonnes": ["Catégorie", "Décès"], "famille": "classement",
        "mots_cles": {"Décès": ["deces", "décès", "mort", "tue", "tué"]},
    },
    "Taux de mortalité routière": {
        "colonnes": ["Catégorie", "Décès", "Accidents"], "famille": "taux",
        "facteur": 100, "nom_taux": "Mortalité routière (pour 100 accidents)",
        "mots_cles": {
            "Décès": ["deces", "décès", "mort", "tue", "tué"],
            "Accidents": ["accident"],
        },
    },

    # ---- Économie du transport ----
    "Recettes du transport": {
        "colonnes": ["Catégorie", "Recettes (FCFA)"], "famille": "classement",
        "mots_cles": {"Recettes (FCFA)": ["recette", "revenu", "chiffre d'affaires"]},
    },
    "Investissements": {
        "colonnes": ["Catégorie", "Montant (FCFA)"], "famille": "classement",
        "mots_cles": {"Montant (FCFA)": ["investissement", "montant"]},
    },
    "Coûts d'exploitation": {
        "colonnes": ["Catégorie", "Coût (FCFA)"], "famille": "classement",
        "mots_cles": {"Coût (FCFA)": ["cout", "coût", "depense", "dépense", "charge"]},
    },
    "Part modale": {
        "colonnes": ["Mode de transport", "Trafic du mode", "Trafic total"], "famille": "taux",
        "facteur": 100, "nom_taux": "Part modale (%)",
        "mots_cles": {
            "Trafic du mode": ["trafic du mode", "trafic mode", "mode"],
            "Trafic total": ["trafic total", "total"],
        },
    },
    "Croissance du trafic": {
        "colonnes": ["Catégorie", "Trafic année N-1", "Trafic année N"], "famille": "taux_evolution",
        "nom_taux": "Croissance du trafic (%)",
        "mots_cles": {
            "Trafic année N-1": ["n-1", "annee precedente", "année précédente", "debut", "début"],
            "Trafic année N": ["annee n", "année n", "recent", "récent", "fin"],
        },
    },
}

SOURCES_SUPPLEMENTAIRES = ["Ministère des Transports", "ANAC", "Direction routière", "Enquête", "API"]

CORRESPONDANCES_FILTRES = {
    "Région": ["region", "région"], "Cercle": ["cercle"], "Commune": ["commune"],
    "Aéroport": ["aeroport", "aéroport"], "Mode de transport": ["mode", "transport"],
    "Type de véhicule": ["vehicule", "véhicule", "type"], "Année": ["annee", "année", "year"],
    "Mois": ["mois", "month"], "Période": ["periode", "période"],
}


def creer_page_transport(obtenir_donnees_actuelles, obtenir_domaine_actuel, fonction_import, fonction_import_sql):
    """Assemble la page Transport, avec la même structure que les autres modules."""
    return creer_page_module(
        "Transport", CATEGORIES_ANALYSES, INDICATEURS_CONFIG, SOURCES_SUPPLEMENTAIRES,
        CORRESPONDANCES_FILTRES, obtenir_donnees_actuelles, obtenir_domaine_actuel,
        fonction_import, fonction_import_sql
    )
