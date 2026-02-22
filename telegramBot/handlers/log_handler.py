"""Manual meal logging and water/weight tracking handlers."""
import logging
from datetime import date, datetime
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler, CallbackQueryHandler
from core.database import SessionLocal
from models.user import User
from models.food_item import FoodItem
from models.meal_log import MealLog
from models.water_log import WaterLog
from models.weight_log import WeightLog
from services.nutrition_service import search_usda
from services.barcode_service import lookup_barcode
from services.report_service import get_daily_totals
from utils.formatters import format_daily_summary
from keyboards.meal_keyboard import get_water_amount_keyboard

logger = logging.getLogger(__name__)


async def handle_log_food(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /log command to manually log food by name."""
    if not context.args:
        await update.message.reply_text(
            "📝 <b>Log a meal manually</b>\n\n"
            "Usage: <code>/log food name</code>\n"
            "Example: <code>/log chicken breast 200g</code>",
            parse_mode="HTML",
        )
        return

    query = " ".join(context.args)
    await update.message.reply_text(f"🔍 Searching for '{query}'...")

    results = search_usda(query, max_results=3)
    if not results:
        await update.message.reply_text("No results found. Try a different food name.")
        return

    # Store results for selection
    context.user_data["search_results"] = results

    msg_lines = ["🔎 <b>Search Results</b> (per 100g):\n"]
    for i, food in enumerate(results):
        msg_lines.append(
            f"{i + 1}. <b>{food['name']}</b>\n"
            f"   {food['calories']} kcal | P: {food['protein_g']}g | "
            f"C: {food['carbs_g']}g | F: {food['fat_g']}g"
        )

    msg_lines.append("\nReply with the number (1-3) to log, or /cancel")
    await update.message.reply_text("\n".join(msg_lines), parse_mode="HTML")


async def handle_barcode(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /barcode command."""
    if not context.args:
        await update.message.reply_text(
            "🔢 <b>Barcode Lookup</b>\n\nUsage: <code>/barcode 1234567890</code>",
            parse_mode="HTML",
        )
        return

    code = context.args[0].strip()
    await update.message.reply_text(f"🔍 Looking up barcode {code}...")

    result = lookup_barcode(code)
    if not result:
        await update.message.reply_text("Product not found. Try a different barcode.")
        return

    context.user_data["barcode_result"] = result

    await update.message.reply_text(
        f"📦 <b>{result['name']}</b>\n"
        f"Brand: {result.get('brand', 'N/A')}\n"
        f"Serving: {result.get('portion_desc', '100g')}\n\n"
        f"🔥 {result['calories']} kcal | P: {result['protein_g']}g | "
        f"C: {result['carbs_g']}g | F: {result['fat_g']}g\n\n"
        "Log this as a meal? Reply with meal type:\n"
        "breakfast / lunch / dinner / snack\n"
        "Or /cancel",
        parse_mode="HTML",
    )


async def handle_water(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle water logging via 💧 Log Water button or /water command."""
    await update.message.reply_text(
        "💧 <b>Log Water Intake</b>\n\nChoose an amount:",
        parse_mode="HTML",
        reply_markup=get_water_amount_keyboard(),
    )


async def handle_water_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle water amount button clicks."""
    query = update.callback_query
    await query.answer()

    data = query.data
    if data == "water_custom":
        await query.message.reply_text("Enter water amount in ml (e.g. 300):")
        context.user_data["awaiting_water_ml"] = True
        return

    amount = int(data.replace("water_", ""))
    telegram_id = update.effective_user.id

    db = SessionLocal()
    try:
        log = WaterLog(user_telegram_id=telegram_id, amount_ml=amount)
        db.add(log)
        db.commit()

        # Calculate daily total
        today_start = datetime.combine(date.today(), datetime.min.time())
        today_end = datetime.combine(date.today(), datetime.max.time())
        total = sum(
            w.amount_ml for w in db.query(WaterLog).filter(
                WaterLog.user_telegram_id == telegram_id,
                WaterLog.logged_at >= today_start,
                WaterLog.logged_at <= today_end,
            ).all()
        )

        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        target = user.water_ml or 2500

        await query.edit_message_text(
            f"💧 Logged {amount}ml of water!\n\n"
            f"Today's total: {total}ml / {target}ml ({round(total / max(target, 1) * 100)}%)",
        )
    finally:
        db.close()


async def handle_weight_log(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /weight or ⚖️ Log Weight button."""
    if context.args:
        try:
            weight = float(context.args[0])
        except ValueError:
            await update.message.reply_text("Please enter a valid weight number.")
            return
    else:
        await update.message.reply_text("⚖️ Enter your weight in kg (e.g. <code>/weight 75.5</code>):", parse_mode="HTML")
        return

    telegram_id = update.effective_user.id
    db = SessionLocal()
    try:
        log = WeightLog(user_telegram_id=telegram_id, weight_kg=weight)
        db.add(log)

        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if user:
            user.weight = weight
        db.commit()

        await update.message.reply_text(f"✅ Weight logged: <b>{weight} kg</b>", parse_mode="HTML")
    finally:
        db.close()


def get_log_handlers() -> list:
    return [
        CommandHandler("log", handle_log_food),
        CommandHandler("barcode", handle_barcode),
        CommandHandler("water", handle_water),
        CommandHandler("weight", handle_weight_log),
    ]
