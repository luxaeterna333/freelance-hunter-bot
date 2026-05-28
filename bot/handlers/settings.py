from aiogram import Router, F
from aiogram.types import CallbackQuery

from database.session import get_session
from database.repo import UserRepo
from bot.keyboards import settings_kb

router = Router()


@router.callback_query(F.data == "settings:menu")
async def cb_settings(callback: CallbackQuery):
    user_id = callback.from_user.id
    async with get_session() as session:
        user = await UserRepo(session).get_or_create(user_id)

    text = (
        f"🔧 <b>Настройки</b>\n\n"
        f"📬 Авто-отклик: {'вкл' if user.auto_respond else 'выкл'}\n"
        f"🔔 Уведомления: {'вкл' if user.is_active else 'выкл'}"
    )
    await callback.message.edit_text(text, reply_markup=settings_kb(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "setting:auto_respond")
async def cb_auto_respond(callback: CallbackQuery):
    user_id = callback.from_user.id
    async with get_session() as session:
        user = await UserRepo(session).get_or_create(user_id)
        new_val = not user.auto_respond
        await UserRepo(session).update_filters(user_id, auto_respond=new_val)

    await callback.answer(f"Авто-отклик: {'вкл ✅' if new_val else 'выкл ❌'}")
    await cb_settings(callback)


@router.callback_query(F.data == "setting:notifications")
async def cb_notifications(callback: CallbackQuery):
    user_id = callback.from_user.id
    async with get_session() as session:
        user = await UserRepo(session).get_or_create(user_id)
        new_val = not user.is_active
        await UserRepo(session).update_filters(user_id, is_active=new_val)

    await callback.answer(f"Уведомления: {'вкл ✅' if new_val else 'выкл ❌'}")
    await cb_settings(callback)
