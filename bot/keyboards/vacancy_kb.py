from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def vacancy_kb(vacancy_id: int, url: str) -> InlineKeyboardMarkup:
    if not url.startswith("http"):
        url = f"https://example.com{url}"
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✍️ Откликнуться", callback_data=f"respond:{vacancy_id}"),
            InlineKeyboardButton(text="🔗 Открыть", url=url),
        ],
        [
            InlineKeyboardButton(text="⭐ В избранное", callback_data=f"fav:{vacancy_id}"),
            InlineKeyboardButton(text="🙈 Скрыть", callback_data=f"hide:{vacancy_id}"),
        ],
    ])


def vacancy_list_kb(page: int = 0, has_next: bool = True) -> InlineKeyboardMarkup:
    buttons = []
    if page > 0:
        buttons.append(InlineKeyboardButton(text="⬅️ Назад", callback_data=f"page:{page - 1}"))
    if has_next:
        buttons.append(InlineKeyboardButton(text="➡️ Далее", callback_data=f"page:{page + 1}"))
    rows = [buttons] if buttons else []
    rows.append([InlineKeyboardButton(text="🏠 Меню", callback_data="menu")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
