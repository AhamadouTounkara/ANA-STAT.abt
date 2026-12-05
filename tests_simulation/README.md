# Tests de simulation — ANA-STAT.abt

Ce dossier contient un jeu de données réaliste et 9 scripts de test autonomes,
sans dépendance à `pytest`. Ils s'exécutent avec l'interpréteur de l'application
et le mode hors écran de Qt.

## Données

`donnees/` couvre les **20 régions du Mali** (19 régions + Bamako) et les
**11 domaines** de l'application : Démographie, Santé, Éducation, Économie,
Agriculture, Environnement, Commerce, Transport, Prix, Emploi et Social,
Sécurité. Les fichiers existent en CSV (UTF-8) et en Excel.

`generer_donnees.py` permet de régénérer ce jeu de données.

## Lancer les tests

Depuis ce dossier :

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

Chaque script écrit un rapport détaillé dans `resultats/`. Le dossier est ignoré
par Git : les rapports sont des artefacts de test.

## Couverture

| Script | Contenu |
| --- | --- |
| `tester_calculs.py` | Détection de domaine et calcul des 227 indicateurs |
| `tester_pages.py` | Création des 11 pages, onglets, arbre et calcul via l'interface |
| `tester_remplissage.py` | Bouton « Remplir » pour les 205 indicateurs |
| `tester_ia.py` | Analyse, nettoyage, imputation, prévision, assistant, rapport Word |
| `tester_exports.py` | Excel, PDF, Word, PowerPoint et image |
| `tester_analyse.py` | Corrélation, régression, tests, séries, ANOVA, ACP, classification |
| `tester_tableau_bord.py` | 12 tuiles, grille 2×6, plein écran, retour et menu de l'engrenage |
| `tester_sig.py` | 20 régions, 160 cercles, 701 communes, cadrage, recentrage, PNG |
| `tester_outils.py` | Tableaux croisés, Graphiques, Analyse et export image |

## Dernier passage

Version `ANA-STAT.abt v1.0` : **593 vérifications réussies, 0 échec,
0 avertissement**.
