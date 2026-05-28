from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from config import settings

_is_sqlite = settings.database_url.startswith("sqlite")

engine_kwargs = {"echo": False}
if _is_sqlite:
    engine_kwargs["connect_args"] = {"timeout": 30}
    url = settings.database_url
    if "?" not in url:
        url += "?cache=shared"
    engine = create_async_engine(url, pool_size=1, max_overflow=0, **engine_kwargs)
else:
    engine_kwargs.update(pool_size=20, max_overflow=10)
    engine = create_async_engine(settings.database_url, **engine_kwargs)

async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db():
    if _is_sqlite:
        async with engine.begin() as conn:
            await conn.execute(
                __import__("sqlalchemy").text("PRAGMA journal_mode=WAL")
            )
            await conn.execute(
                __import__("sqlalchemy").text("PRAGMA busy_timeout=10000")
            )


@asynccontextmanager
async def get_session():
    session = async_session()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
