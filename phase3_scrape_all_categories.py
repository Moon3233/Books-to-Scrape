"""
Phase 3 — Books to Scrape : extraction de toutes les catégories.
Consulte le site, extrait toutes les catégories disponibles, puis pour chaque
catégorie extrait les données produit de tous les livres et écrit un fichier
CSV distinct par catégorie.
Réutilise la Phase 1 (scrape_product_page) et la Phase 2 (get_category_product_urls, write_products_to_csv).
"""

import re
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from phase1_scrape_product import CSV_HEADERS, scrape_product_page
from phase2_scrape_category import get_category_product_urls, write_products_to_csv


BASE_URL = "https://books.toscrape.com/"
# Dossier où seront enregistrés les CSV (un par catégorie)
OUTPUT_DIR = Path("data")
# Limiter le nombre de catégories pour un test rapide (None = toutes)
MAX_CATEGORIES: int | None = None  # Mettre 2 ou 3 pour un test rapide


def get_all_categories(site_url: str = BASE_URL) -> list[tuple[str, str]]:
    """
    Consulte la page d'accueil du site et retourne la liste des catégories
    sous forme de (nom, url absolue). Exclut le lien générique "Books".
    """
    response = requests.get(site_url, timeout=10)
    response.raise_for_status()
    response.encoding = "utf-8"
    soup = BeautifulSoup(response.text, "html.parser")

    categories: list[tuple[str, str]] = []
    for link in soup.select(".side_categories ul li a"):
        name = link.get_text(strip=True)
        href = link.get("href")
        if not href:
            continue
        # Exclure "Books" (catégorie parente sans page produit spécifique)
        if name == "Books":
            continue
        full_url = urljoin(site_url, href)
        categories.append((name, full_url))

    return categories


def category_name_to_filename(name: str) -> str:
    """
    Transforme un nom de catégorie en nom de fichier sûr (sans espaces ni caractères spéciaux).
    Ex. "Science Fiction" -> "science_fiction.csv"
    """
    safe = name.lower().strip()
    safe = re.sub(r"[^\w\s-]", "", safe)
    safe = re.sub(r"[-\s]+", "_", safe)
    return f"{safe}.csv" if safe else "category.csv"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Récupération de la liste des catégories…")
    categories = get_all_categories()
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
        for i, url in enumerate(product_urls, start=1):
            data = scrape_product_page(url)
            if data:
                products.append(data)
            if i % 10 == 0 or i == len(product_urls):
                print(f"  → {i}/{len(product_urls)} livre(s) traité(s)", end="\r")

        if not products:
            print(f"  → Aucune donnée extraite.\n")
            continue

        csv_path = OUTPUT_DIR / category_name_to_filename(category_name)
        write_products_to_csv(products, str(csv_path))
        print(f"  → {len(products)} livre(s) → {csv_path}")

    print("\nTerminé.")


if __name__ == "__main__":
    main()
