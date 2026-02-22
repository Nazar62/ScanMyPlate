"""Report generation service — aggregates daily/weekly data."""
import logging
from datetime import date, timedelta, datetime
from sqlalchemy.orm import Session
from sqlalchemy import func
from models.meal_log import MealLog
from models.food_item import FoodItem

logger = logging.getLogger(__name__)


def get_daily_totals(db: Session, telegram_id: int, target_date: date) -> dict:
    """Get total nutrition for a specific day."""
    start = datetime.combine(target_date, datetime.min.time())
    end = datetime.combine(target_date, datetime.max.time())

    logs = db.query(MealLog).filter(
        MealLog.user_telegram_id == telegram_id,
        MealLog.consumed_at >= start,
        MealLog.consumed_at <= end,
    ).all()

    totals = {"calories": 0, "protein_g": 0, "carbs_g": 0, "fat_g": 0, "fiber_g": 0, "meal_count": 0}
    meals_by_type = {"breakfast": [], "lunch": [], "dinner": [], "snack": []}

    for log in logs:
        fi = db.query(FoodItem).filter(FoodItem.id == log.food_item_id).first()
        if not fi:
            continue
        q = log.quantity
        totals["calories"] += fi.calories * q
        totals["protein_g"] += fi.protein_g * q
        totals["carbs_g"] += fi.carbs_g * q
        totals["fat_g"] += fi.fat_g * q
        totals["fiber_g"] += fi.fiber_g * q
        totals["meal_count"] += 1

        mt = log.meal_type.lower() if log.meal_type else "snack"
        if mt in meals_by_type:
            meals_by_type[mt].append(f"{fi.name} {int(fi.calories * q)}kcal")
        else:
            meals_by_type["snack"].append(f"{fi.name} {int(fi.calories * q)}kcal")

    # Round
    for k in ["calories", "protein_g", "carbs_g", "fat_g", "fiber_g"]:
        totals[k] = round(totals[k], 1)

    totals["meals_by_type"] = meals_by_type
    return totals


def get_weekly_summary(db: Session, telegram_id: int, end_date: date = None) -> list[dict]:
    """Get daily totals for the past 7 days."""
    if end_date is None:
        end_date = date.today()
    days = []
    for i in range(6, -1, -1):
        d = end_date - timedelta(days=i)
        totals = get_daily_totals(db, telegram_id, d)
        days.append({"date": d.isoformat(), **totals})
    return days
