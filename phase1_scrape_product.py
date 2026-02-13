"""
Phase 1 — Books to Scrape : extraction d'une page produit vers CSV.
Extrait les champs demandés et les écrit dans un fichier CSV.
"""

# --- Imports ---
# csv : écriture des fichiers CSV (format tableur)
import csv
# re : expressions régulières pour extraire un nombre du texte "In stock (22 available)"
import re
# urljoin : transforme une URL relative (../../media/...) en URL absolue
from urllib.parse import urljoin

import requests   # envoie la requête HTTP pour récupérer la page
from bs4 import BeautifulSoup   # parse le HTML pour en extraire les données


# --- Constantes ---
BASE_URL = "https://books.toscrape.com/"
# Page produit par défaut (un livre quelconque) ; on pourrait en prendre une autre.
DEFAULT_PRODUCT_URL = "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"

# En-têtes du CSV : doivent correspondre exactement aux clés du dictionnaire retourné par scrape_product_page
CSV_HEADERS = [
    "product_page_url",
    "universal_ product_code",
    "title",
    "price_including_tax",
    "price_excluding_tax",
    "number_available",
    "product_description",
    "category",
    "review_rating",
    "image_url",
]


def scrape_product_page(product_url: str) -> dict | None:
    """
    Visite une page produit et retourne un dictionnaire avec les champs demandés.
    Retourne None en cas d'erreur HTTP ou de page invalide.
    """
    # 1) Récupérer le HTML de la page
    response = requests.get(product_url, timeout=10)
    response.raise_for_status()   # lève une exception si 404, 500, etc.
    response.encoding = "utf-8"   # s'assurer que les caractères (ex. £) sont bien lus

    # 2) Parser le HTML : BeautifulSoup transforme le texte en structure navigable
    soup = BeautifulSoup(response.text, "html.parser")

    # 3) Trouver la table "Product Information" (UPC, prix, disponibilité, etc.)
    table = soup.find("table", class_="table table-striped")
    if not table:
        return None

    # Fonction interne : dans la table, récupérer la valeur d'une ligne à partir du libellé (ex. "UPC" -> "a897fe39...")
    def table_value(label: str) -> str:
        for row in table.find_all("tr"):
            th = row.find("th")   # cellule d'en-tête (libellé)
            td = row.find("td")   # cellule de donnée (valeur)
            if th and td and th.get_text(strip=True) == label:
                return td.get_text(strip=True)
        return ""

    upc = table_value("UPC")
    price_excl = table_value("Price (excl. tax)")
    price_incl = table_value("Price (incl. tax)")
    availability = table_value("Availability")

    # 4) Nombre disponible : le texte est "In stock (22 available)" ; on extrait le nombre avec une regex
    number_available = ""
    match = re.search(r"In stock \((\d+) available\)", availability, re.IGNORECASE)
    if match:
        number_available = match.group(1)   # group(1) = le premier groupe capturant (\d+)

    # 5) Titre du livre : il est dans la balise <h1> en haut de la page
    title_el = soup.find("h1")
    title = title_el.get_text(strip=True) if title_el else ""

    # 6) Description produit : sur le site, elle est dans un <div id="product_description">, le texte est dans le <p> juste après
    desc_block = soup.find(id="product_description")
    product_description = ""
    if desc_block and desc_block.find_next_sibling():
        product_description = desc_block.find_next_sibling().get_text(strip=True)

    # 7) Catégorie : elle apparaît dans le fil d'Ariane (breadcrumb), ex. Home > Books > Poetry > A Light in the Attic
    #    On prend l'avant-dernier élément (Poetry), car le dernier est le titre du livre
    category = ""
    breadcrumb = soup.select(".breadcrumb li")
    if len(breadcrumb) >= 2:
        category = breadcrumb[-2].get_text(strip=True)

    # 8) Note (review_rating) : le site utilise une classe CSS du type "star-rating Three" (One, Two, Three, Four, Five)
    #    On cherche le <p> qui contient "star-rating" et on récupère l'autre classe (Three, Four, etc.)
    review_rating = ""
    rating_el = soup.find("p", class_=lambda c: c and "star-rating" in (c or []))
    if rating_el and rating_el.get("class"):
        classes = rating_el["class"]
        for c in classes:
            if c != "star-rating":
                review_rating = c
                break

    # 9) URL de l'image : l'attribut src est relatif (../../media/...), urljoin le convertit en URL absolue
    image_url = ""
    img = soup.select_one("#product_gallery img") or soup.select_one(".item.active img")
    if img and img.get("src"):
        image_url = urljoin(product_url, img["src"])

    # 10) On retourne un dictionnaire dont les clés correspondent aux en-têtes du CSV
    return {
        "product_page_url": product_url,
        "universal_ product_code": upc,
        "title": title,
        "price_including_tax": price_incl,
        "price_excluding_tax": price_excl,
        "number_available": number_available,
        "product_description": product_description,
        "category": category,
        "review_rating": review_rating,
        "image_url": image_url,
    }


def write_product_to_csv(product_data: dict, csv_path: str = "product.csv") -> None:
    """
    Écrit une ligne de données produit dans un fichier CSV (en-têtes + 1 ligne).
    - newline="" : évite des lignes vides en trop sous Windows
    - encoding="utf-8" : pour les caractères spéciaux (accents, £)
    - DictWriter : écrit les clés du dictionnaire en colonnes, dans l'ordre de CSV_HEADERS
    """
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS, quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()   # première ligne = noms des colonnes
        writer.writerow(product_data)   # deuxième ligne = les valeurs du livre


def main() -> None:
    """Point d'entrée : on scrape une page produit puis on enregistre le résultat en CSV."""
    product_url = DEFAULT_PRODUCT_URL
    csv_path = "product.csv"

    print(f"Récupération de la page : {product_url}")
    data = scrape_product_page(product_url)

    if not data:
        print("Erreur : impossible d'extraire les données de la page.")
        return

    write_product_to_csv(data, csv_path)
    print(f"Données enregistrées dans {csv_path}")
    # Afficher un résumé : chaque champ avec une valeur tronquée si trop longue
    for key, value in data.items():
        val_preview = (str(value)[:60] + "…") if len(str(value)) > 60 else value
        print(f"  {key}: {val_preview}")


if __name__ == "__main__":
    main()
