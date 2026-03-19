from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.utils.locales import t


def take_ticket_keyboard(locale: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("btn_take_ticket", locale), callback_data="take_ticket")]
    ])


def close_ticket_keyboard(locale: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("btn_close_ticket", locale), callback_data="close_ticket")]
    ])


def rate_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=str(i), callback_data=f"rate:{i}") for i in range(1, 6)]
    ])
