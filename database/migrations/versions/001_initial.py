"""Initial migration

Revision ID: 001
Revises:
Create Date: 2026-05-28
"""
from alembic import op
import sqlalchemy as sa

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("telegram_id", sa.BigInteger(), unique=True, nullable=False, index=True),
        sa.Column("username", sa.String(255)),
        sa.Column("is_active", sa.Boolean(), default=True),
        sa.Column("is_admin", sa.Boolean(), default=False),
        sa.Column("min_budget", sa.Integer(), default=1000),
        sa.Column("max_budget", sa.Integer(), default=500000),
        sa.Column("keywords", sa.Text(), default=""),
        sa.Column("blacklist_words", sa.Text(), default=""),
        sa.Column("notify_hot_only", sa.Boolean(), default=False),
        sa.Column("auto_respond", sa.Boolean(), default=False),
        sa.Column("created_at", sa.DateTime()),
    )

    op.create_table(
        "vacancies",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("external_id", sa.String(512), nullable=False),
        sa.Column("source", sa.String(50), nullable=False),
        sa.Column("title", sa.String(1024), nullable=False),
        sa.Column("description", sa.Text(), default=""),
        sa.Column("budget_min", sa.Integer()),
        sa.Column("budget_max", sa.Integer()),
        sa.Column("currency", sa.String(10), default="RUB"),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("technologies", sa.Text(), default=""),
        sa.Column("complexity", sa.String(20), default="medium"),
        sa.Column("ai_score", sa.Integer(), default=0),
        sa.Column("ai_summary", sa.Text(), default=""),
        sa.Column("is_hot", sa.Boolean(), default=False),
        sa.Column("profitability", sa.Float(), default=0.0),
        sa.Column("win_chance", sa.Float(), default=0.0),
        sa.Column("suggested_price", sa.Integer()),
        sa.Column("suggested_days", sa.Integer()),
        sa.Column("parsed_at", sa.DateTime()),
        sa.UniqueConstraint("external_id", "source", name="uq_vacancy_source"),
    )
    op.create_index("ix_vacancy_score", "vacancies", ["ai_score"])
    op.create_index("ix_vacancy_parsed", "vacancies", ["parsed_at"])

    op.create_table(
        "favorites",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("users.telegram_id", ondelete="CASCADE")),
        sa.Column("vacancy_id", sa.Integer(), sa.ForeignKey("vacancies.id", ondelete="CASCADE")),
        sa.Column("created_at", sa.DateTime()),
        sa.UniqueConstraint("user_id", "vacancy_id", name="uq_fav"),
    )

    op.create_table(
        "hidden_vacancies",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("users.telegram_id", ondelete="CASCADE")),
        sa.Column("vacancy_id", sa.Integer(), sa.ForeignKey("vacancies.id", ondelete="CASCADE")),
        sa.UniqueConstraint("user_id", "vacancy_id", name="uq_hidden"),
    )

    op.create_table(
        "response_logs",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("users.telegram_id", ondelete="CASCADE")),
        sa.Column("vacancy_id", sa.Integer(), sa.ForeignKey("vacancies.id", ondelete="CASCADE")),
        sa.Column("response_text", sa.Text(), nullable=False),
        sa.Column("sent", sa.Boolean(), default=False),
        sa.Column("created_at", sa.DateTime()),
    )

    op.create_table(
        "parse_logs",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("source", sa.String(50), nullable=False),
        sa.Column("vacancies_found", sa.Integer(), default=0),
        sa.Column("new_vacancies", sa.Integer(), default=0),
        sa.Column("errors", sa.Text()),
        sa.Column("duration_sec", sa.Float()),
        sa.Column("created_at", sa.DateTime()),
    )


def downgrade() -> None:
    op.drop_table("parse_logs")
    op.drop_table("response_logs")
    op.drop_table("hidden_vacancies")
    op.drop_table("favorites")
    op.drop_table("vacancies")
    op.drop_table("users")
