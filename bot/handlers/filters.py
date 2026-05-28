from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext

from bot.keyboards import filters_kb, main_menu_kb
from bot.states import FilterStates
from database.session import get_session
from database.repo import UserRepo

router = Router()


@router.callback_query(F.data == "filters:menu")
async def cb_filters_menu(callback: CallbackQuery):
    user_id = callback.from_user.id
    async with get_session() as session:
        user = await UserRepo(session).get_or_create(user_id)

    text = (
        f"⚙️ <b>Текущие фильтры:</b>\n\n"
        f"💰 Бюджет: {user.min_budget:,} — {user.max_budget:,} руб.\n"
        f"🔑 Ключевые слова: {user.keywords or 'все'}\n"
        f"🚫 Чёрный список: {user.blacklist_words or 'пусто'}\n"
        f"🔥 Только горячие: {'да' if user.notify_hot_only else 'нет'}"
    )
    await callback.message.edit_text(text, reply_markup=filters_kb(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "filter:min_budget")
async def cb_min_budget(callback: CallbackQuery, state: FSMContext):
    await state.set_state(FilterStates.waiting_min_budget)
    await callback.message.answer("Введи минимальный бюджет (число в рублях):")
    await callback.answer()


@router.message(FilterStates.waiting_min_budget)
async def set_min_budget(message: Message, state: FSMContext):
    try:
        val = int(message.text.strip())
    except ValueError:
        await message.answer("Введи число.")
        return

    async with get_session() as session:
        await UserRepo(session).update_filters(message.from_user.id, min_budget=val)

    await message.answer(f"✅ Минимальный бюджет: {val:,} руб.", reply_markup=main_menu_kb())
    await state.clear()


@router.callback_query(F.data == "filter:max_budget")
async def cb_max_budget(callback: CallbackQuery, state: FSMContext):
    await state.set_state(FilterStates.waiting_max_budget)
    await callback.message.answer("Введи максимальный бюджет (число в рублях):")
    await callback.answer()


@router.message(FilterStates.waiting_max_budget)
async def set_max_budget(message: Message, state: FSMContext):
    try:
        val = int(message.text.strip())
    except ValueError:
        await message.answer("Введи число.")
        return

    async with get_session() as session:
        await UserRepo(session).update_filters(message.from_user.id, max_budget=val)

    await message.answer(f"✅ Максимальный бюджет: {val:,} руб.", reply_markup=main_menu_kb())
    await state.clear()


@router.callback_query(F.data == "filter:keywords")
async def cb_keywords(callback: CallbackQuery, state: FSMContext):
    await state.set_state(FilterStates.waiting_keywords)
    await callback.message.answer(
        "Введи ключевые слова через запятую.\n"
        "Например: telegram, бот, парсер, api\n"
        "Отправь «все» чтобы сбросить."
    )
    await callback.answer()


@router.message(FilterStates.waiting_keywords)
async def set_keywords(message: Message, state: FSMContext):
    text = message.text.strip()
    if text.lower() == "все":
        text = ""
    async with get_session() as session:
        await UserRepo(session).update_filters(message.from_user.id, keywords=text)

    await message.answer(f"✅ Ключевые слова: {text or 'все'}", reply_markup=main_menu_kb())
    await state.clear()


@router.callback_query(F.data == "filter:blacklist")
async def cb_blacklist(callback: CallbackQuery, state: FSMContext):
    await state.set_state(FilterStates.waiting_blacklist)
    await callback.message.answer(
        "Введи слова для чёрного списка через запятую.\n"
        "Заказы с этими словами будут скрыты.\n"
        "Отправь «пусто» чтобы очистить."
    )
    await callback.answer()


@router.message(FilterStates.waiting_blacklist)
async def set_blacklist(message: Message, state: FSMContext):
    text = message.text.strip()
    if text.lower() == "пусто":
        text = ""
    async with get_session() as session:
        await UserRepo(session).update_filters(message.from_user.id, blacklist_words=text)

    await message.answer(f"✅ Чёрный список: {text or 'пусто'}", reply_markup=main_menu_kb())
    await state.clear()


@router.callback_query(F.data == "filter:hot_only")
async def cb_hot_only(callback: CallbackQuery):
    user_id = callback.from_user.id
    async with get_session() as session:
        user = await UserRepo(session).get_or_create(user_id)
        new_val = not user.notify_hot_only
        await UserRepo(session).update_filters(user_id, notify_hot_only=new_val)

    status = "включено 🔥" if new_val else "выключено"
    await callback.answer(f"Только горячие: {status}")
    await cb_filters_menu(callback)
