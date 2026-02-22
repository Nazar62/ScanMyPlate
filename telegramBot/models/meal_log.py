from sqlalchemy import Column, Integer, BigInteger, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from core.database import Base


class MealLog(Base):
    __tablename__ = "bot_meal_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_telegram_id = Column(BigInteger, index=True, nullable=False)
    food_item_id = Column(Integer, ForeignKey("bot_food_items.id"), nullable=False)

    meal_type = Column(String, nullable=False)  # breakfast, lunch, dinner, snack
    quantity = Column(Float, default=1.0)
    consumed_at = Column(DateTime, default=datetime.utcnow)

    food_item = relationship("FoodItem")
