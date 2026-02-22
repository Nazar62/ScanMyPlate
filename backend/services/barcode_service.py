import requests
from typing import Optional
from schemas.food_schema import FoodItemCreate

class BarcodeService:
    @staticmethod
    def lookup_barcode(code: str) -> Optional[FoodItemCreate]:
        url = f"https://world.openfoodfacts.org/api/v0/product/{code}.json"
        response = requests.get(url)
        
        if response.status_code != 200:
            return None
            
        data = response.json()
        if data.get("status") == 0:
            return None
            
        product = data["product"]
        nutriments = product.get("nutriments", {})
        
        return FoodItemCreate(
            name=product.get("product_name", "Unknown Product"),
            brand=product.get("brands"),
            calories=float(nutriments.get("energy-kcal_100g", 0)),
            protein=float(nutriments.get("proteins_100g", 0)),
            carbs=float(nutriments.get("carbohydrates_100g", 0)),
            fats=float(nutriments.get("fat_100g", 0)),
            fiber=float(nutriments.get("fiber_100g", 0)),
            sugar=float(nutriments.get("sugars_100g", 0)),
            serving_size=product.get("serving_size", "100g"),
            image_url=product.get("image_url")
        )
