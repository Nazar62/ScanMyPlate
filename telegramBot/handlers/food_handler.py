"""Food photo analysis and /ask nutritionist chat handler."""
import logging
from datetime import date
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler, MessageHandler, filters
from core.database import SessionLocal
from core.config import settings
from models.user import User
from models.food_item import FoodItem
from models.meal_log import MealLog
from services.gemini_service import analyze_food_photo, get_nutritionist_advice
from utils.formatters import format_food_analysis, format_daily_summary
from utils.meal_history import build_meal_history_context, format_history_for_prompt
from keyboards.inline_keyboards import get_log_all_keyboard
from services.report_service import get_daily_totals

logger = logging.getLogger(__name__)


def _get_user_profile(db, telegram_id: int) -> dict | None:
    user = db.query(User).filter(User.telegram_id == telegram_id).first()
    if not user or not user.is_onboarded:
        return None
    return {
        "full_name": user.full_name,
        "age": user.age,
        "gender": user.gender,
        "height": user.height,
        "weight": user.weight,
        "goal": user.goal,
        "activity_level": user.activity_level,
        "dietary_restrictions": user.dietary_restrictions or [],
        "daily_calories": user.daily_calories,
        "protein_g": user.protein_g,
        "carbs_g": user.carbs_g,
        "fat_g": user.fat_g,
    }


def _get_targets(db, telegram_id: int) -> dict:
    user = db.query(User).filter(User.telegram_id == telegram_id).first()
    if not user:
        return {}
    return {
        "daily_calories": user.daily_calories or 2000,
        "protein_g": user.protein_g or 100,
        "carbs_g": user.carbs_g or 200,
        "fat_g": user.fat_g or 65,
    }


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle any photo sent to the bot — trigger Gemini food analysis."""
    telegram_id = update.effective_user.id
    db = SessionLocal()

    try:
        profile = _get_user_profile(db, telegram_id)
        if not profile:
            await update.message.reply_text("Please complete setup first with /start")
            return

        # Rate limiting
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        today_str = date.today().isoformat()
        if user.last_analysis_date != today_str:
            user.photo_analyses_today = 0
            user.last_analysis_date = today_str
        if user.photo_analyses_today >= settings.MAX_PHOTO_ANALYSES_PER_DAY:
            await update.message.reply_text(
                f"⚠️ You've reached the daily limit of {settings.MAX_PHOTO_ANALYSES_PER_DAY} photo analyses. "
                "Try again tomorrow or use /ask for nutrition advice!"
            )
            return

        await update.message.reply_text("🔍 Analyzing your food... please wait ⏳")

        # Download photo
        photo = update.message.photo[-1]  # highest resolution
        file = await context.bot.get_file(photo.file_id)
        image_bytes = await file.download_as_bytearray()

        # Build meal history context
        history = build_meal_history_context(telegram_id)
        history_text = format_history_for_prompt(history)

        # Analyze with Gemini
        result = await analyze_food_photo(bytes(image_bytes), profile, history_text)

        # Update rate limit
        user.photo_analyses_today += 1
        db.commit()

        if "error" in result:
            await update.message.reply_text(f"❌ {result['error']}")
            return

        # Store foods in context for logging
        context.user_data["pending_foods"] = result.get("foods", [])
        context.user_data["raw_ai_response"] = result.get("_raw_response", "")

        # Format and send
        formatted = format_food_analysis(result)
        await update.message.reply_text(formatted, parse_mode="HTML", reply_markup=get_log_all_keyboard())

    except Exception as e:
        logger.error("Photo handler error: %s", e)
        await update.message.reply_text("Sorry, something went wrong analyzing your photo. Please try again.")
    finally:
        db.close()


async def handle_log_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle inline button presses for logging analyzed food."""
    query = update.callback_query
    await query.answer()

    data = query.data
    if data == "log_cancel":
        await query.edit_message_reply_markup(reply_markup=None)
        await query.message.reply_text("Okay, not logged. 👍")
        return

    if data.startswith("log_all_"):
        meal_type = data.replace("log_all_", "")
        foods = context.user_data.get("pending_foods", [])
        raw_response = context.user_data.get("raw_ai_response", "")

        if not foods:
            await query.message.reply_text("No food data to log.")
            return

        db = SessionLocal()
        try:
            telegram_id = update.effective_user.id
            logged_count = 0

            for food in foods:
                fi = FoodItem(
                    name=food.get("name", "Unknown"),
                    cuisine_type=food.get("cuisine_type"),
                    portion_desc=food.get("estimated_portion"),
                    portion_grams=food.get("portion_grams"),
                    calories=food.get("calories", 0),
                    protein_g=food.get("protein_g", 0),
                    carbs_g=food.get("carbs_g", 0),
                    fat_g=food.get("fat_g", 0),
                    fiber_g=food.get("fiber_g", 0),
                    sugar_g=food.get("sugar_g", 0),
                    sodium_mg=food.get("sodium_mg", 0),
                    health_score=food.get("health_score"),
                    processing_level=food.get("processing_level"),
                    key_nutrients=", ".join(food.get("key_nutrients", [])),
                    allergens=", ".join(food.get("allergens", [])),
                    source="gemini",
                    raw_ai_response=raw_response if logged_count == 0 else None,
                )
                db.add(fi)
                db.flush()

                log = MealLog(
                    user_telegram_id=telegram_id,
                    food_item_id=fi.id,
                    meal_type=meal_type,
                    quantity=1.0,
                )
                db.add(log)
                logged_count += 1

            db.commit()

            # Show updated daily progress
            targets = _get_targets(db, telegram_id)
            totals = get_daily_totals(db, telegram_id, date.today())
            summary = format_daily_summary(totals, targets)

            await query.edit_message_reply_markup(reply_markup=None)
            await query.message.reply_text(
                f"✅ Logged {logged_count} food(s) as <b>{meal_type.title()}</b>!\n\n{summary}",
                parse_mode="HTML",
            )
        except Exception as e:
            logger.error("Logging error: %s", e)
            db.rollback()
            await query.message.reply_text("Failed to log meal. Please try again.")
        finally:
            db.close()

        context.user_data.pop("pending_foods", None)
        context.user_data.pop("raw_ai_response", None)


async def handle_ask(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /ask command — free-form nutritionist chat."""
    if not context.args:
        await update.message.reply_text(
            "💬 <b>Ask me anything about nutrition!</b>\n\n"
            "Usage: <code>/ask your question here</code>\n\n"
            "Examples:\n"
            "• /ask Am I eating enough protein this week?\n"
            "• /ask What should I eat for dinner tonight?\n"
            "• /ask Is my diet good for losing weight?",
            parse_mode="HTML",
        )
        return

    telegram_id = update.effective_user.id
    db = SessionLocal()

    try:
        profile = _get_user_profile(db, telegram_id)
        if not profile:
            await update.message.reply_text("Please complete setup first with /start")
            return

        await update.message.reply_text("🤔 Thinking...")

        question = " ".join(context.args)
        history = build_meal_history_context(telegram_id)
        history_text = format_history_for_prompt(history)

        response = await get_nutritionist_advice(question, profile, history_text)
        await update.message.reply_text(response)

    except Exception as e:
        logger.error("Ask handler error: %s", e)
        await update.message.reply_text("Sorry, I couldn't process your question. Please try again.")
    finally:
        db.close()


def get_food_handlers() -> list:
    return [
        MessageHandler(filters.PHOTO, handle_photo),
        CommandHandler("ask", handle_ask),
    ]
