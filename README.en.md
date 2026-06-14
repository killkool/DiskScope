<p align="center">
  <img src="assets/diskscope.png" alt="DiskScope" width="160">
</p>

<h1 align="center">DiskScope</h1>

<p align="center">
  Visualize the disk space used by each folder, as a tree.
  <br>
  <em>Instantly spot where your disk space is being wasted.</em>
</p>

<p align="center">
  <a href="README.md">Version française</a>
</p>

---

**DiskScope** is a small GUI tool that shows the disk space used by every folder,
as a sorted tree, so you can quickly find where space is being wasted.

Lightweight with **zero external dependencies**: it only uses Python's standard
library (`tkinter`).

## Features

- Pick a drive (`C:\`, `D:\`...) or a specific folder via **Browse**.
- Folder tree showing, for each folder:
  - the **size**, automatically formatted in KB / MB / GB / TB,
  - the **percentage** the folder represents within its parent.
- Folders **sorted largest first**: the space hogs bubble up to the top.
- **Lazy** tree expansion: stays responsive even with millions of files.
- **Progress bar** and folder counter during the scan.
- **Stop** button to cancel a long scan.
- **Right-click** a folder:
  - *Open folder* in the file explorer,
  - *Copy path* to the clipboard.

## Installation & running

### Option 1 — Windows executable (easiest)

No Python install required: grab `DiskScope.exe` (in the `dist/` folder after
building, or from a GitHub *Release*) and **double-click** it.

### Option 2 — From source

Requirements:
- [Python 3](https://www.python.org/) (3.8 or newer).
- `tkinter` ships with Python on Windows and macOS. On Linux, install it if
  needed: `sudo apt install python3-tk`.

```bash
python diskscope.py
```

## Usage

1. Pick a drive from the dropdown (or **Browse...** for a specific folder).
2. Click **Analyser** (Analyze).
3. Expand the tree to drill down into the largest folders.
4. Right-click a folder → **Ouvrir le dossier** (Open folder) to go clean it up.

> Note: the interface is currently in French.

## Building the executable yourself

The project uses [PyInstaller](https://pyinstaller.org/):

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name DiskScope --icon diskscope.ico --add-data "diskscope.ico;." diskscope.py
```

The executable is created in the `dist/` folder.
> On Linux/macOS, replace `"diskscope.ico;."` with `"diskscope.ico:."` (colon).

## Platforms

Designed and tested on **Windows**. The code also works on Linux/macOS (opening a
folder uses `os.startfile` on Windows and `xdg-open` elsewhere).

## License

Released under the [MIT](LICENSE) license. You are free to use, modify and
redistribute it.
