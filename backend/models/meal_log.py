from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from core.database import Base

class MealLog(Base):
    __tablename__ = "meal_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    food_item_id = Column(Integer, ForeignKey("food_items.id"), nullable=False)
    
    meal_type = Column(String, nullable=False)  # Breakfast, Lunch, Dinner, Snack
    quantity = Column(Float, default=1.0)  # Multiplier for serving size
    consumed_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User")
    food_item = relationship("FoodItem")
