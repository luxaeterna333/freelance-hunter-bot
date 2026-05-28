from .base import BaseParser, VacancyData


class HabrParser(BaseParser):
    """Habr Freelance shut down (410). Parser disabled."""
    source = "habr_freelance"

    async def parse(self) -> list[VacancyData]:
        return []
