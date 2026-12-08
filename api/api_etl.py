
import requests
import csv
from pathlib import Path

# ---------------------------------
# 1. Project Paths
# ---------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

output_dir = BASE_DIR / "output"
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "products.csv"

# ---------------------------------
# 2. API Configuration
# ---------------------------------

url = "https://dummyjson.com/products?limit=10"

# ---------------------------------
# 3. Extract, Transform & Load
# ---------------------------------

try:
    # Extract
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    data = response.json()

    if not isinstance(data, dict):
        raise ValueError("Unexpected API response format")

    products = data.get("products")

    if not isinstance(products, list):
        raise ValueError("Products list is missing or invalid")

    print(f"Successfully fetched {len(products)} products")

    # Transform
    clean_products = []
    rejected_count = 0

    for product in products:
        try:
            if not isinstance(product, dict):
                raise TypeError("Product must be a dictionary")

            title = product["title"]
            category = product["category"]

            if not isinstance(title, str):
                raise TypeError("Product title must be text")

            if not isinstance(category, str):
                raise TypeError("Product category must be text")

            clean_product = {
                "product_id": product["id"],
                "title": title.strip(),
                "price": float(product["price"]),
                "category": category,
                "stock": int(product["stock"])
            }

            clean_products.append(clean_product)

        except (KeyError, TypeError, ValueError) as error:
            rejected_count += 1
            print(f"Rejected product: {error}")

    # Load
    if clean_products:

        with open(
            output_file,
            mode="w",
            newline="",
            encoding="utf-8"
        ) as file:

            fieldnames = [
                "product_id",
                "title",
                "price",
                "category",
                "stock"
            ]

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(clean_products)

        print("Products saved successfully!")

    else:
        print("No valid products to save!")

    # Final Summary
    print("------------------------")
    print(f"Total fetched: {len(products)}")
    print(f"Clean products: {len(clean_products)}")
    print(f"Rejected products: {rejected_count}")
    print("------------------------")

except requests.exceptions.RequestException as error:
    print(f"API connection error: {error}")

except (ValueError, TypeError) as error:
    print(f"API data error: {error}")

except OSError as error:
    print(f"File error: {error}")
