from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from .food_schema import FoodItemResponse

class MealLogBase(BaseModel):
    food_item_id: int
    meal_type: str  # Breakfast, Lunch, Dinner, Snack
    quantity: float = 1.0

class MealLogCreate(MealLogBase):
    consumed_at: Optional[datetime] = None

class MealLogResponse(MealLogBase):
    id: int
    user_id: int
    consumed_at: datetime
    food_item: FoodItemResponse

    class Config:
        from_attributes = True
