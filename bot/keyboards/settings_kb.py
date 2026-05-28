from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def settings_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📬 Авто-отклик", callback_data="setting:auto_respond")],
        [InlineKeyboardButton(text="🔔 Уведомления", callback_data="setting:notifications")],
        [InlineKeyboardButton(text="🏠 Меню", callback_data="menu")],
    ])
