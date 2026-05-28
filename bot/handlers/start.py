from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery

from bot.keyboards import main_menu_kb

router = Router()

WELCOME = (
    "👋 <b>Freelance Hunter</b> — AI-бот для поиска IT-заказов\n\n"
    "Я автоматически ищу заказы на фриланс-площадках, "
    "анализирую их через AI и отправляю тебе лучшие.\n\n"
    "Выбери действие:"
)


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(WELCOME, reply_markup=main_menu_kb(), parse_mode="HTML")


@router.callback_query(F.data == "menu")
async def cb_menu(callback: CallbackQuery):
    await callback.message.edit_text(WELCOME, reply_markup=main_menu_kb(), parse_mode="HTML")
    await callback.answer()
