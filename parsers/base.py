import hashlib
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

import aiohttp
import structlog
from fake_useragent import UserAgent
from tenacity import retry, stop_after_attempt, wait_exponential

from config import settings

logger = structlog.get_logger()


@dataclass
class VacancyData:
    external_id: str = ""
    source: str = ""
    title: str = ""
    description: str = ""
    budget_min: int | None = None
    budget_max: int | None = None
    currency: str = "RUB"
    url: str = ""
    technologies: str = ""

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if v is not None or k in ("budget_min", "budget_max")}

    def generate_id(self) -> str:
        raw = f"{self.source}:{self.title}:{self.url}"
        self.external_id = hashlib.md5(raw.encode()).hexdigest()
        return self.external_id


class BaseParser(ABC):
    source: str = "unknown"

    def __init__(self):
        self.ua = UserAgent()
        self.proxy = settings.proxy_url or None

    def _headers(self) -> dict:
        return {
            "User-Agent": self.ua.random,
            "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
        }

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=30))
    async def _fetch(self, url: str, params: dict = None) -> str:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                url, headers=self._headers(), params=params,
                proxy=self.proxy, timeout=aiohttp.ClientTimeout(total=30),
            ) as resp:
                resp.raise_for_status()
                return await resp.text()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=30))
    async def _fetch_json(self, url: str, params: dict = None) -> dict:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                url, headers=self._headers(), params=params,
                proxy=self.proxy, timeout=aiohttp.ClientTimeout(total=30),
            ) as resp:
                resp.raise_for_status()
                return await resp.json()

    @abstractmethod
    async def parse(self) -> list[VacancyData]:
        ...

    async def run(self) -> list[VacancyData]:
        try:
            results = await self.parse()
            logger.info("parser.done", source=self.source, count=len(results))
            return results
        except Exception as e:
            logger.error("parser.error", source=self.source, error=str(e))
            return []
