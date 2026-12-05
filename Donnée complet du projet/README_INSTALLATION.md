# Installation et lancement d'ANA-STAT.abt

## Ce qui a été réparé

Les anciens environnements `.venv` avaient été créés avec un Python 3.13 du
Microsoft Store qui n'existe plus sur l'ordinateur. Ils ne pouvaient donc plus
démarrer.

Un nouvel environnement propre a été créé avec **Python 3.14.5** dans :

```
Grand Projet\.venv
```

Toutes les dépendances du projet y sont installées, y compris les formats
Excel, SPSS, SAS, Stata et les bases SQL.

## Lancer le logiciel

### Tester sans se connecter : `ABT.py`

Le fichier **`ABT.py`** est le point d'entrée de test : il ouvre directement
le tableau de bord avec un utilisateur factice (`Utilisateur`,
`Administrateur`), sans passer par l'écran de connexion.

- `main.py` → lancement normal avec connexion
- `ABT.py` → lancement rapide sans connexion, réservé aux tests

Ne pas supprimer `ABT.py` : il sert à vérifier l'interface et les modules
pendant le développement.

### Méthode 1 : double-clic

Double-clique sur :

```
Donnée complet du projet\lancer_ana_stat.bat
```

### Méthode 2 : VS Code

1. Ouvre le dossier `Grand Projet` (ou `Donnée complet du projet`) dans VS Code.
2. L'interpréteur Python doit être `.venv\Scripts\python.exe`.
3. Ouvre `main.py` puis appuie sur **F5** et choisis **ANA-STAT.abt**.

### Méthode 3 : terminal

```powershell
cd "C:\Users\HP\Documents\Projet par défaut\Grand Projet\Donnée complet du projet"
..\.venv\Scripts\python.exe main.py
```

## Interface

Au démarrage, le tableau de bord affiche une barre supérieure (logo AS,
`ANA-STAT.abt`, engrenage des paramètres et rôle de l'utilisateur), puis
**12 tuiles sur 2 colonnes et 6 lignes** :

| Rubrique | Sous-titre |
| --- | --- |
| Démographie | Population |
| Santé | Indicateurs |
| Éducation | Scolarisation |
| Économie | Production |
| Agriculture | Récoltes |
| Commerce | Échanges |
| Transport | Flux |
| Prix | Inflation |
| Environnement | Climat |
| Emploi et Social | Marché du travail |
| Sécurité | Accès |
| Administration | Paramètres |

Un clic sur une tuile ouvre la rubrique en plein écran ; le bouton
« ← Accueil » ramène à la grille. L'Aide et le Module IA sont accessibles
depuis le menu de l'engrenage. En bas, une ligne discrète indique la version
et, en mode test, « Mode test, sans connexion ».

## Vérifier l'environnement

```powershell
cd "C:\Users\HP\Documents\Projet par défaut\Grand Projet\Donnée complet du projet"
..\.venv\Scripts\python.exe verifier_environnement.py
```

Le script affiche `[OK]` pour chaque paquet installé et se termine par
« Environnement prêt ».

## Réinstaller les dépendances

Si l'environnement est supprimé ou doit être recréé :

```powershell
cd "C:\Users\HP\Documents\Projet par défaut\Grand Projet"
uv venv --python "C:\Users\HP\AppData\Local\Programs\Python\Python314\python.exe" .venv
uv pip install --python ".venv\Scripts\python.exe" -r "Donnée complet du projet\requirements.txt"
```

Sans `uv`, avec `pip` classique :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r "Donnée complet du projet\requirements.txt"
```

## Remarque sur les fichiers

Le code se trouve dans `Donnée complet du projet`. Le dossier parent
`Grand Projet` contient l'environnement Python et le plan PowerPoint. Lance
toujours le logiciel depuis le dossier du code pour que `utilisateurs.json`
et `journal_actions.txt` soient lus au bon endroit.
