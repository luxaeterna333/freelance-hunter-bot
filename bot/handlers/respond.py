from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from ai.responder import ResponseGenerator
from database.session import get_session
from database.repo import VacancyRepo
from database.models import ResponseLog
from bot.states import ResponseStates
from bot.utils import _format_budget

router = Router()
responder = ResponseGenerator()


@router.callback_query(F.data.startswith("respond:"))
async def cb_respond(callback: CallbackQuery, state: FSMContext):
    vacancy_id = int(callback.data.split(":")[1])

    async with get_session() as session:
        vacancy = await VacancyRepo(session).get_by_id(vacancy_id)

    if not vacancy:
        await callback.answer("Вакансия не найдена")
        return

    await callback.answer("⏳ Генерирую отклик...")

    budget = _format_budget(vacancy.budget_min, vacancy.budget_max, vacancy.currency)
    response_text = await responder.generate(
        title=vacancy.title,
        description=vacancy.description,
        budget=budget,
        complexity=vacancy.complexity,
        suggested_price=vacancy.suggested_price,
        suggested_days=vacancy.suggested_days,
    )

    await state.set_state(ResponseStates.preview_response)
    await state.set_data({"vacancy_id": vacancy_id, "response_text": response_text})

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📋 Скопировать", callback_data="response:copy"),
            InlineKeyboardButton(text="🔄 Перегенерировать", callback_data=f"respond:{vacancy_id}"),
        ],
        [InlineKeyboardButton(text="🏠 Меню", callback_data="menu")],
    ])

    await callback.message.answer(
        f"✍️ <b>Сгенерированный отклик:</b>\n\n{response_text}\n\n"
        f"<i>Скопируй текст и отправь на площадке.</i>",
        reply_markup=kb,
        parse_mode="HTML",
    )

    async with get_session() as session:
        session.add(ResponseLog(
            user_id=callback.from_user.id,
            vacancy_id=vacancy_id,
            response_text=response_text,
        ))


@router.callback_query(F.data == "response:copy")
async def cb_copy(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    response_text = data.get("response_text", "")
    await callback.message.answer(f"<code>{response_text}</code>", parse_mode="HTML")
    await callback.answer("Скопируй текст выше")
    await state.clear()
