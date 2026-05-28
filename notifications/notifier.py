import structlog
from aiogram import Bot

from config import settings
from database.session import get_session
from database.repo import UserRepo, VacancyRepo
from bot.keyboards import vacancy_kb
from bot.utils import format_vacancy

logger = structlog.get_logger()


class Notifier:
    def __init__(self, bot: Bot):
        self.bot = bot

    async def _get_recipients(self) -> list[int]:
        async with get_session() as session:
            users = await UserRepo(session).get_all_active()
        ids = [u.telegram_id for u in users]
        for admin_id in settings.admin_ids_list:
            if admin_id not in ids:
                ids.append(admin_id)
        return ids

    async def notify_new_vacancy(self, vacancy_id: int):
        async with get_session() as session:
            vacancy = await VacancyRepo(session).get_by_id(vacancy_id)
            if not vacancy:
                return

        text = format_vacancy(vacancy)
        kb = vacancy_kb(vacancy.id, vacancy.url)
        recipients = await self._get_recipients()

        for uid in recipients:
            try:
                await self.bot.send_message(uid, text, reply_markup=kb, parse_mode="HTML")
            except Exception as e:
                logger.warning("notify.send_error", user=uid, error=str(e))

    async def send_daily_digest(self, digest_text: str):
        recipients = await self._get_recipients()
        for uid in recipients:
            try:
                await self.bot.send_message(
                    uid,
                    f"📊 <b>Ежедневная AI-сводка</b>\n\n{digest_text}",
                    parse_mode="HTML",
                )
            except Exception as e:
                logger.warning("digest.send_error", user=uid, error=str(e))
