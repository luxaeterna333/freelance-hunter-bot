import structlog
from openai import AsyncOpenAI

from config import settings

logger = structlog.get_logger()

RESPONSE_PROMPT = """Generate a freelance job application message.

CRITICAL: Detect the language of the vacancy title and description below, and write the ENTIRE response in THAT SAME language. If the vacancy is in Russian — respond in Russian. If in English — respond in English. Match the vacancy language exactly.

Requirements:
- Natural and human, NOT templated
- Short (3-5 sentences)
- Specific to the task
- Highlight experience in Telegram bots, automation, and parsing
- Suggest fast delivery if the task is simple
- No filler phrases or clichés

Vacancy:
Title: {title}
Description: {description}
Budget: {budget}
Complexity: {complexity}
Suggested price: {suggested_price}
Suggested deadline: {suggested_days} days

Write as an experienced developer messaging in a chat:
- Get straight to the point
- Show you understood the task
- Mention relevant experience
- Propose a concrete plan/timeline
- End with a call to action"""


class ResponseGenerator:
    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=settings.ai_api_key,
            base_url=settings.ai_base_url,
        )
        self.model = settings.ai_model

    async def generate(
        self, title: str, description: str, budget: str = "не указан",
        complexity: str = "medium", suggested_price: int = None,
        suggested_days: int = None,
    ) -> str:
        prompt = RESPONSE_PROMPT.format(
            title=title,
            description=description[:1500],
            budget=budget,
            complexity=complexity,
            suggested_price=suggested_price or "не определена",
            suggested_days=suggested_days or "не определен",
        )

        try:
            resp = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=400,
            )
            return resp.choices[0].message.content.strip()
        except Exception as e:
            logger.error("ai.respond.error", error=str(e))
            if any("Ѐ" <= c <= "ӿ" for c in title):
                return (
                    f"Привет! Готов взяться за задачу \"{title}\". "
                    f"Есть опыт в подобных проектах, могу сделать быстро и качественно. "
                    f"Напишите, обсудим детали."
                )
            return (
                f"Hi! I'm ready to take on \"{title}\". "
                f"I have experience with similar projects and can deliver quickly. "
                f"Let's discuss the details."
            )
