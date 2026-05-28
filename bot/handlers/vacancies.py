from aiogram import Router, F
from aiogram.types import CallbackQuery

from database.session import get_session
from database.repo import VacancyRepo, FavoriteRepo, HiddenRepo, UserRepo
from bot.keyboards import vacancy_kb, vacancy_list_kb, main_menu_kb
from bot.utils import format_vacancy

router = Router()
PAGE_SIZE = 5


@router.callback_query(F.data == "vacancies:new")
async def cb_new_vacancies(callback: CallbackQuery):
    await _show_page(callback, page=0, mode="new")


@router.callback_query(F.data == "vacancies:hot")
async def cb_hot_vacancies(callback: CallbackQuery):
    await _show_page(callback, page=0, mode="hot")


@router.callback_query(F.data == "vacancies:favorites")
async def cb_favorites(callback: CallbackQuery):
    user_id = callback.from_user.id
    async with get_session() as session:
        favs = await FavoriteRepo(session).get_all(user_id)

    if not favs:
        await callback.message.edit_text(
            "⭐ Избранное пусто.\nДобавляй заказы кнопкой «В избранное».",
            reply_markup=main_menu_kb(),
        )
        await callback.answer()
        return

    for v in favs[:10]:
        text = format_vacancy(v)
        await callback.message.answer(text, reply_markup=vacancy_kb(v.id, v.url), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("page:"))
async def cb_page(callback: CallbackQuery):
    page = int(callback.data.split(":")[1])
    await _show_page(callback, page=page, mode="new")


@router.callback_query(F.data.startswith("fav:"))
async def cb_favorite(callback: CallbackQuery):
    vacancy_id = int(callback.data.split(":")[1])
    user_id = callback.from_user.id
    async with get_session() as session:
        await FavoriteRepo(session).add(user_id, vacancy_id)
    await callback.answer("⭐ Добавлено в избранное")


@router.callback_query(F.data.startswith("hide:"))
async def cb_hide(callback: CallbackQuery):
    vacancy_id = int(callback.data.split(":")[1])
    user_id = callback.from_user.id
    async with get_session() as session:
        await HiddenRepo(session).hide(user_id, vacancy_id)
    await callback.message.delete()
    await callback.answer("🙈 Заказ скрыт")


async def _show_page(callback: CallbackQuery, page: int, mode: str):
    user_id = callback.from_user.id
    async with get_session() as session:
        user = await UserRepo(session).get_or_create(user_id)
        repo = VacancyRepo(session)

        if mode == "hot":
            vacancies = await repo.get_hot(limit=PAGE_SIZE)
            has_next = False
        else:
            vacancies = await repo.get_new_for_user(
                user, limit=PAGE_SIZE, offset=page * PAGE_SIZE
            )
            has_next = len(vacancies) == PAGE_SIZE

    if not vacancies:
        emoji = "🔥" if mode == "hot" else "📭"
        await callback.message.edit_text(
            f"{emoji} Пока нет подходящих заказов.\nНовые появятся скоро!",
            reply_markup=main_menu_kb(),
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        f"{'🔥 Горячие' if mode == 'hot' else '📋 Новые'} заказы (стр. {page + 1}):",
        reply_markup=vacancy_list_kb(page, has_next),
    )

    for v in vacancies:
        text = format_vacancy(v)
        await callback.message.answer(text, reply_markup=vacancy_kb(v.id, v.url), parse_mode="HTML")

    await callback.answer()
