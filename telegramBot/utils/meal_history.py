"""Build meal history context for Gemini prompts."""
import logging
from datetime import date, timedelta
from core.database import SessionLocal
from services.report_service import get_daily_totals

logger = logging.getLogger(__name__)


def build_meal_history_context(telegram_id: int, days: int = 7) -> list[dict]:
    """Query last N days of meal logs and format for Gemini context."""
    db = SessionLocal()
    try:
        history = []
        today = date.today()
        for i in range(days - 1, -1, -1):
            d = today - timedelta(days=i)
            totals = get_daily_totals(db, telegram_id, d)
            meals = totals.pop("meals_by_type", {})

            history.append({
                "date": d.isoformat(),
                "meals": meals,
                "totals": {
                    "calories": totals.get("calories", 0),
                    "protein_g": totals.get("protein_g", 0),
                    "carbs_g": totals.get("carbs_g", 0),
                    "fat_g": totals.get("fat_g", 0),
                },
            })
        return history
    finally:
        db.close()


def format_history_for_prompt(history: list[dict]) -> str:
    """Convert history list into a human-readable string for Gemini."""
    if not history:
        return "No meal history available."

    lines = []
    for day in history:
        lines.append(f"\n📅 {day['date']}:")
        meals = day.get("meals", {})
        for meal_type, foods in meals.items():
            if foods:
                lines.append(f"  {meal_type.title()}: {', '.join(foods)}")
        totals = day.get("totals", {})
        lines.append(
            f"  → Total: {totals.get('calories', 0):.0f} kcal | "
            f"P: {totals.get('protein_g', 0):.0f}g | "
            f"C: {totals.get('carbs_g', 0):.0f}g | "
            f"F: {totals.get('fat_g', 0):.0f}g"
        )
    return "\n".join(lines)
