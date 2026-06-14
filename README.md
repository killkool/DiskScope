<p align="center">
  <img src="assets/diskscope.png" alt="DiskScope" width="160">
</p>

<h1 align="center">DiskScope</h1>

<p align="center">
  Visualisez l'espace disque utilisé par chaque dossier, en arborescence.
  <br>
  <em>Repérez en un coup d'œil où votre espace disque est gaspillé.</em>
</p>

<p align="center">
  <a href="README.en.md">English version</a>
</p>

---

**DiskScope** est un petit logiciel graphique qui affiche l'espace disque utilisé
par chaque dossier, sous forme d'arborescence triée, pour repérer rapidement où
l'espace est gaspillé.

Léger et **sans aucune dépendance externe** : il n'utilise que la bibliothèque
standard de Python (`tkinter`).

## Fonctionnalités

- Sélection d'un disque (`C:\`, `D:\`...) ou d'un dossier précis via **Parcourir**.
- Arborescence des dossiers avec, pour chacun :
  - la **taille** affichée automatiquement en Ko / Mo / Go / To,
  - le **pourcentage** que représente le dossier par rapport à son parent.
- Dossiers **triés du plus gros au plus petit** : les gloutons d'espace remontent en haut.
- Expansion **paresseuse** de l'arborescence : reste fluide même avec des millions de fichiers.
- **Barre de progression** et compteur de dossiers pendant l'analyse.
- Bouton **Arrêter** pour interrompre une analyse longue.
- **Clic droit** sur un dossier :
  - *Ouvrir le dossier* dans l'explorateur de fichiers,
  - *Copier le chemin* dans le presse-papiers.

## Installation et lancement

### Option 1 — Exécutable Windows (le plus simple)

Aucune installation de Python nécessaire : récupérez `DiskScope.exe` (dans le
dossier `dist/` après compilation, ou via une *Release* GitHub) et
**double-cliquez** dessus.

### Option 2 — Depuis les sources

Prérequis :
- [Python 3](https://www.python.org/) (3.8 ou plus récent).
- `tkinter` est inclus avec Python sur Windows et macOS. Sous Linux, installez-le
  si besoin : `sudo apt install python3-tk`.

```bash
python diskscope.py
```

## Utilisation

1. Choisissez un disque dans la liste déroulante (ou **Parcourir...** pour un dossier précis).
2. Cliquez sur **Analyser**.
3. Dépliez l'arborescence pour descendre dans les dossiers les plus volumineux.
4. Clic droit sur un dossier → **Ouvrir le dossier** pour aller faire le ménage.

## Compiler l'exécutable soi-même

Le projet utilise [PyInstaller](https://pyinstaller.org/) :

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name DiskScope --icon diskscope.ico --add-data "diskscope.ico;." diskscope.py
```

L'exécutable est généré dans le dossier `dist/`.
> Sous Linux/macOS, remplacez `"diskscope.ico;."` par `"diskscope.ico:."` (deux-points).

## Plateformes

Conçu et testé sous **Windows**. Le code fonctionne aussi sous Linux/macOS
(l'ouverture de dossier utilise `os.startfile` sur Windows et `xdg-open` ailleurs).

## Licence

Distribué sous licence [MIT](LICENSE). Vous êtes libre de l'utiliser, le modifier
et le redistribuer.
