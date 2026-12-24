# Todo96

Application de liste de tâches **open source (GNU GPLv3 — Copyleft)**, gratuite, sans compte et 100 % locale — pensée pour rester **simple, sobre et légère**.

Conçue dans le même paradigme et la même direction artistique rétro-éditoriale (*OS 96*) que [Le coût de la transition](https://github.com/Kersz96/le-cout-de-la-transition).

## Téléchargement gratuit

- **Windows (exécutable portable autonome)** : téléchargez `Todo96.exe` (et son empreinte `Todo96.exe.sha256`) depuis la page [**Releases**](https://github.com/Kersz96/Todo96/releases/latest), puis lancez-le directement — aucune installation, aucun compte, aucun installateur requis.
- **Épingler proprement dans la barre des tâches Windows** : exécutez `make_shortcut.ps1` pour générer `dist\Todo96.lnk` (avec l’AppUserModelID `AZ96.Todo96`) afin que la fenêtre ouverte se regroupe sur l’icône épinglée sans doublon.
- **Linux / macOS / depuis les sources** : requiert uniquement Python 3.10+ avec `tkinter` (aucun paquet tiers à installer) :

```bash
python app.py
```

## Principes

- **Simple, sobre et légère** : zéro dépendance externe à l’exécution (100 % bibliothèque standard Python + Tkinter), un seul exécutable autonome, aucune fonctionnalité superflue.
- **100 % locale et respectueuse de la vie privée** : aucun compte, aucun cookie, aucun traceur, aucun appel réseau. Vos tâches sont stockées dans un simple fichier `todolist_data.json` lisible à côté de l’application (ou dans `%APPDATA%\Todo96\` si le dossier est en lecture seule), avec **écriture atomique** pour prévenir toute perte de données.
- **Direction artistique rétro-éditoriale unifiée** : palette papier chaud (`#f3e9db`, `#fffaf0`), contours nets encre (`#1c1917`), accents orange signature (`#ea7317`), sélection indigo (`#4f4bc9`) et validation vert émeraude (`#16794b`).
- **L’essentiel, bien fait** :
  - Catégories : ajout, renommage (double-clic), suppression avec confirmation.
  - Tâches : ajout rapide (`Entrée`), case à cocher vectorielle, texte barré une fois terminé, édition directe au clic, sélection et copier-coller natifs, retour à la ligne automatique.
  - Organisation fluide : réordonnancement par glisser-déposer et déplacement d’une tâche vers une autre catégorie.
  - Ergonomie bureau : mode clair/sombre via switch en haut à gauche (mémorisé localement), aimantation aux bords d’écran façon Windows (gauche, droite, coins, maximisation en haut et détachement au glisser), redimensionnement sur les 8 bords, prise en charge HiDPI native et instance unique.

## Architecture du projet

```text
Todo96/
├── app.py                  # Point d'entrée, intégration OS et interface principale Todo96
├── theme.py                # Palette rétro-éditoriale, polices, DPI et composants UI OS 96
├── storage.py              # Persistance JSON locale, validation et écriture atomique
├── make_icon.py            # Génération de icon.ico dans la direction artistique du projet
├── Todo96.spec             # Recette PyInstaller (--onefile --windowed)
├── build.bat               # Script de reconstruction locale de dist/Todo96.exe
├── make_shortcut.ps1       # Générateur de raccourci Windows (.lnk) avec AUMID
├── tests/
│   └── test_todo96.py      # Tests unitaires et d'interface (unittest, sans dépendances)
├── LICENSE                 # Licence GNU GPLv3 (Copyleft)
├── CONTRIBUTING.md         # Guide de contribution
└── CODE_OF_CONDUCT.md      # Code de conduite
```

## Développement local

Prérequis : Python 3.10+ (avec `tkinter`).

```bash
# Lancer l'application depuis les sources
python app.py

# Lancer la suite de tests automatisés
python -m unittest discover -s tests -v
```

Pour reconstruire l’exécutable autonome Windows `dist\Todo96.exe` :

```bash
pip install -r requirements-dev.txt
build.bat
```

## Licence (Open Source & Copyleft)

Ce projet est distribué sous licence **GNU General Public License v3.0 ou ultérieure (`GPL-3.0-or-later`)** — voir le fichier [`LICENSE`](LICENSE). Toute réutilisation, modification ou redistribution doit conserver la même licence libre Copyleft.

Créé par **AZ96**.
