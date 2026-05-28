from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def filters_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💰 Мин. бюджет", callback_data="filter:min_budget")],
        [InlineKeyboardButton(text="💰 Макс. бюджет", callback_data="filter:max_budget")],
        [InlineKeyboardButton(text="🔑 Ключевые слова", callback_data="filter:keywords")],
        [InlineKeyboardButton(text="🚫 Чёрный список", callback_data="filter:blacklist")],
        [InlineKeyboardButton(text="🔥 Только горячие", callback_data="filter:hot_only")],
        [InlineKeyboardButton(text="🏠 Меню", callback_data="menu")],
    ])
