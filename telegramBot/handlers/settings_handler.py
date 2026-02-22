"""Settings handler — reminders, timezone, reset."""
import logging
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from core.database import SessionLocal
from models.user import User

logger = logging.getLogger(__name__)


async def handle_settings(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /settings or ⚙️ Settings button."""
    await update.message.reply_text(
        "⚙️ <b>Settings</b>\n\n"
        "Available commands:\n"
        "• /timezone +2 — Set your timezone offset (UTC)\n"
        "• /restrictions Vegan, Gluten-Free — Update dietary restrictions\n"
        "• /resetprofile — Reset profile and start over\n"
        "• /help — Show all available commands\n",
        parse_mode="HTML",
    )


async def handle_timezone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /timezone command."""
    if not context.args:
        await update.message.reply_text("Usage: <code>/timezone +2</code> (UTC offset)", parse_mode="HTML")
        return

    try:
        offset = int(context.args[0].replace("+", ""))
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.telegram_id == update.effective_user.id).first()
            if user:
                user.timezone_offset = offset
                db.commit()
                await update.message.reply_text(f"✅ Timezone set to UTC{offset:+d}")
        finally:
            db.close()
    except ValueError:
        await update.message.reply_text("Please enter a valid number like +2 or -5.")


async def handle_restrictions(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /restrictions command."""
    if not context.args:
        await update.message.reply_text(
            "Usage: <code>/restrictions Vegan, Gluten-Free</code>\n"
            "Or: <code>/restrictions none</code>",
            parse_mode="HTML",
        )
        return

    text = " ".join(context.args)
    restrictions = [] if text.lower() == "none" else [r.strip() for r in text.split(",") if r.strip()]

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.telegram_id == update.effective_user.id).first()
        if user:
            user.dietary_restrictions = restrictions
            db.commit()
            r_text = ", ".join(restrictions) if restrictions else "None"
            await update.message.reply_text(f"✅ Dietary restrictions updated: <b>{r_text}</b>", parse_mode="HTML")
    finally:
        db.close()


async def handle_reset(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /resetprofile command."""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.telegram_id == update.effective_user.id).first()
        if user:
            user.is_onboarded = False
            db.commit()
            await update.message.reply_text("Profile reset. Use /start to set up again.")
        else:
            await update.message.reply_text("No profile found. Use /start to begin.")
    finally:
        db.close()


async def handle_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help command."""
    await update.message.reply_text(
        "📖 <b>ScanMyPlate Bot Commands</b>\n\n"
        "🚀 <b>Getting Started</b>\n"
        "/start — Set up your profile\n"
        "/help — Show this help\n\n"
        "📷 <b>Food Tracking</b>\n"
        "📷 Send a photo — AI food analysis\n"
        "/log [food] — Manual food search\n"
        "/barcode [code] — Barcode lookup\n"
        "/ask [question] — Ask the nutritionist\n\n"
        "💧 <b>Logging</b>\n"
        "/water — Log water intake\n"
        "/weight [kg] — Log weight\n\n"
        "📊 <b>Reports</b>\n"
        "/report — Generate reports\n\n"
        "👤 <b>Profile</b>\n"
        "/profile — View profile\n"
        "/editprofile [field] [value] — Edit profile\n"
        "/setgoal [goal] — Change goal\n"
        "/setactivity [level] — Change activity\n\n"
        "⚙️ <b>Settings</b>\n"
        "/settings — View settings\n"
        "/timezone [offset] — Set timezone\n"
        "/restrictions [list] — Update restrictions\n"
        "/resetprofile — Reset profile",
        parse_mode="HTML",
    )


def get_settings_handlers() -> list:
    return [
        CommandHandler("settings", handle_settings),
        CommandHandler("timezone", handle_timezone),
        CommandHandler("restrictions", handle_restrictions),
        CommandHandler("resetprofile", handle_reset),
        CommandHandler("help", handle_help),
    ]
