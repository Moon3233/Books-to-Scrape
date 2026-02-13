# Books Online — Surveillance des prix (Books to Scrape)

Projet de surveillance des prix pour le site [Books to Scrape](https://books.toscrape.com/).  
Le script extrait les données produit (titre, prix, catégorie, etc.) et les enregistre en CSV.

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

### Phase 1 — Une page produit

Extrait les données d’**un** livre et les enregistre dans un fichier CSV.

```bash
python phase1_scrape_product.py
```

- **Résultat :** création du fichier `product.csv` à la racine du projet (en-têtes : `product_page_url`, `universal_ product_code`, `title`, `price_including_tax`, `price_excluding_tax`, `number_available`, `product_description`, `category`, `review_rating`, `image_url`).
- La page utilisée par défaut est configurable dans le script (`DEFAULT_PRODUCT_URL`).

Les fichiers CSV générés ne sont **pas** versionnés (voir `.gitignore`). Pour obtenir des données, il suffit d’exécuter le script ci-dessus.

---

## Structure du projet

| Fichier / dossier      | Rôle |
|------------------------|------|
| `phase1_scrape_product.py` | Script Phase 1 : scrape une page produit → CSV |
| `requirements.txt`    | Dépendances Python (`requests`, `beautifulsoup4`) |
| `venv/`                | Environnement virtuel (à créer, non versionné) |
| `product.csv`         | Fichier généré par la Phase 1 (non versionné) |

---

## Dépendances

- **requests** : requêtes HTTP vers le site
- **beautifulsoup4** : parsing du HTML pour extraire les données

Versions minimales indiquées dans `requirements.txt`.
