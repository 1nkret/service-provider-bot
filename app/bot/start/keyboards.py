from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.services.survey_config import get_services, load_survey_config
from app.utils.keyboards import build_rows
from app.utils.locales import t

_LANGUAGES = [
    ("uk", "🇺🇦 Українська"),
    ("en", "🇬🇧 English"),
    ("ru", "🇷🇺 Русский"),
]


def language_keyboard(priority_lang: str | None = None) -> InlineKeyboardMarkup:
    langs = list(_LANGUAGES)
    if priority_lang:
        langs.sort(key=lambda x: x[0] != priority_lang)

    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=label, callback_data=f"lang:{code}") for code, label in langs]
    ])


def services_keyboard(locale: str) -> InlineKeyboardMarkup:
    config = load_survey_config()
    services = get_services(config)

    buttons = [
        InlineKeyboardButton(
            text=svc["name"].get(locale, svc["name"]["en"]),
            callback_data=f"service:{svc['key']}",
        )
        for svc in services
    ]

    rows = build_rows(buttons, per_row=2)
    rows.append([InlineKeyboardButton(text=t("btn_change_lang", locale), callback_data="change_lang")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
