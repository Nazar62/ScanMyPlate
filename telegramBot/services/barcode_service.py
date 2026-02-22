"""Barcode lookup via Open Food Facts API."""
import logging
import requests

logger = logging.getLogger(__name__)

OPEN_FOOD_FACTS_URL = "https://world.openfoodfacts.org/api/v2/product/{barcode}.json"


def lookup_barcode(barcode: str) -> dict | None:
    """Look up a product by barcode on Open Food Facts."""
    try:
        url = OPEN_FOOD_FACTS_URL.format(barcode=barcode)
        resp = requests.get(url, timeout=10)
        data = resp.json()

        if data.get("status") != 1:
            return None

        product = data.get("product", {})
        nutriments = product.get("nutriments", {})

        return {
            "name": product.get("product_name", "Unknown Product"),
            "brand": product.get("brands", ""),
            "portion_desc": product.get("serving_size", "100g"),
            "portion_grams": int(product.get("serving_quantity", 100) or 100),
            "calories": round(nutriments.get("energy-kcal_100g", 0)),
            "protein_g": round(nutriments.get("proteins_100g", 0), 1),
            "carbs_g": round(nutriments.get("carbohydrates_100g", 0), 1),
            "fat_g": round(nutriments.get("fat_100g", 0), 1),
            "fiber_g": round(nutriments.get("fiber_100g", 0), 1),
            "sugar_g": round(nutriments.get("sugars_100g", 0), 1),
            "sodium_mg": round(nutriments.get("sodium_100g", 0) * 1000, 1),
            "source": "barcode",
            "image_url": product.get("image_url", ""),
        }
    except Exception as e:
        logger.error("Barcode lookup failed for %s: %s", barcode, e)
        return None
