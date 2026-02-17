# Books Online — Surveillance des prix (Books to Scrape)

Projet de surveillance des prix pour le site [Books to Scrape](https://books.toscrape.com/).  
Les scripts extraient les données produit (titre, prix, catégorie, etc.), les enregistrent en CSV et téléchargent les images de couverture.

---

## Prérequis

- **Python 3.12** (ou 3.10+)
- Un environnement virtuel (recommandé)

---

## Installation

1. **Cloner le dépôt** (ou ouvrir le dossier du projet).

2. **Créer et activer l’environnement virtuel :**
   ```bash
   python3 -m venv venv
   source venv/bin/activate          # Linux / macOS
   # ou : venv\Scripts\activate     # Windows
   ```

3. **Installer les dépendances :**
   ```bash
   pip install -r requirements.txt
   ```

---

## Exécution

### Option recommandée : Phase 4 — Tout en un

Un seul script exécute l’ensemble du processus : extraction de toutes les catégories, scrape de tous les livres (avec pagination), écriture d’un CSV par catégorie et téléchargement des images.

```bash
python phase4_download_images.py
```

- **Résultat :**
  - Dossier `data/` : un fichier CSV par catégorie (ex. `data/travel.csv`).
  - Dossier `images/` : sous-dossiers par catégorie contenant les images de couverture (ex. `images/travel/xxx.jpg`).
- En-têtes CSV : `product_page_url`, `universal_ product_code`, `title`, `price_including_tax`, `price_excluding_tax`, `number_available`, `product_description`, `category`, `review_rating`, `image_url`.
- Pour un test rapide, modifier `MAX_CATEGORIES` dans le script (ex. `2` ou `3`).

---

### Phase 1 — Une page produit

Extrait les données d’**un** livre et les enregistre dans un fichier CSV.

```bash
python phase1_scrape_product.py
```

- **Résultat :** création du fichier `product.csv` à la racine du projet.
- La page utilisée par défaut est configurable dans le script (`DEFAULT_PRODUCT_URL`).

---

### Phase 2 — Une catégorie

Extrait les données de **tous les livres** d’une catégorie (avec pagination) et écrit un seul CSV.

```bash
python phase2_scrape_category.py
```

- **Résultat :** un fichier CSV pour la catégorie configurée dans le script (ex. `travel`).

---

### Phase 3 — Toutes les catégories

Extrait les données de **tous les livres** de **toutes les catégories** et écrit un CSV par catégorie dans `data/`.

```bash
python phase3_scrape_all_categories.py
```

- **Résultat :** dossier `data/` avec un fichier CSV par catégorie.

---

Les fichiers CSV et le dossier `images/` générés ne sont **pas** versionnés (voir `.gitignore`). Pour obtenir des données, il suffit d’exécuter les scripts ci-dessus.

---

## Structure du projet

| Fichier / dossier           | Rôle |
|-----------------------------|------|
| `phase1_scrape_product.py`  | Phase 1 : scrape une page produit → `product.csv` |
| `phase2_scrape_category.py` | Phase 2 : scrape une catégorie (pagination) → CSV |
| `phase3_scrape_all_categories.py` | Phase 3 : toutes les catégories → un CSV par catégorie dans `data/` |
| `phase4_download_images.py` | Phase 4 : tout en un (catégories + CSV + téléchargement des images) |
| `requirements.txt`         | Dépendances Python (`requests`, `beautifulsoup4`) |
| `venv/`                     | Environnement virtuel (à créer, non versionné) |
| `data/`                     | CSV par catégorie (généré, non versionné) |
| `images/`                   | Images par catégorie (généré, non versionné) |
| `product.csv`               | Fichier généré par la Phase 1 (non versionné) |

---

## Dépendances

- **requests** : requêtes HTTP vers le site (pages HTML et téléchargement des images).
- **beautifulsoup4** : parsing du HTML pour extraire les données.

Versions minimales indiquées dans `requirements.txt`. Aucun module dédié aux images : le téléchargement utilise `requests.get()` et l’écriture se fait en binaire avec les fichiers standards Python.
