from sqlalchemy import Column, Integer, BigInteger, Float, DateTime
from datetime import datetime
from core.database import Base


class WaterLog(Base):
    __tablename__ = "bot_water_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_telegram_id = Column(BigInteger, index=True, nullable=False)
    amount_ml = Column(Integer, nullable=False)
    logged_at = Column(DateTime, default=datetime.utcnow)
