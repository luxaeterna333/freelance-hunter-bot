import re
from bs4 import BeautifulSoup

from .base import BaseParser, VacancyData

CHANNELS = [
    "freelancetaverna",       # active daily, mixed freelance orders
    "it_zakazy",              # active daily, IT orders with prices
    "freelance_zakazy",       # active daily, freelance orders
]

KEYWORDS = [
    # Боты и автоматизация
    "бот", "bot", "парс", "pars", "scraping", "telegram", "python",
    "скрипт", "script", "интеграци", "integrat", "api",
    "backend", "бэкенд", "fastapi", "django", "flask",
    "aiohttp", "aiogram", "selenium", "playwright",
    # Сайты и веб
    "сайт", "лендинг", "landing", "website", "веб", "web",
    "интернет-магазин", "wordpress", "tilda", "тильда",
    "верстк", "html", "css", "frontend", "фронтенд",
    "разработка сайт", "создание сайт",
]

EXCLUDE = [
    "копирайт", "рилс", "монтаж", "smm",
    "маркетолог", "авитолог", "таргетолог",
    "иллюстр", "3d", "unity", "gamedesign",
    "в штат", "full-time", "fulltime", "в офис", "офисная",
]


class TelegramChannelParser(BaseParser):
    source = "telegram"

    async def parse(self) -> list[VacancyData]:
        results = []
        for channel in CHANNELS:
            items = await self._parse_channel(channel)
            results.extend(items)
        seen = set()
        return [v for v in results if v.external_id not in seen and not seen.add(v.external_id)]

    async def _parse_channel(self, channel: str) -> list[VacancyData]:
        url = f"https://t.me/s/{channel}"
        try:
            html = await self._fetch(url)
        except Exception:
            return []

        soup = BeautifulSoup(html, "html.parser")
        items = []

        for msg in soup.select(".tgme_widget_message_wrap"):
            text_el = msg.select_one(".tgme_widget_message_text")
            if not text_el:
                continue

            text = text_el.get_text(separator="\n", strip=True)
            if len(text) < 30:
                continue

            if not self._is_relevant(text):
                continue

            msg_link_el = msg.select_one(".tgme_widget_message_date")
            msg_link = ""
            if msg_link_el and msg_link_el.get("href"):
                msg_link = msg_link_el["href"]

            msg_id = ""
            if msg_link:
                parts = msg_link.rstrip("/").split("/")
                msg_id = f"{channel}_{parts[-1]}" if parts else ""

            title = self._extract_title(text)
            budget = self._extract_budget(text)

            v = VacancyData(
                external_id=msg_id or "",
                source=self.source,
                title=title,
                description=text[:500],
                budget_min=budget,
                budget_max=budget,
                currency="RUB",
                url=msg_link or f"https://t.me/{channel}",
            )
            if not v.external_id:
                v.generate_id()
            items.append(v)

        return items

    @staticmethod
    def _is_relevant(text: str) -> bool:
        lower = text.lower()
        if any(ex in lower for ex in EXCLUDE):
            return False
        return any(kw in lower for kw in KEYWORDS)

    @staticmethod
    def _extract_title(text: str) -> str:
        first_line = text.split("\n")[0].strip()
        first_line = re.sub(r"[#@]\S+", "", first_line).strip()
        if len(first_line) > 10:
            return first_line[:120]
        for line in text.split("\n"):
            line = line.strip()
            if len(line) > 10:
                return line[:120]
        return text[:120]

    @staticmethod
    def _extract_budget(text: str) -> int | None:
        patterns = [
            r"(\d[\d\s]*)\s*(?:руб|₽|rub|р\.)",
            r"(?:бюджет|оплата|цена|budget)\s*[:\-—]?\s*(\d[\d\s]*)",
            r"\$\s*(\d[\d\s]*)",
        ]
        for pat in patterns:
            m = re.search(pat, text, re.IGNORECASE)
            if m:
                num = m.group(1).replace(" ", "")
                if num.isdigit():
                    return int(num)
        return None
