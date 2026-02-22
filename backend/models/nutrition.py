from sqlalchemy import Column, Integer, Float, ForeignKey
from core.database import Base

class NutritionDetail(Base):
    """
    Optional model for extremely detailed micronutrient tracking
    linked to a specific FoodItem or MealLog.
    """
    __tablename__ = "nutrition_details"

    id = Column(Integer, primary_key=True, index=True)
    food_item_id = Column(Integer, ForeignKey("food_items.id"), nullable=False, unique=True)
    
    # Micros (Example extensions beyond basic macros in FoodItem)
    vitamin_a = Column(Float, default=0.0)
    vitamin_c = Column(Float, default=0.0)
    calcium = Column(Float, default=0.0)
    iron = Column(Float, default=0.0)
    potassium = Column(Float, default=0.0)
    sodium = Column(Float, default=0.0)
