from .base import BaseParser, VacancyData


class FreelancehuntParser(BaseParser):
    """Freelancehunt has a public API for project listings."""
    source = "freelancehunt"
    API_URL = "https://api.freelancehunt.com/v2/projects"

    def _headers(self) -> dict:
        h = super()._headers()
        h["Accept"] = "application/json"
        return h

    async def parse(self) -> list[VacancyData]:
        params = {"skill_id[]": [76, 34, 10, 73]}  # Python, Node.js, Web, Bots
        try:
            data = await self._fetch_json(self.API_URL, params)
        except Exception:
            return []

        items = []
        for proj in data.get("data", []):
            attrs = proj.get("attributes", {})
            budget = attrs.get("budget", {})

            v = VacancyData(
                external_id=str(proj.get("id", "")),
                source=self.source,
                title=attrs.get("name", ""),
                description=attrs.get("description", "")[:500],
                budget_min=budget.get("amount"),
                budget_max=budget.get("amount"),
                currency=budget.get("currency", "UAH"),
                url=attrs.get("link", proj.get("links", {}).get("self", {}).get("api", "")),
            )
            if not v.external_id:
                v.generate_id()
            items.append(v)

        return items
