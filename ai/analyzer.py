import json
import re

import structlog
from openai import AsyncOpenAI

from config import settings

logger = structlog.get_logger()

ANALYSIS_PROMPT = """Оцени фриланс-ЗАКАЗ (разовый проект) для разработчика Telegram-ботов, парсеров и автоматизации на Python/Node.js.

ВАЖНО: Мы ищем ТОЛЬКО разовые заказы/проекты. НЕ вакансии на постоянную работу в штат.
- Если это вакансия на постоянную работу (в штат, full-time, офис) → ai_score = 0-10
- Если это разовый заказ (сделать бота, написать парсер, автоматизировать) → оценивай нормально

Заказ:
Название: {title}
Описание: {description}
Бюджет: {budget}
Источник: {source}

Ответь ТОЛЬКО валидным JSON (без markdown, без ```):
{{"ai_score": <1-100>, "complexity": "<easy|medium|hard>", "technologies": "<через запятую>", "summary": "<1-2 предложения на русском>", "is_hot": <true/false>, "profitability": <0.0-1.0>, "win_chance": <0.0-1.0>, "suggested_price": <число или null>, "suggested_days": <число или null>}}

Score: тг-бот/парсер/скрипт=80-100, API-интеграция=70-90, лендинг/сайт/интернет-магазин=60-80, постоянка/штат=0-10."""


def _extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```\w*\n?", "", text)
        text = re.sub(r"\n?```$", "", text)
        text = text.strip()

    match = re.search(r"\{[^{}]*\}", text, re.DOTALL)
    if match:
        return json.loads(match.group())

    return json.loads(text)


DEFAULT_ANALYSIS = {
    "ai_score": 50,
    "complexity": "medium",
    "technologies": "",
    "summary": "",
    "is_hot": False,
    "profitability": 0.5,
    "win_chance": 0.5,
    "suggested_price": None,
    "suggested_days": None,
}


class VacancyAnalyzer:
    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=settings.ai_api_key,
            base_url=settings.ai_base_url,
        )
        self.model = settings.ai_model

    async def analyze(self, title: str, description: str, budget: str, source: str) -> dict:
        prompt = ANALYSIS_PROMPT.format(
            title=title,
            description=description[:800],
            budget=budget,
            source=source,
        )

        try:
            resp = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=300,
            )
            content = resp.choices[0].message.content or ""
            logger.debug("ai.raw_response", content=content[:200])
            result = _extract_json(content)
            result.setdefault("summary", title[:100])
            return result
        except Exception as e:
            logger.error("ai.analyze.error", error=str(e), title=title[:50])
            return {**DEFAULT_ANALYSIS, "summary": title[:100]}

    async def daily_digest(self, vacancies: list[dict]) -> str:
        if not vacancies:
            return "За последние 24 часа подходящих горячих вакансий не найдено."

        listings = "\n".join(
            f"- [{v['source']}] {v['title']} | Score: {v['ai_score']} | {v.get('budget', 'N/A')}"
            for v in vacancies[:15]
        )

        try:
            resp = await self.client.chat.completions.create(
                model=self.model,
                messages=[{
                    "role": "user",
                    "content": f"Составь краткую сводку лучших фриланс-заказов на русском. "
                               f"Топ-3 и почему.\n\n{listings}",
                }],
                temperature=0.5,
                max_tokens=500,
            )
            return resp.choices[0].message.content
        except Exception as e:
            logger.error("ai.digest.error", error=str(e))
            return f"Найдено {len(vacancies)} горячих вакансий."
