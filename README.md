# Football Player Tracker

Système automatisé de détection et tracking de joueurs de football dans les vidéos YouTube pour générer des compilations courtes (shorts).

## Objectif du projet

Créer un pipeline automatisé qui :
1. Télécharge des matchs de football depuis YouTube
2. Divise les vidéos en segments de travail
3. Détecte et suit un joueur spécifique
4. Identifie les moments où le joueur touche le ballon
5. Génère automatiquement des shorts compilés

## Architecture du projet

```
football_player_tracker/
├── src/                    # Code source
│   ├── downloader/         # Téléchargement et découpage vidéos
│   ├── detection/          # Détection terrain et joueurs
│   ├── tracking/           # Suivi des objets
│   ├── processing/         # Traitement et compilation
│   └── utils/              # Utilitaires
├── tests/                  # Tests unitaires
├── data/                   # Données locales (non synchronisées)
│   ├── raw/               # Vidéos téléchargées
│   ├── segments/          # Segments découpés
│   ├── processed/         # Vidéos traitées
│   └── output/            # Résultats finaux
├── notebooks/             # Notebooks de développement
├── docs/                  # Documentation technique
├── requirements.txt       # Dépendances Python
├── setup.py              # Installation
└── README.md             # Ce fichier
```

## Installation

### Prérequis
- Python 3.8+
- FFmpeg installé
- Espace disque : ~2GB par match traité

### Configuration de l'environnement

```bash
# Cloner le repository
git clone https://github.com/[username]/football_player_tracker.git
cd football_player_tracker

# Créer l'environnement virtuel
python -m venv venv

# Activer l'environnement (Windows)
venv\Scripts\activate.bat

# Installer les dépendances
pip install -r requirements.txt
```

## Utilisation

### 1. Téléchargement d'une vidéo YouTube

```bash
python src/downloader/youtube_downloader.py
```
- Entre l'URL de la vidéo YouTube
- La vidéo sera téléchargée dans `data/raw/`

### 2. Division en segments

```bash
python src/downloader/video_splitter.py
```
- Sélectionne la vidéo à découper
- Entre les initiales du match (ex: PSG)
- Les segments seront créés dans `data/segments/`

### 3. Détection de terrain (en développement)

```bash
python src/detection/grass_detector.py
```
- Sélectionne un segment à analyser
- Visualise la détection de pelouse et lignes

## Développement

### Structure de développement par tâches

Le projet est développé de manière modulaire :

- **Tâche 1** ✅ : Téléchargement YouTube (`youtube_downloader.py`)
- **Tâche 2** ✅ : Division vidéo (`video_splitter.py`)  
- **Tâche 3** 🔄 : Détection terrain (`grass_detector.py`)
- **Tâche 4** ⏳ : Détection joueur
- **Tâche 5** ⏳ : Tracking objets
- **Tâche 6** ⏳ : Détection proximité balle-joueur
- **Tâche 7** ⏳ : Extraction segments
- **Tâche 8** ⏳ : Compilation finale

### Tests

Chaque module inclut des tests directs intégrés. Pour exécuter :

```bash
# Test d'un module spécifique
python src/[module]/[fichier].py

# Tests unitaires (futur)
pytest tests/
```

### Méthodologie de développement

1. **Une tâche à la fois** - Chaque module est développé et testé individuellement
2. **Code simple** - Priorité à la lisibilité et au debugging facile
3. **Tests visuels** - Génération de vidéos pour valider les résultats
4. **Itératif** - Amélioration progressive des fonctionnalités

## Configuration

### Paramètres principaux

```python
# Téléchargement
MAX_QUALITY = "720p"          # Qualité vidéo max
SEGMENT_DURATION = 300        # Durée segments (5min)

# Détection terrain
GRASS_COLOR_RANGE = [(40,30,30), (80,150,200)]  # Plage HSV pelouse
WHITE_LINE_THRESHOLD = 200    # Seuil lignes blanches

# Tracking (à définir)
PROXIMITY_THRESHOLD = 50      # Distance balle-joueur (pixels)
```

## Limitations actuelles

- Fonctionne uniquement sur les vues terrain stables
- Difficultés avec les changements d'angle de caméra
- Détection des joueurs en maillot vert problématique
- Nécessite supervision manuelle pour l'instant

## Roadmap

### Phase 1 - POC (actuelle)
- [x] Pipeline de téléchargement et découpage
- [ ] Détection fiable du terrain de jeu
- [ ] Détection basique d'un joueur

### Phase 2 - Automatisation
- [ ] Tracking multi-objets robuste
- [ ] Détection automatique des contacts balle-joueur
- [ ] Génération automatique des shorts

### Phase 3 - Optimisation
- [ ] Interface utilisateur graphique
- [ ] Traitement cloud/GPU
- [ ] Gestion de multiples matchs

## Contribution

1. Fork le repository
2. Crée une branche pour ta fonctionnalité
3. Développe et teste ton module
4. Soumets une Pull Request

## Technologies utilisées

- **Python 3.8+** - Langage principal
- **OpenCV** - Traitement d'images et vidéos
- **yt-dlp** - Téléchargement YouTube
- **moviepy** - Manipulation vidéo
- **NumPy** - Calculs numériques
- **FFmpeg** - Codec vidéo

## Licence

Ce projet est à des fins éducatives et de recherche personnelle.

## Support

Pour les questions techniques, ouvre une issue sur GitHub ou consulte la documentation dans `/docs/`.
