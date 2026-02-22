import requests
from typing import List
from core.config import settings
from schemas.food_schema import FoodItemCreate

class NutritionService:
    @staticmethod
    def search_usda_food(query: str) -> List[FoodItemCreate]:
        if not settings.USDA_API_KEY:
            return []
            
        url = "https://api.nal.usda.gov/fdc/v1/foods/search"
        params = {
            "api_key": settings.USDA_API_KEY,
            "query": query,
            "pageSize": 10
        }
        
        response = requests.get(url, params=params)
        if response.status_code != 200:
            return []
            
        data = response.json()
        results = []
        
        for food in data.get("foods", []):
            nutrients = {n["nutrientName"]: n["value"] for n in food.get("foodNutrients", [])}
            
            results.append(FoodItemCreate(
                name=food["description"],
                brand=food.get("brandOwner"),
                calories=float(nutrients.get("Energy", 0)),
                protein=float(nutrients.get("Protein", 0)),
                carbs=float(nutrients.get("Carbohydrate, by difference", 0)),
                fats=float(nutrients.get("Total lipid (fat)", 0)),
                fiber=float(nutrients.get("Fiber, total dietary", 0)),
                sugar=float(nutrients.get("Sugars, total including NLEA", 0)),
                serving_size="100g"
            ))
            
        return results
