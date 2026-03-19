from aiogram.fsm.state import State, StatesGroup


class SurveyStates(StatesGroup):
    in_progress = State()
