"""Profile viewing and editing handler."""
import logging
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from core.database import SessionLocal
from models.user import User
from models.weight_log import WeightLog
from data.weight_tables import get_healthy_weight_range
from data.calorie_tables import calculate_nutrition_targets

logger = logging.getLogger(__name__)


async def handle_profile(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /profile or 👤 Profile button."""
    telegram_id = update.effective_user.id
    db = SessionLocal()

    try:
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if not user or not user.is_onboarded:
            await update.message.reply_text("Please complete setup first with /start")
            return

        weight_info = get_healthy_weight_range(
            int(user.height or 170), int(user.age or 25),
            user.gender or "male", current_weight=user.weight,
        )

        restrictions = ", ".join(user.dietary_restrictions or []) or "None"
        bmi = weight_info.get("current_bmi", 0)
        category = weight_info.get("category", "N/A")

        # Weight history
        recent_weights = db.query(WeightLog).filter(
            WeightLog.user_telegram_id == telegram_id
        ).order_by(WeightLog.logged_at.desc()).limit(5).all()

        weight_trend = ""
        if recent_weights:
            trend_lines = [f"  {w.logged_at.strftime('%b %d')}: {w.weight_kg}kg" for w in recent_weights]
            weight_trend = "\n📈 <b>Weight Trend:</b>\n" + "\n".join(trend_lines)

        await update.message.reply_text(
            f"👤 <b>Your Profile</b>\n\n"
            f"📛 Name: {user.full_name}\n"
            f"🎂 Age: {user.age}\n"
            f"⚧ Gender: {user.gender or 'N/A'}\n"
            f"📏 Height: {user.height}cm\n"
            f"⚖️ Weight: {user.weight}kg\n"
            f"🏋️ BMI: {bmi} ({category})\n"
            f"🎯 Goal: {(user.goal or 'N/A').title()}\n"
            f"🏃 Activity: {(user.activity_level or 'N/A').title()}\n"
            f"🥦 Restrictions: {restrictions}\n\n"
            f"📊 <b>Daily Targets:</b>\n"
            f"🔥 Calories: {user.daily_calories:,} kcal\n"
            f"🥩 Protein: {user.protein_g}g\n"
            f"🌾 Carbs: {user.carbs_g}g\n"
            f"🧈 Fat: {user.fat_g}g\n"
            f"🌿 Fiber: {user.fiber_g}g\n"
            f"💧 Water: {(user.water_ml or 2500) / 1000:.1f}L\n"
            f"{weight_trend}\n\n"
            f"Edit: /editprofile\n"
            f"Change goal: /setgoal\n"
            f"Change activity: /setactivity",
            parse_mode="HTML",
        )
    finally:
        db.close()


async def handle_edit_profile(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /editprofile — edit specific fields."""
    if len(context.args) < 2:
        await update.message.reply_text(
            "✏️ <b>Edit Profile</b>\n\n"
            "Usage: <code>/editprofile field value</code>\n\n"
            "Fields: name, age, height, weight, gender\n"
            "Example: <code>/editprofile weight 76.5</code>",
            parse_mode="HTML",
        )
        return

    field = context.args[0].lower()
    value = " ".join(context.args[1:])
    valid_fields = {"name": "full_name", "age": "age", "height": "height", "weight": "weight", "gender": "gender"}

    if field not in valid_fields:
        await update.message.reply_text(f"Unknown field '{field}'. Valid: {', '.join(valid_fields.keys())}")
        return

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.telegram_id == update.effective_user.id).first()
        if not user:
            await update.message.reply_text("Please complete setup first with /start")
            return

        db_field = valid_fields[field]
        if field in ("age",):
            setattr(user, db_field, int(value))
        elif field in ("height", "weight"):
            setattr(user, db_field, float(value))
        else:
            setattr(user, db_field, value)

        # Recalculate targets
        profile = {
            "weight": user.weight, "height": user.height, "age": user.age,
            "gender": user.gender, "activity_level": user.activity_level, "goal": user.goal,
        }
        targets = calculate_nutrition_targets(profile)
        user.bmr = targets["bmr"]
        user.tdee = targets["tdee"]
        user.daily_calories = targets["daily_calories"]
        user.protein_g = targets["protein_g"]
        user.carbs_g = targets["carbs_g"]
        user.fat_g = targets["fat_g"]
        user.fiber_g = targets["fiber_g"]
        user.water_ml = targets["water_ml"]

        db.commit()
        await update.message.reply_text(
            f"✅ Updated <b>{field}</b> to <b>{value}</b>.\n"
            f"Targets recalculated: {targets['daily_calories']:,} kcal/day.",
            parse_mode="HTML",
        )
    except ValueError:
        await update.message.reply_text("Invalid value. Please enter a valid number.")
    finally:
        db.close()


async def handle_set_goal(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /setgoal command."""
    if not context.args:
        await update.message.reply_text(
            "🎯 <b>Set Goal</b>\n\n"
            "Usage: <code>/setgoal goal name</code>\n\n"
            "Options: lose weight, lose weight fast, maintain, gain muscle, gain weight",
            parse_mode="HTML",
        )
        return

    goal = " ".join(context.args).lower()
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.telegram_id == update.effective_user.id).first()
        if user:
            user.goal = goal
            profile = {
                "weight": user.weight, "height": user.height, "age": user.age,
                "gender": user.gender, "activity_level": user.activity_level, "goal": goal,
            }
            targets = calculate_nutrition_targets(profile)
            user.daily_calories = targets["daily_calories"]
            user.protein_g = targets["protein_g"]
            user.carbs_g = targets["carbs_g"]
            user.fat_g = targets["fat_g"]
            db.commit()
            await update.message.reply_text(
                f"✅ Goal set to <b>{goal.title()}</b>. New target: {targets['daily_calories']:,} kcal/day.",
                parse_mode="HTML",
            )
    finally:
        db.close()


async def handle_set_activity(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /setactivity command."""
    if not context.args:
        await update.message.reply_text(
            "🏃 <b>Set Activity Level</b>\n\n"
            "Usage: <code>/setactivity level</code>\n\n"
            "Options: sedentary, lightly active, active, very active, extra active",
            parse_mode="HTML",
        )
        return

    activity = " ".join(context.args).lower()
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.telegram_id == update.effective_user.id).first()
        if user:
            user.activity_level = activity
            profile = {
                "weight": user.weight, "height": user.height, "age": user.age,
                "gender": user.gender, "activity_level": activity, "goal": user.goal,
            }
            targets = calculate_nutrition_targets(profile)
            user.daily_calories = targets["daily_calories"]
            user.protein_g = targets["protein_g"]
            user.carbs_g = targets["carbs_g"]
            user.fat_g = targets["fat_g"]
            db.commit()
            await update.message.reply_text(
                f"✅ Activity set to <b>{activity.title()}</b>. New target: {targets['daily_calories']:,} kcal/day.",
                parse_mode="HTML",
            )
    finally:
        db.close()


def get_profile_handlers() -> list:
    return [
        CommandHandler("profile", handle_profile),
        CommandHandler("editprofile", handle_edit_profile),
        CommandHandler("setgoal", handle_set_goal),
        CommandHandler("setactivity", handle_set_activity),
    ]
