from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.utils.keyboards import build_rows
from app.utils.locales import t


def choice_keyboard(step: dict, locale: str) -> InlineKeyboardMarkup:
    buttons = [
        InlineKeyboardButton(
            text=opt["label"].get(locale, opt["label"]["en"]),
            callback_data=f"survey_answer:{opt['value']}",
        )
        for opt in step["options"]
    ]

    rows = build_rows(buttons, per_row=2)
    rows.append([InlineKeyboardButton(text=t("btn_cancel", locale), callback_data="survey_cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def cancel_keyboard(locale: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("btn_cancel", locale), callback_data="survey_cancel")]
    ])
