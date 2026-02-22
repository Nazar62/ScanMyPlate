"""Inline keyboards for food logging, reports, etc."""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def get_meal_type_keyboard(food_index: int = 0) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🍳 Breakfast", callback_data=f"meal_breakfast_{food_index}"),
            InlineKeyboardButton("🍔 Lunch", callback_data=f"meal_lunch_{food_index}"),
        ],
        [
            InlineKeyboardButton("🍽 Dinner", callback_data=f"meal_dinner_{food_index}"),
            InlineKeyboardButton("🍪 Snack", callback_data=f"meal_snack_{food_index}"),
        ],
    ])


def get_log_all_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Log All as Lunch", callback_data="log_all_lunch")],
        [InlineKeyboardButton("✅ Log All as Dinner", callback_data="log_all_dinner")],
        [InlineKeyboardButton("🍳 Breakfast", callback_data="log_all_breakfast"),
         InlineKeyboardButton("🍪 Snack", callback_data="log_all_snack")],
        [InlineKeyboardButton("❌ Don't Log", callback_data="log_cancel")],
    ])


def get_portion_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("0.5×", callback_data="portion_0.5"),
            InlineKeyboardButton("1×", callback_data="portion_1.0"),
            InlineKeyboardButton("1.5×", callback_data="portion_1.5"),
            InlineKeyboardButton("2×", callback_data="portion_2.0"),
        ],
    ])


def get_report_type_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📅 Daily", callback_data="report_daily")],
        [InlineKeyboardButton("📆 Weekly", callback_data="report_weekly")],
        [InlineKeyboardButton("📄 PDF Export", callback_data="report_pdf")],
    ])


def get_confirm_keyboard(action: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Yes", callback_data=f"confirm_{action}"),
            InlineKeyboardButton("❌ No", callback_data="cancel"),
        ],
    ])
