from datetime import date, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from models.meal_log import MealLog
from schemas.report_schema import DailyReport, DailyTotals, WeeklyReport, MonthlyReport

class ReportService:
    @staticmethod
    def get_daily_report(db: Session, user_id: int, target_date: date) -> DailyReport:
        logs = db.query(MealLog).filter(
            MealLog.user_id == user_id,
            func.date(MealLog.consumed_at) == target_date
        ).all()
        
        totals = DailyTotals(
            calories=sum(log.food_item.calories * log.quantity for log in logs),
            protein=sum(log.food_item.protein * log.quantity for log in logs),
            carbs=sum(log.food_item.carbs * log.quantity for log in logs),
            fats=sum(log.food_item.fats * log.quantity for log in logs),
            fiber=sum(log.food_item.fiber * log.quantity for log in logs),
            sugar=sum(log.food_item.sugar * log.quantity for log in logs),
        )
        
        # Mock goal percentage (assuming 2000 kcal goal)
        goal_percentage = (totals.calories / 2000.0) * 100 if totals.calories > 0 else 0
        
        return DailyReport(
            date=target_date,
            totals=totals,
            goal_percentage=goal_percentage,
            meals=logs
        )

    @staticmethod
    def get_weekly_report(db: Session, user_id: int, target_date: date) -> WeeklyReport:
        start = target_date - timedelta(days=target_date.weekday())  # Monday
        end = start + timedelta(days=6)  # Sunday
        daily_stats = {}

        for i in range(7):
            d = start + timedelta(days=i)
            day_logs = db.query(MealLog).filter(
                MealLog.user_id == user_id,
                func.date(MealLog.consumed_at) == d
            ).all()
            daily_stats[d.isoformat()] = DailyTotals(
                calories=sum(l.food_item.calories * l.quantity for l in day_logs),
                protein=sum(l.food_item.protein * l.quantity for l in day_logs),
                carbs=sum(l.food_item.carbs * l.quantity for l in day_logs),
                fats=sum(l.food_item.fats * l.quantity for l in day_logs),
                fiber=sum(l.food_item.fiber * l.quantity for l in day_logs),
                sugar=sum(l.food_item.sugar * l.quantity for l in day_logs),
            )

        all_totals = list(daily_stats.values())
        n = max(len([t for t in all_totals if t.calories > 0]), 1)
        averages = DailyTotals(
            calories=sum(t.calories for t in all_totals) / n,
            protein=sum(t.protein for t in all_totals) / n,
            carbs=sum(t.carbs for t in all_totals) / n,
            fats=sum(t.fats for t in all_totals) / n,
            fiber=sum(t.fiber for t in all_totals) / n,
            sugar=sum(t.sugar for t in all_totals) / n,
        )

        insights = []
        total_cals = sum(t.calories for t in all_totals)
        if total_cals > 0:
            avg_cals = total_cals / n
            if avg_cals > 2200:
                insights.append("You averaged above 2200 kcal/day this week.")
            if averages.protein < 50:
                insights.append("Your protein intake is low — aim for more lean meats or legumes.")

        return WeeklyReport(
            start_date=start,
            end_date=end,
            daily_stats=daily_stats,
            averages=averages,
            insights=insights,
        )

    @staticmethod
    def get_monthly_report(db: Session, user_id: int, year: int, month: int) -> MonthlyReport:
        from calendar import monthrange
        _, last_day = monthrange(year, month)
        start = date(year, month, 1)
        end = date(year, month, last_day)

        logs = db.query(MealLog).filter(
            MealLog.user_id == user_id,
            func.date(MealLog.consumed_at) >= start,
            func.date(MealLog.consumed_at) <= end,
        ).all()

        summary = DailyTotals(
            calories=sum(l.food_item.calories * l.quantity for l in logs),
            protein=sum(l.food_item.protein * l.quantity for l in logs),
            carbs=sum(l.food_item.carbs * l.quantity for l in logs),
            fats=sum(l.food_item.fats * l.quantity for l in logs),
            fiber=sum(l.food_item.fiber * l.quantity for l in logs),
            sugar=sum(l.food_item.sugar * l.quantity for l in logs),
        )

        return MonthlyReport(
            month=f"{year}-{month:02d}",
            total_logs=len(logs),
            summary=summary,
        )
