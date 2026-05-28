from aiogram import Router

from .start import router as start_router
from .vacancies import router as vacancies_router
from .filters import router as filters_router
from .respond import router as respond_router
from .stats import router as stats_router
from .settings import router as settings_router


def setup_routers() -> Router:
    root = Router()
    root.include_router(start_router)
    root.include_router(vacancies_router)
    root.include_router(respond_router)
    root.include_router(filters_router)
    root.include_router(stats_router)
    root.include_router(settings_router)
    return root
