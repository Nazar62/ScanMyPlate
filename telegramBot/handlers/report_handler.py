"""Report generation handler — daily, weekly, PDF."""
import io
import logging
from datetime import date
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler, CallbackQueryHandler
from core.database import SessionLocal
from models.user import User
from services.report_service import get_daily_totals, get_weekly_summary
from services.gemini_service import generate_evening_summary
from services.pdf_service import generate_daily_pdf
from utils.formatters import format_daily_summary
from utils.charts import generate_calorie_donut, generate_macro_bars, generate_weekly_chart
from utils.meal_history import build_meal_history_context, format_history_for_prompt
from keyboards.inline_keyboards import get_report_type_keyboard

logger = logging.getLogger(__name__)


def _get_user_and_targets(db, telegram_id):
    user = db.query(User).filter(User.telegram_id == telegram_id).first()
    if not user or not user.is_onboarded:
        return None, {}
    targets = {
        "daily_calories": user.daily_calories or 2000,
        "protein_g": user.protein_g or 100,
        "carbs_g": user.carbs_g or 200,
        "fat_g": user.fat_g or 65,
    }
    return user, targets


async def handle_report(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /report command or 📊 Today's Report button."""
    await update.message.reply_text(
        "📊 <b>Choose Report Type</b>",
        parse_mode="HTML",
        reply_markup=get_report_type_keyboard(),
    )


async def handle_report_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle report type selection."""
    query = update.callback_query
    await query.answer()
    data = query.data
    telegram_id = update.effective_user.id

    db = SessionLocal()
    try:
        user, targets = _get_user_and_targets(db, telegram_id)
        if not user:
            await query.message.reply_text("Please complete setup first with /start")
            return

        if data == "report_daily":
            await _send_daily_report(query.message, db, telegram_id, user, targets, context)
        elif data == "report_weekly":
            await _send_weekly_report(query.message, db, telegram_id, user, targets)
        elif data == "report_pdf":
            await _send_pdf_report(query.message, db, telegram_id, user, targets)
    finally:
        db.close()


async def _send_daily_report(message, db, telegram_id, user, targets, context):
    """Send a full daily report with charts and AI insight."""
    totals = get_daily_totals(db, telegram_id, date.today())

    # Text summary
    summary = format_daily_summary(totals, targets)
    await message.reply_text(summary, parse_mode="HTML")

    # Calorie donut chart
    donut_bytes = generate_calorie_donut(totals["calories"], targets["daily_calories"])
    await message.reply_photo(photo=io.BytesIO(donut_bytes), caption="🍩 Calorie Progress")

    # Macro bars chart
    macro_bytes = generate_macro_bars(totals, targets)
    await message.reply_photo(photo=io.BytesIO(macro_bytes), caption="📊 Macros vs Goals")

    # AI insight
    try:
        profile = {
            "full_name": user.full_name,
            "age": user.age, "gender": user.gender,
            "height": user.height, "weight": user.weight,
            "goal": user.goal, "activity_level": user.activity_level,
            "dietary_restrictions": user.dietary_restrictions or [],
            "daily_calories": user.daily_calories,
            "protein_g": user.protein_g, "carbs_g": user.carbs_g, "fat_g": user.fat_g,
        }
        meals = totals.get("meals_by_type", {})
        log_text = "\n".join(
            f"{mt.title()}: {', '.join(foods)}" for mt, foods in meals.items() if foods
        ) or "No meals logged yet."

        history = build_meal_history_context(telegram_id)
        history_text = format_history_for_prompt(history)
        insight = await generate_evening_summary(profile, log_text, history_text)
        await message.reply_text(f"🤖 <b>AI Insight:</b>\n\n{insight}", parse_mode="HTML")
    except Exception as e:
        logger.error("AI insight error: %s", e)


async def _send_weekly_report(message, db, telegram_id, user, targets):
    """Send a weekly report with chart."""
    weekly = get_weekly_summary(db, telegram_id)

    chart_bytes = generate_weekly_chart(weekly)
    await message.reply_photo(photo=io.BytesIO(chart_bytes), caption="📆 Weekly Calorie Overview")

    # Stats summary
    total_cals = sum(d["calories"] for d in weekly)
    avg_cals = round(total_cals / 7)
    logged_days = sum(1 for d in weekly if d["meal_count"] > 0)

    await message.reply_text(
        f"📆 <b>Weekly Summary</b>\n\n"
        f"Days tracked: {logged_days}/7\n"
        f"Total calories: {total_cals:,.0f}\n"
        f"Avg daily: {avg_cals:,} / {targets['daily_calories']:,} kcal\n"
        f"Avg protein: {sum(d['protein_g'] for d in weekly) / 7:.0f}g / {targets['protein_g']}g",
        parse_mode="HTML",
    )


async def _send_pdf_report(message, db, telegram_id, user, targets):
    """Generate and send a PDF report."""
    totals = get_daily_totals(db, telegram_id, date.today())

    pdf_bytes = generate_daily_pdf(user.full_name, date.today(), totals, targets)
    await message.reply_document(
        document=io.BytesIO(pdf_bytes),
        filename=f"ScanMyPlate_Report_{date.today().isoformat()}.pdf",
        caption="📄 Your daily nutrition report PDF",
    )


def get_report_handlers() -> list:
    return [
        CommandHandler("report", handle_report),
    ]
