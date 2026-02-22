from sqlalchemy import Column, Integer, BigInteger, String, Float, Boolean, JSON, DateTime
from datetime import datetime
from core.database import Base


class User(Base):
    __tablename__ = "bot_users"

    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(BigInteger, unique=True, index=True, nullable=False)
    username = Column(String, nullable=True)
    full_name = Column(String, nullable=True)

    # Profile
    age = Column(Integer, nullable=True)
    gender = Column(String, nullable=True)
    height = Column(Float, nullable=True)
    weight = Column(Float, nullable=True)
    goal = Column(String, nullable=True)
    activity_level = Column(String, nullable=True)
    dietary_restrictions = Column(JSON, default=[])

    # Calculated targets
    bmr = Column(Integer, nullable=True)
    tdee = Column(Integer, nullable=True)
    daily_calories = Column(Integer, nullable=True)
    protein_g = Column(Integer, nullable=True)
    carbs_g = Column(Integer, nullable=True)
    fat_g = Column(Integer, nullable=True)
    fiber_g = Column(Integer, nullable=True)
    water_ml = Column(Integer, nullable=True)

    # Meta
    is_onboarded = Column(Boolean, default=False)
    photo_analyses_today = Column(Integer, default=0)
    last_analysis_date = Column(String, nullable=True)
    timezone_offset = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
