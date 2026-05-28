import re

ENTERPRISE_KEYWORDS = [
    "enterprise", "erp", "sap", "1c", "1с", "bitrix24", "битрикс",
    "team lead", "тимлид", "архитектор", "senior architect",
    "full-time", "полная занятость", "офис", "релокация",
    "nda", "сертификация", "iso", "pci dss",
]

LOW_QUALITY_KEYWORDS = [
    "за 500 рублей", "бесплатно", "нужен бесплатно", "за еду",
    "студенческий проект", "курсовая", "дипломная",
    "ищу партнера за долю", "за процент",
]

RELEVANT_KEYWORDS = [
    "telegram", "бот", "bot", "парсер", "parser", "scraping",
    "автоматизация", "automation", "api", "интеграция",
    "python", "node", "javascript", "discord",
    "openai", "gpt", "chatgpt", "ai", "нейросет",
    "mini app", "webapp", "web app",
    "backend", "бэкенд", "скрипт", "script",
]


class VacancyFilter:
    def __init__(
        self,
        min_budget: int = 1000,
        max_budget: int = 500000,
        user_keywords: list[str] = None,
        blacklist: list[str] = None,
    ):
        self.min_budget = min_budget
        self.max_budget = max_budget
        self.user_keywords = [k.lower() for k in (user_keywords or [])]
        self.blacklist = [k.lower() for k in (blacklist or [])]

    def passes(self, title: str, description: str, budget: int | None) -> bool:
        text = f"{title} {description}".lower()

        if any(w in text for w in self.blacklist):
            return False

        if any(w in text for w in LOW_QUALITY_KEYWORDS):
            return False

        if budget is not None and budget < self.min_budget:
            return False
        if budget is not None and budget > self.max_budget:
            return False

        enterprise_hits = sum(1 for kw in ENTERPRISE_KEYWORDS if kw in text)
        if enterprise_hits >= 2:
            return False

        has_relevant = any(kw in text for kw in RELEVANT_KEYWORDS)
        has_user_kw = not self.user_keywords or any(kw in text for kw in self.user_keywords)

        return has_relevant and has_user_kw

    @staticmethod
    def relevance_boost(title: str, description: str) -> int:
        text = f"{title} {description}".lower()
        score = 0
        for kw in RELEVANT_KEYWORDS:
            if kw in text:
                score += 5
        return min(score, 30)
