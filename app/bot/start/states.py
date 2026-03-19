from aiogram.fsm.state import State, StatesGroup


class StartStates(StatesGroup):
    choosing_language = State()
