"""
Phase 2 — Books to Scrape : extraction de toute une catégorie vers un seul CSV.
Réutilise la logique de la Phase 1 (scrape_product_page) et gère la pagination
des pages catégorie.
"""

import csv
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

# Réutilisation de la Phase 1
from phase1_scrape_product import CSV_HEADERS, scrape_product_page


# Catégorie par défaut
DEFAULT_CATEGORY_URL = "https://books.toscrape.com/catalogue/category/books/mystery_3/index.html"


def get_category_product_urls(category_url: str) -> list[str]:
    """
    Consulte la (ou les) page(s) de la catégorie et retourne la liste des URL
    de page produit pour chaque livre. Gère la pagination automatiquement
    (suivant le lien "next" tant qu'il existe).
    """
    product_urls: list[str] = []
    current_url: str | None = category_url

    while current_url:
        response = requests.get(current_url, timeout=10)
        response.raise_for_status()
        response.encoding = "utf-8"
        soup = BeautifulSoup(response.text, "html.parser")

        # Liens vers les pages produit : chaque livre est dans <article class="product_pod"> avec <h3><a href="...">
        for link in soup.select("article.product_pod h3 a"):
            href = link.get("href")
            if href:
                full_url = urljoin(current_url, href)
                product_urls.append(full_url)

        # Pagination : s'il y a un lien "next", on passe à la page suivante
        next_li = soup.select_one("ul.pager li.next")
        if next_li and next_li.find("a"):
            next_href = next_li.find("a").get("href")
            current_url = urljoin(current_url, next_href) if next_href else None
        else:
            current_url = None

    return product_urls


def write_products_to_csv(products: list[dict], csv_path: str) -> None:
    """
    Écrit toutes les données produit dans un seul fichier CSV (en-têtes + une ligne par livre).
    Utilise les mêmes en-têtes que la Phase 1 (CSV_HEADERS).
    """
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS, quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        writer.writerows(products)


def main() -> None:
    category_url = DEFAULT_CATEGORY_URL
    csv_path = "category_travel.csv"

    print(f"Catégorie : {category_url}")
    print("Récupération des URLs des pages produit…")
    product_urls = get_category_product_urls(category_url)
    print(f"  → {len(product_urls)} livre(s) trouvé(s)")

    products: list[dict] = []
    for i, url in enumerate(product_urls, start=1):
        print(f"  [{i}/{len(product_urls)}] {url.split('/')[-2]}…")
        data = scrape_product_page(url)
        if data:
            products.append(data)
        else:
            print(f"    ⚠ Échec extraction, ignoré.")

    if not products:
        print("Aucune donnée à enregistrer.")
        return

    write_products_to_csv(products, csv_path)
    print(f"\nDonnées enregistrées dans {csv_path} ({len(products)} ligne(s)).")


if __name__ == "__main__":
    main()
