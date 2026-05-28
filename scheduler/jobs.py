import asyncio
from datetime import datetime, timedelta

import structlog
from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import settings
from parsers import KworkParser, HeadHunterParser, FLParser, FreelancehuntParser, HabrParser, TelegramChannelParser
from services.vacancy_service import VacancyService
from notifications.notifier import Notifier
from ai.analyzer import VacancyAnalyzer
from database.session import get_session
from database.repo import VacancyRepo

logger = structlog.get_logger()

PARSERS = [
    (KworkParser, "parse_interval_kwork"),
    (HeadHunterParser, "parse_interval_hh"),
    (FLParser, "parse_interval_fl"),
    (FreelancehuntParser, "parse_interval_freelancehunt"),
    (HabrParser, "parse_interval_habr"),
    (TelegramChannelParser, "parse_interval_telegram"),
]


async def _run_parser(parser_cls, bot: Bot):
    try:
        service = VacancyService()
        parser = parser_cls()
        notifier = Notifier(bot)

        new_vacancies = await service.run_parser(parser)

        for v in new_vacancies:
            if v.get("ai_score", 0) >= 50:
                await notifier.notify_new_vacancy(v["id"])
            await asyncio.sleep(0.1)
    except Exception as e:
        logger.error("scheduler.parser_error", parser=parser_cls.__name__, error=str(e))


async def _daily_digest(bot: Bot):
    try:
        analyzer = VacancyAnalyzer()
        notifier = Notifier(bot)

        async with get_session() as session:
            hot = await VacancyRepo(session).get_hot(threshold=60, limit=15)

        vacancies_data = [
            {
                "title": v.title,
                "source": v.source,
                "ai_score": v.ai_score,
                "budget": f"{v.budget_min or '?'} {v.currency}",
            }
            for v in hot
        ]

        digest = await analyzer.daily_digest(vacancies_data)
        await notifier.send_daily_digest(digest)
        logger.info("scheduler.daily_digest_sent")
    except Exception as e:
        logger.error("scheduler.digest_error", error=str(e))


def setup_scheduler(bot: Bot) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(job_defaults={"misfire_grace_time": 60})

    for i, (parser_cls, interval_key) in enumerate(PARSERS):
        interval = getattr(settings, interval_key)
        start_delay = 30 + i * 30
        scheduler.add_job(
            _run_parser,
            "interval",
            seconds=interval,
            next_run_time=datetime.now() + timedelta(seconds=start_delay),
            args=[parser_cls, bot],
            id=f"parse_{parser_cls.__name__}",
            replace_existing=True,
            max_instances=1,
        )

    scheduler.add_job(
        _daily_digest,
        "cron",
        hour=9,
        minute=0,
        args=[bot],
        id="daily_digest",
        replace_existing=True,
    )

    return scheduler
