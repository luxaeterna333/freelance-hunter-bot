from datetime import datetime, timedelta

from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession

from .models import User, Vacancy, Favorite, HiddenVacancy, ResponseLog, ParseLog


class UserRepo:
    def __init__(self, session: AsyncSession):
        self.s = session

    async def get_or_create(self, telegram_id: int, username: str = None) -> User:
        result = await self.s.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        if not user:
            user = User(telegram_id=telegram_id, username=username)
            self.s.add(user)
            await self.s.flush()
        return user

    async def update_filters(self, telegram_id: int, **kwargs):
        user = await self.get_or_create(telegram_id)
        for k, v in kwargs.items():
            if hasattr(user, k):
                setattr(user, k, v)
        await self.s.flush()

    async def get_all_active(self) -> list[User]:
        result = await self.s.execute(select(User).where(User.is_active == True))
        return list(result.scalars().all())

    async def get_stats(self, telegram_id: int) -> dict:
        fav_count = await self.s.scalar(
            select(func.count(Favorite.id)).where(Favorite.user_id == telegram_id)
        )
        resp_count = await self.s.scalar(
            select(func.count(ResponseLog.id)).where(ResponseLog.user_id == telegram_id)
        )
        return {"favorites": fav_count or 0, "responses": resp_count or 0}


class VacancyRepo:
    def __init__(self, session: AsyncSession):
        self.s = session

    async def upsert(self, data: dict) -> tuple[Vacancy | None, bool]:
        existing = await self.s.execute(
            select(Vacancy).where(
                Vacancy.external_id == data["external_id"],
                Vacancy.source == data["source"],
            )
        )
        if existing.scalar_one_or_none():
            return None, False

        vacancy = Vacancy(**data)
        self.s.add(vacancy)
        await self.s.flush()
        return vacancy, True

    async def get_new_for_user(
        self, user: User, limit: int = 20, offset: int = 0
    ) -> list[Vacancy]:
        hidden_ids = select(HiddenVacancy.vacancy_id).where(
            HiddenVacancy.user_id == user.telegram_id
        )
        q = (
            select(Vacancy)
            .where(Vacancy.id.notin_(hidden_ids))
            .where(Vacancy.ai_score >= 1)
        )
        if user.min_budget:
            q = q.where(
                (Vacancy.budget_min >= user.min_budget) | (Vacancy.budget_min.is_(None))
            )
        if user.max_budget:
            q = q.where(
                (Vacancy.budget_max <= user.max_budget) | (Vacancy.budget_max.is_(None))
            )
        if user.notify_hot_only:
            q = q.where(Vacancy.is_hot == True)

        q = q.order_by(Vacancy.ai_score.desc(), Vacancy.parsed_at.desc())
        q = q.limit(limit).offset(offset)
        result = await self.s.execute(q)
        return list(result.scalars().all())

    async def get_hot(self, threshold: int = 70, limit: int = 10) -> list[Vacancy]:
        since = datetime.utcnow() - timedelta(hours=24)
        result = await self.s.execute(
            select(Vacancy)
            .where(Vacancy.ai_score >= threshold, Vacancy.parsed_at >= since)
            .order_by(Vacancy.ai_score.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_id(self, vacancy_id: int) -> Vacancy | None:
        result = await self.s.execute(select(Vacancy).where(Vacancy.id == vacancy_id))
        return result.scalar_one_or_none()

    async def get_platform_stats(self) -> list[dict]:
        since = datetime.utcnow() - timedelta(days=7)
        result = await self.s.execute(
            select(
                Vacancy.source,
                func.count(Vacancy.id).label("total"),
                func.avg(Vacancy.ai_score).label("avg_score"),
            )
            .where(Vacancy.parsed_at >= since)
            .group_by(Vacancy.source)
        )
        return [{"source": r[0], "total": r[1], "avg_score": round(r[2] or 0, 1)} for r in result.all()]


class FavoriteRepo:
    def __init__(self, session: AsyncSession):
        self.s = session

    async def add(self, user_id: int, vacancy_id: int):
        existing = await self.s.execute(
            select(Favorite).where(Favorite.user_id == user_id, Favorite.vacancy_id == vacancy_id)
        )
        if not existing.scalar_one_or_none():
            self.s.add(Favorite(user_id=user_id, vacancy_id=vacancy_id))
            await self.s.flush()

    async def remove(self, user_id: int, vacancy_id: int):
        await self.s.execute(
            delete(Favorite).where(Favorite.user_id == user_id, Favorite.vacancy_id == vacancy_id)
        )

    async def get_all(self, user_id: int) -> list[Vacancy]:
        result = await self.s.execute(
            select(Vacancy)
            .join(Favorite, Favorite.vacancy_id == Vacancy.id)
            .where(Favorite.user_id == user_id)
            .order_by(Favorite.created_at.desc())
        )
        return list(result.scalars().all())


class HiddenRepo:
    def __init__(self, session: AsyncSession):
        self.s = session

    async def hide(self, user_id: int, vacancy_id: int):
        existing = await self.s.execute(
            select(HiddenVacancy).where(
                HiddenVacancy.user_id == user_id, HiddenVacancy.vacancy_id == vacancy_id
            )
        )
        if not existing.scalar_one_or_none():
            self.s.add(HiddenVacancy(user_id=user_id, vacancy_id=vacancy_id))
            await self.s.flush()


class ParseLogRepo:
    def __init__(self, session: AsyncSession):
        self.s = session

    async def log(self, source: str, found: int, new: int, errors: str = None, duration: float = 0):
        self.s.add(ParseLog(
            source=source, vacancies_found=found,
            new_vacancies=new, errors=errors, duration_sec=duration,
        ))
        await self.s.flush()
