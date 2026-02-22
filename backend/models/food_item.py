from sqlalchemy import Column, Integer, String, Float
from core.database import Base

class FoodItem(Base):
    __tablename__ = "food_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    brand = Column(String, nullable=True)
    
    # Nutrition Facts per portion
    calories = Column(Float, nullable=False)
    protein = Column(Float, nullable=False)
    carbs = Column(Float, nullable=False)
    fats = Column(Float, nullable=False)
    fiber = Column(Float, default=0.0)
    sugar = Column(Float, default=0.0)
    
    serving_size = Column(String, nullable=True)  # e.g., "1 bowl", "100g"
    image_url = Column(String, nullable=True)
