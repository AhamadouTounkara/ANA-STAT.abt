# ANA-STAT.abt

Application desktop PyQt6 d'analyse statistique et démographique, avec cartographie du Mali (SIG),
assistant IA local et génération de rapports.

## Fonctionnalités

- Import de données (Excel, CSV, Stata, SPSS, SAS, SQL)
- Analyses statistiques par domaine (Démographie, Santé, Éducation, Économie, Agriculture, Environnement, Commerce, Transport, Prix, Emploi/Social, Sécurité)
- Carte choroplèthe du Mali (régions, cercles, communes) avec recherche et export
- Assistant IA local (base de connaissances, analyse automatique, prévision, rapport Word)
- Authentification par rôles (administrateur, analyste, agent de saisie, visiteur)
- Thème clair / sombre
- Export Excel, PDF, Word, PowerPoint, images

## Téléchargement

La version Windows 64 bits est publiée sur GitHub :

<https://github.com/AhamadouTounkara/ANA-STAT.abt/releases/latest>

Télécharger `ANA-STAT.abt-v1.0-win64.zip`, le décompresser, puis lancer
`ANA-STAT.abt.exe`. L'empreinte SHA-256 de l'archive est fournie dans
`SHA256SUMS.txt` sur la même page.

## Installation (développement)

```bash
# Depuis "Grand Projet"
uv pip install --python .venv/Scripts/python.exe -r "Donnée complet du projet/requirements.txt"
```

Puis lancer depuis `Donnée complet du projet` :

```bash
# Mode normal (avec connexion)
..\.venv\Scripts\python.exe main.py

# Mode test (sans connexion)
..\.venv\Scripts\python.exe ABT.py
```

Ou double-cliquer sur `lancer_ana_stat.bat` / `lancer_ana_stat_sans_connexion.bat`.

## Tests automatisés

Le dossier `tests_simulation/` contient un jeu de données réaliste (20 régions,
11 domaines) et 9 scripts couvrant les calculs, les pages, le remplissage, l'IA,
les exports, l'analyse avancée, le tableau de bord, le SIG et les outils
transversaux. Depuis `tests_simulation` :

```powershell
$env:PYTHONUTF8='1'
..\.venv\Scripts\python.exe tester_calculs.py
..\.venv\Scripts\python.exe tester_pages.py
..\.venv\Scripts\python.exe tester_remplissage.py
..\.venv\Scripts\python.exe tester_ia.py
..\.venv\Scripts\python.exe tester_exports.py
..\.venv\Scripts\python.exe tester_analyse.py
..\.venv\Scripts\python.exe tester_tableau_bord.py
..\.venv\Scripts\python.exe tester_sig.py
..\.venv\Scripts\python.exe tester_outils.py
```

Les rapports détaillés sont écrits dans `tests_simulation/resultats/`.

## Structure

```
Grand Projet/
├── .venv/                    Environnement Python (3.14.5)
├── Donnée complet du projet/  Code source de l'application
│   ├── main.py                Entrée normale (connexion)
│   ├── ABT.py                 Entrée de test (sans connexion)
│   ├── Design/                Couleurs, thème Qt, composants
│   ├── Assets/                Logo, icônes
│   ├── IA/                    Module IA
│   ├── SIG/                   Cartographie du Mali
│   └── ... modules sectoriels
├── Fase thème du projet/      Maquettes, captures, couleurs de référence
├── tests_simulation/          Données de simulation et 9 scripts de test
├── dist/                      Exécutable compilé (ANA-STAT.abt.exe)
└── NOTES_PROJET.md            Notes et conventions du projet
```

## Licence

Usage personnel. Tous droits réservés.
