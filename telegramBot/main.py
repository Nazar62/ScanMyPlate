"""ScanMyPlate Telegram Bot — main entry point."""
import logging
import time as _time_mod
from datetime import time, date, datetime, timedelta
from telegram import Update
from telegram.ext import (
    ApplicationBuilder, CallbackQueryHandler, MessageHandler, filters,
)
from core.config import settings
from core.database import init_db, SessionLocal
from services.gemini_service import load_knowledge_base, generate_evening_summary, generate_weekly_insight
from services.report_service import get_daily_totals, get_weekly_summary
from utils.charts import generate_calorie_donut, generate_weekly_chart
from utils.meal_history import build_meal_history_context, format_history_for_prompt
from utils.formatters import format_daily_summary
from models.user import User

# Handlers
from handlers.start_handler import get_start_handler
from handlers.food_handler import get_food_handlers, handle_log_callback
from handlers.log_handler import get_log_handlers, handle_water_callback
from handlers.report_handler import get_report_handlers, handle_report_callback
from handlers.profile_handler import get_profile_handlers
from handlers.settings_handler import get_settings_handlers
from keyboards.main_keyboard import get_main_keyboard

# Logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


# ── TEXT ROUTER for reply keyboard buttons ──
async def handle_text_buttons(update: Update, context) -> None:
    """Route Reply Keyboard button presses to the appropriate handler."""
    text = update.message.text
    if text == "📷 Scan Food":
        await update.message.reply_text(
            "📷 Send me a food photo and I'll analyze it!\n"
            "Or use /log [food] to search by name."
        )
    elif text == "📊 Today's Report":
        from handlers.report_handler import handle_report
        await handle_report(update, context)
    elif text == "💧 Log Water":
        from handlers.log_handler import handle_water
        await handle_water(update, context)
    elif text == "⚖️ Log Weight":
        context.user_data["awaiting_weight"] = True
        await update.message.reply_text("⚖️ Enter your weight in <b>kg</b> (e.g. 75.5):", parse_mode="HTML")
    elif text == "👤 Profile":
        from handlers.profile_handler import handle_profile
        await handle_profile(update, context)
    elif text == "⚙️ Settings":
        from handlers.settings_handler import handle_settings
        await handle_settings(update, context)
    else:
        stripped = text.strip()

        # 1. Awaiting weight entry
        if context.user_data.get("awaiting_weight"):
            try:
                weight = float(stripped)
                if 10 <= weight <= 400:
                    from models.weight_log import WeightLog
                    db = SessionLocal()
                    try:
                        log = WeightLog(user_telegram_id=update.effective_user.id, weight_kg=weight)
                        db.add(log)
                        user = db.query(User).filter(User.telegram_id == update.effective_user.id).first()
                        if user:
                            user.weight = weight
                        db.commit()
                        await update.message.reply_text(f"✅ Weight logged: <b>{weight} kg</b>", parse_mode="HTML")
                    finally:
                        db.close()
                    context.user_data["awaiting_weight"] = False
                    return
                else:
                    await update.message.reply_text("Please enter a weight between 10 and 400 kg.")
                    return
            except ValueError:
                context.user_data["awaiting_weight"] = False
                # Fall through to other handlers below

        # 2. Awaiting custom water amount
        if context.user_data.get("awaiting_water_ml"):
            try:
                amount = int(stripped)
                if 1 <= amount <= 5000:
                    from models.water_log import WaterLog
                    db = SessionLocal()
                    try:
                        log = WaterLog(user_telegram_id=update.effective_user.id, amount_ml=amount)
                        db.add(log)
                        db.commit()
                        await update.message.reply_text(f"💧 Logged {amount}ml of water!")
                    finally:
                        db.close()
                    context.user_data["awaiting_water_ml"] = False
                    return
            except ValueError:
                pass

        # 3. Search result selection (1-5)
        if stripped in ("1", "2", "3", "4", "5") and "search_results" in context.user_data:
            idx = int(stripped) - 1
            results = context.user_data["search_results"]
            if 0 <= idx < len(results):
                food = results[idx]
                context.user_data["selected_food"] = food
                await update.message.reply_text(
                    f"Selected: <b>{food['name']}</b>\n\n"
                    f"Log as which meal? Reply:\n"
                    f"breakfast / lunch / dinner / snack",
                    parse_mode="HTML",
                )
                return

        # 4. Meal type for barcode/search logging
        if stripped.lower() in ("breakfast", "lunch", "dinner", "snack"):
            food = context.user_data.get("selected_food") or context.user_data.get("barcode_result")
            if food:
                from models.food_item import FoodItem
                from models.meal_log import MealLog
                db = SessionLocal()
                try:
                    fi = FoodItem(
                        name=food["name"], brand=food.get("brand"),
                        portion_desc=food.get("portion_desc"),
                        portion_grams=food.get("portion_grams", 100),
                        calories=food.get("calories", 0),
                        protein_g=food.get("protein_g", 0),
                        carbs_g=food.get("carbs_g", 0),
                        fat_g=food.get("fat_g", 0),
                        fiber_g=food.get("fiber_g", 0),
                        sugar_g=food.get("sugar_g", 0),
                        sodium_mg=food.get("sodium_mg", 0),
                        source=food.get("source", "usda"),
                    )
                    db.add(fi)
                    db.flush()

                    ml = MealLog(
                        user_telegram_id=update.effective_user.id,
                        food_item_id=fi.id,
                        meal_type=stripped.lower(),
                        quantity=1.0,
                    )
                    db.add(ml)
                    db.commit()

                    user = db.query(User).filter(User.telegram_id == update.effective_user.id).first()
                    targets = {
                        "daily_calories": user.daily_calories or 2000,
                        "protein_g": user.protein_g or 100,
                        "carbs_g": user.carbs_g or 200,
                        "fat_g": user.fat_g or 65,
                    }
                    totals = get_daily_totals(db, update.effective_user.id, date.today())
                    summary = format_daily_summary(totals, targets)

                    await update.message.reply_text(
                        f"✅ Logged <b>{fi.name}</b> as {stripped.title()}!\n\n{summary}",
                        parse_mode="HTML",
                    )
                finally:
                    db.close()

                context.user_data.pop("selected_food", None)
                context.user_data.pop("barcode_result", None)
                context.user_data.pop("search_results", None)
                return

        # 5. AUTO-DETECT BARCODE: all digits, 8-13 characters long
        if stripped.isdigit() and 8 <= len(stripped) <= 13:
            from services.barcode_service import lookup_barcode
            await update.message.reply_text(f"🔢 Looking up barcode <b>{stripped}</b>...", parse_mode="HTML")
            result = lookup_barcode(stripped)
            if result:
                context.user_data["barcode_result"] = result
                await update.message.reply_text(
                    f"📦 <b>{result['name']}</b>\n"
                    f"🏷 Brand: {result.get('brand') or 'N/A'}\n"
                    f"📏 Serving: {result.get('portion_desc', '100g')}\n\n"
                    f"🔥 {result['calories']} kcal | "
                    f"P: {result['protein_g']}g | "
                    f"C: {result['carbs_g']}g | "
                    f"F: {result['fat_g']}g\n\n"
                    f"Log as which meal? Reply:\n"
                    f"<b>breakfast</b> / <b>lunch</b> / <b>dinner</b> / <b>snack</b>\n"
                    f"Or send another message to skip.",
                    parse_mode="HTML",
                )
            else:
                await update.message.reply_text(
                    f"❌ Barcode <b>{stripped}</b> not found in Open Food Facts.\n"
                    f"Try sending a food photo instead 📷",
                    parse_mode="HTML",
                )
            return

        # 6. DEFAULT: AI Nutritionist Chat — any other text goes to Gemini
        if len(stripped) >= 2:
            telegram_id = update.effective_user.id
            db = SessionLocal()
            try:
                from services.gemini_service import get_nutritionist_advice
                user = db.query(User).filter(User.telegram_id == telegram_id).first()
                if not user or not user.is_onboarded:
                    await update.message.reply_text("Please complete setup first with /start")
                    return

                thinking_msg = await update.message.reply_text("🤔 Thinking...")

                # Track time since last message for greeting logic
                now_ts = _time_mod.time()
                last_ts = context.user_data.get("last_message_ts", 0)
                hours_since_last = (now_ts - last_ts) / 3600 if last_ts else 999
                context.user_data["last_message_ts"] = now_ts

                profile = {
                    "full_name": user.full_name, "age": user.age, "gender": user.gender,
                    "height": user.height, "weight": user.weight, "goal": user.goal,
                    "activity_level": user.activity_level,
                    "dietary_restrictions": user.dietary_restrictions or [],
                    "daily_calories": user.daily_calories,
                    "protein_g": user.protein_g, "carbs_g": user.carbs_g, "fat_g": user.fat_g,
                }

                history = build_meal_history_context(telegram_id)
                history_text = format_history_for_prompt(history)
                response = await get_nutritionist_advice(stripped, profile, history_text, hours_since_last)
                await thinking_msg.delete()
                await update.message.reply_text(response)
            except Exception as e:
                logger.error("AI chat error: %s", e)
                await update.message.reply_text("Sorry, I couldn't process that. Please try again.")
            finally:
                db.close()



# ── SCHEDULED JOBS ──
async def morning_reminder(context) -> None:
    """8 AM: Good morning + daily goal."""
    db = SessionLocal()
    try:
        users = db.query(User).filter(User.is_onboarded == True).all()
        for user in users:
            try:
                await context.bot.send_message(
                    chat_id=user.telegram_id,
                    text=(
                        f"🌅 Good morning {user.full_name}! "
                        f"Today's goal: {user.daily_calories:,} kcal.\n"
                        f"Start strong with a nutritious breakfast! 💪"
                    ),
                    reply_markup=get_main_keyboard(),
                )
            except Exception:
                pass
    finally:
        db.close()


async def lunch_reminder(context) -> None:
    """1 PM: Lunch reminder if breakfast logged but not lunch."""
    db = SessionLocal()
    try:
        users = db.query(User).filter(User.is_onboarded == True).all()
        for user in users:
            try:
                totals = get_daily_totals(db, user.telegram_id, date.today())
                meals = totals.get("meals_by_type", {})
                if meals.get("breakfast") and not meals.get("lunch"):
                    breakfast_cals = sum(
                        int(f.split()[-1].replace("kcal", ""))
                        for f in meals["breakfast"]
                        if "kcal" in f
                    )
                    remaining = (user.daily_calories or 2000) - totals["calories"]
                    await context.bot.send_message(
                        chat_id=user.telegram_id,
                        text=(
                            f"☀️ Lunchtime {user.full_name}! "
                            f"You've had {totals['calories']:.0f} kcal so far.\n"
                            f"You have {remaining:.0f} kcal remaining for the day."
                        ),
                    )
            except Exception:
                pass
    finally:
        db.close()


async def evening_summary(context) -> None:
    """9 PM: AI-powered personalized evening summary."""
    db = SessionLocal()
    try:
        users = db.query(User).filter(User.is_onboarded == True).all()
        for user in users:
            try:
                totals = get_daily_totals(db, user.telegram_id, date.today())
                if totals["meal_count"] == 0:
                    continue

                profile = {
                    "full_name": user.full_name, "age": user.age, "gender": user.gender,
                    "height": user.height, "weight": user.weight, "goal": user.goal,
                    "activity_level": user.activity_level,
                    "dietary_restrictions": user.dietary_restrictions or [],
                    "daily_calories": user.daily_calories,
                    "protein_g": user.protein_g, "carbs_g": user.carbs_g, "fat_g": user.fat_g,
                }

                meals = totals.get("meals_by_type", {})
                log_text = "\n".join(
                    f"{mt.title()}: {', '.join(foods)}" for mt, foods in meals.items() if foods
                )

                history = build_meal_history_context(user.telegram_id)
                history_text = format_history_for_prompt(history)

                summary = await generate_evening_summary(profile, log_text, history_text)

                await context.bot.send_message(
                    chat_id=user.telegram_id,
                    text=f"🌙 <b>Evening Summary</b>\n\n{summary}",
                    parse_mode="HTML",
                )
            except Exception as e:
                logger.error("Evening summary error for user %s: %s", user.telegram_id, e)
    finally:
        db.close()


async def weekly_report_job(context) -> None:
    """Monday 9 AM: Weekly report with chart and AI insight."""
    db = SessionLocal()
    try:
        users = db.query(User).filter(User.is_onboarded == True).all()
        for user in users:
            try:
                weekly = get_weekly_summary(db, user.telegram_id)
                chart_bytes = generate_weekly_chart(weekly)

                profile = {
                    "full_name": user.full_name, "age": user.age, "gender": user.gender,
                    "height": user.height, "weight": user.weight, "goal": user.goal,
                    "activity_level": user.activity_level,
                    "dietary_restrictions": user.dietary_restrictions or [],
                    "daily_calories": user.daily_calories,
                    "protein_g": user.protein_g, "carbs_g": user.carbs_g, "fat_g": user.fat_g,
                }

                history = build_meal_history_context(user.telegram_id)
                history_text = format_history_for_prompt(history)
                insight = await generate_weekly_insight(profile, history_text)

                import io
                await context.bot.send_photo(
                    chat_id=user.telegram_id,
                    photo=io.BytesIO(chart_bytes),
                    caption=f"📆 <b>Weekly Report</b>\n\n{insight}",
                    parse_mode="HTML",
                )
            except Exception as e:
                logger.error("Weekly report error for user %s: %s", user.telegram_id, e)
    finally:
        db.close()


def main():
    # Initialize
    logger.info("Initializing database...")
    init_db()

    logger.info("Loading knowledge base...")
    load_knowledge_base()

    logger.info("Building bot application...")
    app = ApplicationBuilder().token(settings.TELEGRAM_BOT_TOKEN).build()

    # Handlers (order matters!)
    app.add_handler(get_start_handler())

    for handler in get_food_handlers():
        app.add_handler(handler)
    for handler in get_log_handlers():
        app.add_handler(handler)
    for handler in get_report_handlers():
        app.add_handler(handler)
    for handler in get_profile_handlers():
        app.add_handler(handler)
    for handler in get_settings_handlers():
        app.add_handler(handler)

    # Callback query handlers
    app.add_handler(CallbackQueryHandler(handle_log_callback, pattern="^log_"))
    app.add_handler(CallbackQueryHandler(handle_report_callback, pattern="^report_"))
    app.add_handler(CallbackQueryHandler(handle_water_callback, pattern="^water_"))

    # Reply keyboard text router (must be last)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_buttons))

    # Scheduled jobs
    job_queue = app.job_queue
    job_queue.run_daily(morning_reminder, time=time(8, 0))
    job_queue.run_daily(lunch_reminder, time=time(13, 0))
    job_queue.run_daily(evening_summary, time=time(21, 0))
    job_queue.run_daily(weekly_report_job, time=time(9, 0), days=(0,))  # Monday only

    logger.info("🚀 ScanMyPlate Bot is running!")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
