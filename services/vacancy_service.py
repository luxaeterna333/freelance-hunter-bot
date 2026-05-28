import asyncio
import time

import structlog

from ai.analyzer import VacancyAnalyzer
from database.session import get_session
from database.repo import VacancyRepo, ParseLogRepo
from filters.vacancy_filter import VacancyFilter
from parsers.base import BaseParser

logger = structlog.get_logger()


class VacancyService:
    def __init__(self):
        self.analyzer = VacancyAnalyzer()

    async def run_parser(self, parser: BaseParser) -> list[dict]:
        start = time.monotonic()
        raw = await parser.run()
        new_vacancies = []
        base_filter = VacancyFilter()

        async with get_session() as session:
            repo = VacancyRepo(session)
            log_repo = ParseLogRepo(session)

            filtered = [item for item in raw if base_filter.passes(item.title, item.description, item.budget_min)]

            for item in filtered:
                # Сначала сохраняем без AI-анализа (чтобы не дублировать)
                data = item.to_dict()
                data["ai_score"] = 1  # placeholder
                vacancy, is_new = await repo.upsert(data)
                if not is_new:
                    continue

                # AI-анализ только для новых
                budget_str = self._format_budget(item.budget_min, item.budget_max, item.currency)
                try:
                    analysis = await self.analyzer.analyze(
                        title=item.title,
                        description=item.description,
                        budget=budget_str,
                        source=item.source,
                    )
                except Exception as e:
                    logger.warning("ai.skip", title=item.title[:50], error=str(e))
                    analysis = {}

                vacancy.ai_score = analysis.get("ai_score", 50)
                vacancy.complexity = analysis.get("complexity", "medium")
                vacancy.technologies = analysis.get("technologies", "")
                vacancy.ai_summary = analysis.get("summary", "")
                vacancy.is_hot = analysis.get("is_hot", False)
                vacancy.profitability = analysis.get("profitability", 0.5)
                vacancy.win_chance = analysis.get("win_chance", 0.5)
                vacancy.suggested_price = analysis.get("suggested_price")
                vacancy.suggested_days = analysis.get("suggested_days")
                await session.flush()

                new_vacancies.append({
                    "id": vacancy.id,
                    "title": vacancy.title,
                    "source": vacancy.source,
                    "ai_score": vacancy.ai_score,
                    "is_hot": vacancy.is_hot,
                    "budget": budget_str,
                })

                await asyncio.sleep(0.5)

            duration = time.monotonic() - start
            await log_repo.log(
                source=parser.source,
                found=len(raw),
                new=len(new_vacancies),
                duration=duration,
            )

        logger.info(
            "service.parse_done",
            source=parser.source,
            total=len(raw),
            new=len(new_vacancies),
            duration=f"{time.monotonic() - start:.1f}s",
        )
        return new_vacancies

    @staticmethod
    def _format_budget(bmin: int | None, bmax: int | None, currency: str) -> str:
        if bmin and bmax and bmin != bmax:
            return f"{bmin}-{bmax} {currency}"
        if bmin:
            return f"{bmin} {currency}"
        if bmax:
            return f"до {bmax} {currency}"
        return "не указан"
