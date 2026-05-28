from .base import BaseParser, VacancyData

SEARCH_QUERIES = [
    "telegram бот разработка",
    "python автоматизация",
    "парсинг данных",
    "discord бот",
    "api интеграция",
    "openai gpt",
    "node.js backend",
]


class HeadHunterParser(BaseParser):
    source = "hh"
    API_URL = "https://api.hh.ru/vacancies"

    def _headers(self) -> dict:
        return {
            "User-Agent": "FreelanceHunterBot/1.0 (bot@example.com)",
            "Accept": "application/json",
        }

    async def parse(self) -> list[VacancyData]:
        results = []
        for query in SEARCH_QUERIES:
            items = await self._search(query)
            results.extend(items)
        seen = set()
        return [v for v in results if v.url not in seen and not seen.add(v.url)]

    async def _search(self, query: str) -> list[VacancyData]:
        params = {
            "text": query,
            "area": 113,
            "per_page": 20,
            "order_by": "publication_time",
            "search_field": "name",
        }
        try:
            data = await self._fetch_json(self.API_URL, params)
        except Exception:
            return []

        items = []
        for item in data.get("items", []):
            salary = item.get("salary") or {}
            budget_min = salary.get("from")
            budget_max = salary.get("to")
            currency = salary.get("currency", "RUR")
            if currency == "RUR":
                currency = "RUB"

            snippet = item.get("snippet", {})
            desc_parts = [snippet.get("requirement", ""), snippet.get("responsibility", "")]
            description = " ".join(p for p in desc_parts if p)

            v = VacancyData(
                external_id=str(item["id"]),
                source=self.source,
                title=item["name"],
                description=description,
                budget_min=budget_min,
                budget_max=budget_max,
                currency=currency,
                url=item["alternate_url"],
            )
            items.append(v)
        return items
