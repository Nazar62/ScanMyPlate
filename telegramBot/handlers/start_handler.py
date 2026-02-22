"""Onboarding ConversationHandler: /start → collect profile → save → show targets."""
import logging
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters,
)
from core.database import SessionLocal
from core.validators import validate_age, validate_height, validate_weight, VALID_GOALS, VALID_ACTIVITY
from models.user import User
from data.weight_tables import get_healthy_weight_range
from data.calorie_tables import calculate_nutrition_targets
from keyboards.main_keyboard import get_main_keyboard

logger = logging.getLogger(__name__)

NAME, AGE, GENDER, HEIGHT, WEIGHT, GOAL, ACTIVITY, RESTRICTIONS = range(8)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.telegram_id == update.effective_user.id).first()
        if user and user.is_onboarded:
            await update.message.reply_text(
                f"Welcome back, {user.full_name}! 👋\nUse the menu below or send a food photo to start tracking.",
                reply_markup=get_main_keyboard(),
            )
            return ConversationHandler.END
    finally:
        db.close()

    await update.message.reply_text(
        "🥗 <b>Welcome to ScanMyPlate!</b>\n\n"
        "I'm your AI-powered nutrition assistant. I can:\n"
        "📷 Analyze food photos with AI\n"
        "📊 Track your daily nutrition\n"
        "🎯 Give personalized diet advice\n"
        "📈 Generate detailed reports\n\n"
        "Let's set up your profile! What's your <b>name</b>?",
        parse_mode="HTML",
    )
    return NAME


async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["name"] = update.message.text.strip()
    await update.message.reply_text(
        f"Nice to meet you, <b>{context.user_data['name']}</b>! 🎉\n\n"
        "How <b>old</b> are you? (enter a number)",
        parse_mode="HTML",
    )
    return AGE


async def get_age(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    age = validate_age(update.message.text)
    if age is None:
        await update.message.reply_text("Please enter a valid age between 2 and 120.")
        return AGE
    context.user_data["age"] = age
    keyboard = ReplyKeyboardMarkup([["Male", "Female", "Other"]], one_time_keyboard=True, resize_keyboard=True)
    await update.message.reply_text("What's your <b>gender</b>?", parse_mode="HTML", reply_markup=keyboard)
    return GENDER


async def get_gender(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    gender = update.message.text.strip().lower()
    if gender not in ("male", "female", "other"):
        await update.message.reply_text("Please choose Male, Female, or Other.")
        return GENDER
    context.user_data["gender"] = gender
    await update.message.reply_text(
        "📏 What's your <b>height</b> in cm? (e.g. 175)",
        parse_mode="HTML", reply_markup=ReplyKeyboardRemove(),
    )
    return HEIGHT


async def get_height(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    h = validate_height(update.message.text)
    if h is None:
        await update.message.reply_text("Please enter a valid height (50-250 cm).")
        return HEIGHT
    context.user_data["height"] = h
    await update.message.reply_text("⚖️ What's your current <b>weight</b> in kg? (e.g. 75)", parse_mode="HTML")
    return WEIGHT


async def get_weight(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    w = validate_weight(update.message.text)
    if w is None:
        await update.message.reply_text("Please enter a valid weight (10-400 kg).")
        return WEIGHT
    context.user_data["weight"] = w
    keyboard = ReplyKeyboardMarkup(
        [["Lose Weight", "Lose Weight Fast"], ["Maintain"], ["Gain Muscle", "Gain Weight"]],
        one_time_keyboard=True, resize_keyboard=True,
    )
    await update.message.reply_text("🎯 What's your <b>health goal</b>?", parse_mode="HTML", reply_markup=keyboard)
    return GOAL


async def get_goal(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    goal = update.message.text.strip().lower()
    if goal not in VALID_GOALS:
        await update.message.reply_text("Please choose a valid goal from the buttons.")
        return GOAL
    context.user_data["goal"] = goal
    keyboard = ReplyKeyboardMarkup(
        [["Sedentary", "Lightly Active"], ["Active", "Very Active"], ["Extra Active"]],
        one_time_keyboard=True, resize_keyboard=True,
    )
    await update.message.reply_text("🏃 What's your <b>activity level</b>?", parse_mode="HTML", reply_markup=keyboard)
    return ACTIVITY


async def get_activity(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    activity = update.message.text.strip().lower()
    if activity not in VALID_ACTIVITY:
        await update.message.reply_text("Please choose a valid activity level.")
        return ACTIVITY
    context.user_data["activity_level"] = activity
    await update.message.reply_text(
        "🥦 Any <b>dietary restrictions</b>?\n"
        "Type them separated by commas (e.g. Vegan, Gluten-Free)\n"
        "Or type <b>None</b> if you have none.",
        parse_mode="HTML", reply_markup=ReplyKeyboardRemove(),
    )
    return RESTRICTIONS


async def get_restrictions(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text.strip()
    if text.lower() == "none":
        restrictions = []
    else:
        restrictions = [r.strip() for r in text.split(",") if r.strip()]
    context.user_data["dietary_restrictions"] = restrictions

    # Calculate everything
    ud = context.user_data
    profile = {
        "weight": ud["weight"],
        "height": ud["height"],
        "age": ud["age"],
        "gender": ud["gender"],
        "activity_level": ud["activity_level"],
        "goal": ud["goal"],
    }

    targets = calculate_nutrition_targets(profile)
    weight_info = get_healthy_weight_range(
        int(ud["height"]), int(ud["age"]), ud["gender"], current_weight=ud["weight"]
    )

    # Save to database
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.telegram_id == update.effective_user.id).first()
        if not user:
            user = User(telegram_id=update.effective_user.id)
            db.add(user)

        user.username = update.effective_user.username
        user.full_name = ud["name"]
        user.age = ud["age"]
        user.gender = ud["gender"]
        user.height = ud["height"]
        user.weight = ud["weight"]
        user.goal = ud["goal"]
        user.activity_level = ud["activity_level"]
        user.dietary_restrictions = restrictions
        user.bmr = targets["bmr"]
        user.tdee = targets["tdee"]
        user.daily_calories = targets["daily_calories"]
        user.protein_g = targets["protein_g"]
        user.carbs_g = targets["carbs_g"]
        user.fat_g = targets["fat_g"]
        user.fiber_g = targets["fiber_g"]
        user.water_ml = targets["water_ml"]
        user.is_onboarded = True
        db.commit()
    finally:
        db.close()

    bmi = weight_info.get("current_bmi", 0)
    category = weight_info.get("category", "Normal")
    cat_emoji = "✅" if category == "Normal" else "⚠️"

    restrictions_text = ", ".join(restrictions) if restrictions else "None"

    summary = (
        f"✅ <b>Profile Complete!</b> Here's your personalized plan:\n\n"
        f"👤 <b>{ud['name']}</b>, {ud['age']} | {ud['height']}cm | {ud['weight']}kg\n"
        f"BMI: {bmi} {cat_emoji} {category}\n"
        f"Ideal weight range: {weight_info['min_kg']}-{weight_info['max_kg']}kg\n\n"
        f"🎯 <b>Daily Nutrition Targets:</b>\n"
        f"🔥 Calories: {targets['daily_calories']:,} kcal\n"
        f"   (BMR: {targets['bmr']:,} × Activity {targets['activity_multiplier']} = "
        f"{targets['tdee']:,} TDEE {targets['goal_adjustment']:+d})\n"
        f"🥩 Protein: {targets['protein_g']}g\n"
        f"🌾 Carbs: {targets['carbs_g']}g\n"
        f"🧈 Fat: {targets['fat_g']}g\n"
        f"🌿 Fiber: {targets['fiber_g']}g\n"
        f"💧 Water: {targets['water_ml'] / 1000:.1f}L\n\n"
        f"🥦 Restrictions: {restrictions_text}\n\n"
        f"📚 <i>Calculated using: {', '.join(targets['sources'][:3])}</i>\n\n"
        f"📷 Send a food photo to start tracking!"
    )

    await update.message.reply_text(summary, parse_mode="HTML", reply_markup=get_main_keyboard())
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("Setup cancelled. Type /start to begin again.", reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END


def get_start_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            AGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_age)],
            GENDER: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_gender)],
            HEIGHT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_height)],
            WEIGHT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_weight)],
            GOAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_goal)],
            ACTIVITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_activity)],
            RESTRICTIONS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_restrictions)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
