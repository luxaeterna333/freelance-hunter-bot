from bs4 import BeautifulSoup

from .base import BaseParser, VacancyData

SEARCH_QUERIES = [
    "telegram бот", "парсер", "автоматизация",
    "discord бот", "api интеграция", "python скрипт",
]


class KworkParser(BaseParser):
    """Parse Kwork want-ads via rendered HTML with JS data."""
    source = "kwork"

    async def parse(self) -> list[VacancyData]:
        results = []
        for query in SEARCH_QUERIES:
            items = await self._parse_query(query)
            results.extend(items)
        seen = set()
        return [v for v in results if v.url not in seen and not seen.add(v.url)]

    async def _parse_query(self, query: str) -> list[VacancyData]:
        url = "https://kwork.ru/projects"
        params = {"keyword": query, "a": 1}
        try:
            html = await self._fetch(url, params)
        except Exception:
            return []

        soup = BeautifulSoup(html, "lxml")
        items = []

        import json
        for script in soup.select("script"):
            text = script.string or ""
            if "window.__NUXT__" in text or "projects" in text.lower():
                try:
                    start = text.find("[{")
                    end = text.rfind("}]") + 2
                    if start > 0 and end > start:
                        data = json.loads(text[start:end])
                        for proj in data:
                            if isinstance(proj, dict) and "name" in proj:
                                v = VacancyData(
                                    external_id=str(proj.get("id", "")),
                                    source=self.source,
                                    title=proj.get("name", ""),
                                    description=proj.get("description", "")[:500],
                                    budget_min=proj.get("price_limit"),
                                    budget_max=proj.get("price_limit"),
                                    currency="RUB",
                                    url=f"https://kwork.ru/projects/{proj.get('id', '')}",
                                )
                                if not v.external_id:
                                    v.generate_id()
                                items.append(v)
                except (json.JSONDecodeError, ValueError):
                    continue

        # Fallback: try finding any project data in meta/links
        if not items:
            for a in soup.select("a[href*='/projects/']"):
                title = a.get_text(strip=True)
                href = a.get("href", "")
                if not title or len(title) < 10 or "category" in href:
                    continue
                if not href.startswith("http"):
                    href = f"https://kwork.ru{href}"

                v = VacancyData(
                    source=self.source,
                    title=title,
                    description="",
                    url=href,
                )
                v.generate_id()
                items.append(v)

        return items
