"""
Phase 4 — Books to Scrape : script complet (phases 1 à 4).
Réutilise les fonctions des scripts phase1, phase2 et phase3 pour :
- extraire toutes les catégories,
- scraper tous les livres (avec pagination),
- écrire un CSV par catégorie dans data/,
- télécharger et enregistrer l'image de chaque produit dans images/<catégorie>/.
Un seul script à lancer pour tout faire.
"""

import re
from pathlib import Path

import requests

# Réutilisation des phases précédentes
from phase1_scrape_product import CSV_HEADERS, scrape_product_page
from phase2_scrape_category import get_category_product_urls, write_products_to_csv
from phase3_scrape_all_categories import (
    BASE_URL,
    OUTPUT_DIR,
    category_name_to_filename,
    get_all_categories,
)

# Limiter le nombre de catégories pour un test rapide (None = toutes)
MAX_CATEGORIES: int | None = None  # Mettre 2 ou 3 pour un test rapide

IMAGES_DIR = Path("images")


def get_image_extension(image_url: str) -> str:
    """Retourne l'extension du fichier image à partir de l'URL (ex. jpg). Par défaut : jpg."""
    if not image_url or "." not in image_url:
        return "jpg"
    return image_url.rstrip("/").split(".")[-1].split("?")[0] or "jpg"


def sanitize_for_path(name: str) -> str:
    """Transforme un nom (ex. catégorie) en chaîne sûre pour un dossier (minuscules, _ à la place des espaces)."""
    if not name:
        return "unknown"
    safe = name.lower().strip()
    safe = re.sub(r"[^\w\s-]", "", safe)
    safe = re.sub(r"[-\s]+", "_", safe)
    return safe or "unknown"


def download_product_image(image_url: str, save_path: Path) -> bool:
    """
    Télécharge l'image depuis image_url et l'enregistre dans save_path.
    Crée les dossiers parents si nécessaire. Retourne True en cas de succès.
    """
    if not image_url:
        return False
    try:
        response = requests.get(image_url, timeout=10, stream=True)
        response.raise_for_status()
        save_path.parent.mkdir(parents=True, exist_ok=True)
        with open(save_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        return True
    except Exception:
        return False


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    print("Récupération de la liste des catégories…")
    categories = get_all_categories(BASE_URL)
    if MAX_CATEGORIES is not None:
        categories = categories[:MAX_CATEGORIES]
        print(f"  → (test) {len(categories)} catégorie(s) traitée(s)\n")
    else:
        print(f"  → {len(categories)} catégorie(s) trouvée(s)\n")

    for idx, (category_name, category_url) in enumerate(categories, start=1):
        print(f"[{idx}/{len(categories)}] {category_name}")

        product_urls = get_category_product_urls(category_url)
        if not product_urls:
            print(f"  → Aucun livre, ignoré.\n")
            continue

        products: list[dict] = []
        category_images_dir = IMAGES_DIR / sanitize_for_path(category_name)

        for i, url in enumerate(product_urls, start=1):
            data = scrape_product_page(url)
            if data:
                products.append(data)
                # Téléchargement de l'image (Phase 4)
                upc = (data.get("universal_ product_code", "") or "unknown").strip()
                ext = get_image_extension(data.get("image_url", ""))
                image_path = category_images_dir / f"{upc}.{ext}"
                download_product_image(data.get("image_url", ""), image_path)
            if i % 10 == 0 or i == len(product_urls):
                print(f"  → {i}/{len(product_urls)} livre(s) traité(s)", end="\r")

        if not products:
            print(f"  → Aucune donnée extraite.\n")
            continue

        csv_path = OUTPUT_DIR / category_name_to_filename(category_name)
        write_products_to_csv(products, str(csv_path))
        print(f"  → {len(products)} livre(s) → {csv_path} | images → {category_images_dir}")

    print("\nTerminé.")


if __name__ == "__main__":
    main()
