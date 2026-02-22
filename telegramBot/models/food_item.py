from sqlalchemy import Column, Integer, BigInteger, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from core.database import Base


class FoodItem(Base):
    __tablename__ = "bot_food_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    brand = Column(String, nullable=True)
    cuisine_type = Column(String, nullable=True)
    portion_desc = Column(String, nullable=True)
    portion_grams = Column(Integer, nullable=True)

    calories = Column(Float, default=0)
    protein_g = Column(Float, default=0)
    carbs_g = Column(Float, default=0)
    fat_g = Column(Float, default=0)
    fiber_g = Column(Float, default=0)
    sugar_g = Column(Float, default=0)
    sodium_mg = Column(Float, default=0)

    health_score = Column(Integer, nullable=True)
    processing_level = Column(String, nullable=True)
    key_nutrients = Column(Text, nullable=True)
    allergens = Column(Text, nullable=True)

    source = Column(String, default="gemini")  # gemini / usda / barcode
    raw_ai_response = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
