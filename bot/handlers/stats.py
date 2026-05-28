from aiogram import Router, F
from aiogram.types import CallbackQuery

from database.session import get_session
from database.repo import VacancyRepo, UserRepo
from bot.keyboards import main_menu_kb

router = Router()


@router.callback_query(F.data == "stats:menu")
async def cb_stats(callback: CallbackQuery):
    user_id = callback.from_user.id

    async with get_session() as session:
        user_stats = await UserRepo(session).get_stats(user_id)
        platform_stats = await VacancyRepo(session).get_platform_stats()

    platforms = "\n".join(
        f"  • {s['source'].upper()}: {s['total']} заказов, avg score: {s['avg_score']}"
        for s in platform_stats
    ) or "  Нет данных"

    text = (
        f"📊 <b>Статистика</b>\n\n"
        f"⭐ В избранном: {user_stats['favorites']}\n"
        f"✍️ Откликов: {user_stats['responses']}\n\n"
        f"📈 <b>По площадкам (7 дней):</b>\n{platforms}"
    )

    await callback.message.edit_text(text, reply_markup=main_menu_kb(), parse_mode="HTML")
    await callback.answer()
