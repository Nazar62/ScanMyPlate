from pydantic import BaseModel
from typing import Optional, List

class FoodItemBase(BaseModel):
    name: str
    brand: Optional[str] = None
    calories: float
    protein: float
    carbs: float
    fats: float
    fiber: float = 0.0
    sugar: float = 0.0
    serving_size: Optional[str] = None
    image_url: Optional[str] = None

class FoodItemCreate(FoodItemBase):
    pass

class FoodItemResponse(FoodItemBase):
    id: int

    class Config:
        from_attributes = True

class NutritionResponse(BaseModel):
    name: str
    estimated_grams: float
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: float
    sugar_g: float

class AIPhotoAnalysisResponse(BaseModel):
    foods: List[NutritionResponse]
