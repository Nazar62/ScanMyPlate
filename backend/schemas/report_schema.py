from pydantic import BaseModel
from typing import List, Dict
from datetime import date
from .meal_schema import MealLogResponse

class DailyTotals(BaseModel):
    calories: float
    protein: float
    carbs: float
    fats: float
    fiber: float
    sugar: float

class DailyReport(BaseModel):
    date: date
    totals: DailyTotals
    goal_percentage: float
    meals: List[MealLogResponse]

class WeeklyReport(BaseModel):
    start_date: date
    end_date: date
    daily_stats: Dict[str, DailyTotals]
    averages: DailyTotals
    insights: List[str]

class MonthlyReport(BaseModel):
    month: str  # YYYY-MM
    total_logs: int
    summary: DailyTotals
