from datetime import datetime
from sqlalchemy import (
    BigInteger, Boolean, Column, DateTime, Float, ForeignKey,
    Integer, String, Text, UniqueConstraint, Index,
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    telegram_id = Column(BigInteger, unique=True, nullable=False, index=True)
    username = Column(String(255))
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    min_budget = Column(Integer, default=1000)
    max_budget = Column(Integer, default=500000)
    keywords = Column(Text, default="")
    blacklist_words = Column(Text, default="")
    notify_hot_only = Column(Boolean, default=False)
    auto_respond = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    hidden = relationship("HiddenVacancy", back_populates="user", cascade="all, delete-orphan")


class Vacancy(Base):
    __tablename__ = "vacancies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    external_id = Column(String(512), nullable=False)
    source = Column(String(50), nullable=False)
    title = Column(String(1024), nullable=False)
    description = Column(Text, default="")
    budget_min = Column(Integer)
    budget_max = Column(Integer)
    currency = Column(String(10), default="RUB")
    url = Column(Text, nullable=False)
    technologies = Column(Text, default="")
    complexity = Column(String(20), default="medium")
    ai_score = Column(Integer, default=0)
    ai_summary = Column(Text, default="")
    is_hot = Column(Boolean, default=False)
    profitability = Column(Float, default=0.0)
    win_chance = Column(Float, default=0.0)
    suggested_price = Column(Integer)
    suggested_days = Column(Integer)
    parsed_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("external_id", "source", name="uq_vacancy_source"),
        Index("ix_vacancy_score", "ai_score"),
        Index("ix_vacancy_parsed", "parsed_at"),
    )


class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.telegram_id", ondelete="CASCADE"))
    vacancy_id = Column(Integer, ForeignKey("vacancies.id", ondelete="CASCADE"))
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="favorites")
    vacancy = relationship("Vacancy")

    __table_args__ = (
        UniqueConstraint("user_id", "vacancy_id", name="uq_fav"),
    )


class HiddenVacancy(Base):
    __tablename__ = "hidden_vacancies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.telegram_id", ondelete="CASCADE"))
    vacancy_id = Column(Integer, ForeignKey("vacancies.id", ondelete="CASCADE"))

    user = relationship("User", back_populates="hidden")

    __table_args__ = (
        UniqueConstraint("user_id", "vacancy_id", name="uq_hidden"),
    )


class ResponseLog(Base):
    __tablename__ = "response_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.telegram_id", ondelete="CASCADE"))
    vacancy_id = Column(Integer, ForeignKey("vacancies.id", ondelete="CASCADE"))
    response_text = Column(Text, nullable=False)
    sent = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class ParseLog(Base):
    __tablename__ = "parse_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source = Column(String(50), nullable=False)
    vacancies_found = Column(Integer, default=0)
    new_vacancies = Column(Integer, default=0)
    errors = Column(Text)
    duration_sec = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
