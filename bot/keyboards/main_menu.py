from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def main_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔥 Новые заказы", callback_data="vacancies:new"),
            InlineKeyboardButton(text="⭐ Избранное", callback_data="vacancies:favorites"),
        ],
        [
            InlineKeyboardButton(text="🎯 Горячие", callback_data="vacancies:hot"),
            InlineKeyboardButton(text="⚙️ Фильтры", callback_data="filters:menu"),
        ],
        [
            InlineKeyboardButton(text="📊 Статистика", callback_data="stats:menu"),
            InlineKeyboardButton(text="🔧 Настройки", callback_data="settings:menu"),
        ],
    ])
