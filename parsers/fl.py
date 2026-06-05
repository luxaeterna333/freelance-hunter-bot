from bs4 import BeautifulSoup

from .base import BaseParser, VacancyData

CATEGORIES = [
    "/projects/category/programmirovanie/",
    "/projects/category/sozdanie-sajtov/",
    "/projects/category/verstka/",
    "/projects/category/internet-magaziny/",
]


class FLParser(BaseParser):
    source = "fl"
    BASE = "https://www.fl.ru"

    async def parse(self) -> list[VacancyData]:
        results = []
        for cat in CATEGORIES:
            items = await self._parse_category(cat)
            results.extend(items)
        seen = set()
        return [v for v in results if v.url not in seen and not seen.add(v.url)]

    async def _parse_category(self, path: str) -> list[VacancyData]:
        try:
            html = await self._fetch(f"{self.BASE}{path}")
        except Exception:
            return []

        soup = BeautifulSoup(html, "lxml")
        items = []

        for div in soup.select("[id^='project-item']"):
            # Skip "Вакансия" (paid response) — keep only "Заказ" (free response)
            foot = div.select_one(".b-post__foot")
            if foot and "Вакансия" in foot.get_text():
                continue

            link_el = div.select_one("h2 a")
            if not link_el:
                continue

            title = link_el.get_text(strip=True)
            if not title or len(title) < 5:
                continue

            href = link_el.get("href", "")
            if not href.startswith("http"):
                href = f"{self.BASE}{href}"

            desc_el = div.select_one(".b-post__body, .b-post__txt")
            description = desc_el.get_text(strip=True)[:500] if desc_el else ""

            price_el = div.select_one(".b-post__price, .text-4, .b-post__budget")
            budget = self._extract_budget(price_el.get_text(strip=True)) if price_el else None

            v = VacancyData(
                source=self.source,
                title=title,
                description=description,
                budget_min=budget,
                budget_max=budget,
                currency="RUB",
                url=href,
            )
            v.generate_id()
            items.append(v)

        return items

    @staticmethod
    def _extract_budget(text: str) -> int | None:
        cleaned = "".join(c for c in text if c.isdigit())
        return int(cleaned) if cleaned else None
