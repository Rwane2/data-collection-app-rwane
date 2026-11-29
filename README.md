# Application de collecte de données

Application Streamlit en français pour collecter, explorer et visualiser des données issues de Books to Scrape, Gaaraas, Dakar-auto et de bulletins météorologiques PDF.

## Contenu du dépôt

Ce dépôt contient le code et les dépendances uniquement. Les jeux de données, les bulletins PDF et la base SQLite locale ne sont pas inclus. Les données de livres comportent des descriptions reproduites depuis le site source ; vérifiez les droits et conditions d’utilisation avant de les redistribuer.

## Prérequis

- Python 3.9 ou version ultérieure
- Une base SQLite `data_collection.db` contenant les tables `books_clean`, `gaaraas_clean`, `dakar_auto_clean`, `meteo_clean`, ainsi que les tables brutes correspondantes (`books_raw`, `gaaraas_raw`, `dakar_auto_raw`, `meteo_raw`)

## Installation et lancement

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

L’application lit `data_collection.db` depuis le répertoire courant. Le script `build_db.py` peut créer cette base à partir de fichiers CSV `*_clean.csv` et `*_raw.csv` placés à la racine du projet. Il supprime la base existante avant de la reconstruire.

## Fonctionnalités

- Scraping de livres et d’annonces de véhicules
- Extraction de tableaux de bulletins météorologiques PDF téléversés
- Téléchargement des données brutes
- Tableaux de bord interactifs des données nettoyées
- Liens vers les formulaires d’évaluation

## Dépendances

Les bibliothèques Python nécessaires sont listées dans [`requirements.txt`](requirements.txt).
