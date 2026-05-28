from .base import BaseParser, VacancyData
from .kwork import KworkParser
from .hh import HeadHunterParser
from .fl import FLParser
from .freelancehunt import FreelancehuntParser
from .habr import HabrParser
from .telegram_channels import TelegramChannelParser

__all__ = [
    "BaseParser", "VacancyData",
    "KworkParser", "HeadHunterParser", "FLParser",
    "FreelancehuntParser", "HabrParser", "TelegramChannelParser",
]
