"""Inline keyboards specifically for meal-related flows."""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def get_meal_confirm_keyboard(food_name: str, meal_type: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(f"✅ Log {food_name}", callback_data=f"confirm_log_{meal_type}")],
        [InlineKeyboardButton("✏️ Change portion", callback_data="change_portion"),
         InlineKeyboardButton("❌ Cancel", callback_data="cancel_log")],
    ])


def get_water_amount_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🥤 250ml", callback_data="water_250"),
            InlineKeyboardButton("🥤 500ml", callback_data="water_500"),
        ],
        [
            InlineKeyboardButton("🥤 750ml", callback_data="water_750"),
            InlineKeyboardButton("🥤 1000ml", callback_data="water_1000"),
        ],
        [InlineKeyboardButton("✏️ Custom amount", callback_data="water_custom")],
    ])
