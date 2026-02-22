"""USDA FoodData Central search service."""
import logging
import requests
from core.config import settings

logger = logging.getLogger(__name__)

USDA_SEARCH_URL = "https://api.nal.usda.gov/fdc/v1/foods/search"


def search_usda(query: str, max_results: int = 5) -> list[dict]:
    """Search USDA FoodData Central for nutrition info."""
    try:
        params = {
            "api_key": settings.USDA_API_KEY,
            "query": query,
            "pageSize": max_results,
            "dataType": ["Survey (FNDDS)", "Foundation", "SR Legacy"],
        }
        resp = requests.get(USDA_SEARCH_URL, params=params, timeout=10)
        data = resp.json()
        results = []

        for food in data.get("foods", [])[:max_results]:
            nutrients = {n["nutrientName"]: n.get("value", 0) for n in food.get("foodNutrients", [])}
            results.append({
                "name": food.get("description", "Unknown"),
                "brand": food.get("brandName", ""),
                "portion_desc": "100g",
                "portion_grams": 100,
                "calories": round(nutrients.get("Energy", 0)),
                "protein_g": round(nutrients.get("Protein", 0), 1),
                "carbs_g": round(nutrients.get("Carbohydrate, by difference", 0), 1),
                "fat_g": round(nutrients.get("Total lipid (fat)", 0), 1),
                "fiber_g": round(nutrients.get("Fiber, total dietary", 0), 1),
                "sugar_g": round(nutrients.get("Sugars, total including NLEA", 0), 1),
                "sodium_mg": round(nutrients.get("Sodium, Na", 0), 1),
                "source": "usda",
            })

        return results
    except Exception as e:
        logger.error("USDA search failed for '%s': %s", query, e)
        return []
