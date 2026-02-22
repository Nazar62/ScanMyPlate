from sqlalchemy import Column, Integer, BigInteger, Float, DateTime
from datetime import datetime
from core.database import Base


class WeightLog(Base):
    __tablename__ = "bot_weight_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_telegram_id = Column(BigInteger, index=True, nullable=False)
    weight_kg = Column(Float, nullable=False)
    logged_at = Column(DateTime, default=datetime.utcnow)
