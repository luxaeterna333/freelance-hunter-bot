from aiogram.fsm.state import State, StatesGroup


class FilterStates(StatesGroup):
    waiting_min_budget = State()
    waiting_max_budget = State()
    waiting_keywords = State()
    waiting_blacklist = State()


class ResponseStates(StatesGroup):
    preview_response = State()
