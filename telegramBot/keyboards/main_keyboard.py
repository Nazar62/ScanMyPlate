"""Main reply keyboard for the bot."""
from telegram import ReplyKeyboardMarkup, KeyboardButton


def get_main_keyboard() -> ReplyKeyboardMarkup:
    keyboard = [
        [KeyboardButton("📷 Scan Food"), KeyboardButton("📊 Today's Report")],
        [KeyboardButton("💧 Log Water"), KeyboardButton("⚖️ Log Weight")],
        [KeyboardButton("👤 Profile"), KeyboardButton("⚙️ Settings")],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
