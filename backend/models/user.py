from sqlalchemy import Column, Integer, String, Float, JSON, Boolean
from core.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    
    # Profile Info
    age = Column(Integer, nullable=True)
    height = Column(Float, nullable=True)
    weight = Column(Float, nullable=True)
    gender = Column(String, nullable=True)
    activity_level = Column(String, nullable=True)  # Sedentary, Active, Very Active
    dietary_restrictions = Column(JSON, default=[])
    
    is_active = Column(Boolean, default=True)
