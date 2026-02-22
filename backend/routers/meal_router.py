from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import date, datetime
from core.database import get_db
from core.dependencies import get_current_user
from models.meal_log import MealLog
from models.food_item import FoodItem
from schemas.meal_schema import MealLogCreate, MealLogResponse
from schemas.food_schema import FoodItemCreate
from pydantic import BaseModel

router = APIRouter()

@router.post("/log", response_model=MealLogResponse)
def log_meal(
    meal_in: MealLogCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    # Ensure food item exists
    food = db.query(FoodItem).filter(FoodItem.id == meal_in.food_item_id).first()
    if not food:
        raise HTTPException(status_code=404, detail="Food item not found")

    new_log = MealLog(
        user_id=current_user.id,
        food_item_id=meal_in.food_item_id,
        meal_type=meal_in.meal_type,
        quantity=meal_in.quantity,
        consumed_at=meal_in.consumed_at or datetime.utcnow()
    )
    db.add(new_log)
    db.commit()
    db.refresh(new_log)
    return new_log


class QuickLogRequest(BaseModel):
    food: FoodItemCreate
    meal_type: str  # Breakfast, Lunch, Dinner, Snack
    quantity: float = 1.0


@router.post("/quick-log", response_model=MealLogResponse)
def quick_log_meal(
    req: QuickLogRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Create a food item and log it as a meal in one step."""
    # Create or find the food item
    food = FoodItem(**req.food.model_dump())
    db.add(food)
    db.commit()
    db.refresh(food)

    new_log = MealLog(
        user_id=current_user.id,
        food_item_id=food.id,
        meal_type=req.meal_type,
        quantity=req.quantity,
        consumed_at=datetime.utcnow(),
    )
    db.add(new_log)
    db.commit()
    db.refresh(new_log)
    return new_log

@router.get("/today", response_model=List[MealLogResponse])
def get_today_meals(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    today = date.today()
    return db.query(MealLog).filter(
        MealLog.user_id == current_user.id,
        func.date(MealLog.consumed_at) == today
    ).all()

@router.delete("/{meal_id}")
def delete_meal(
    meal_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    log = db.query(MealLog).filter(
        MealLog.id == meal_id,
        MealLog.user_id == current_user.id
    ).first()
    
    if not log:
        raise HTTPException(status_code=404, detail="Meal log not found")
        
    db.delete(log)
    db.commit()
    return {"status": "success"}
