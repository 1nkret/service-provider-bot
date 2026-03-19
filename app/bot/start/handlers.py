from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.start.keyboards import language_keyboard, services_keyboard
from app.bot.start.states import StartStates
from app.core.env_data import COMPANY_NAME
from app.db.mongo import set_locale
from app.utils.locales import SUPPORTED_LOCALES, t

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()

    tg_lang = message.from_user.language_code
    priority = tg_lang if tg_lang in SUPPORTED_LOCALES else None

    await state.set_state(StartStates.choosing_language)
    await message.answer(
        "🌐 Please choose your language / Оберіть мову / Выберите язык:",
        reply_markup=language_keyboard(priority),
    )


@router.callback_query(F.data == "change_lang")
async def change_language(cb: CallbackQuery, state: FSMContext):
    await state.set_state(StartStates.choosing_language)
    await cb.message.edit_text(
        "🌐 Please choose your language / Оберіть мову / Выберите язык:",
        reply_markup=language_keyboard(),
    )
    await cb.answer()


@router.callback_query(F.data.startswith("lang:"), StartStates.choosing_language)
async def on_language_chosen(cb: CallbackQuery, state: FSMContext):
    locale = cb.data.split(":")[1]
    await set_locale(cb.from_user.id, locale)
    await state.clear()
    await _show_main_menu(cb.message, locale, edit=True)
    await cb.answer()


@router.callback_query(F.data == "back_to_menu")
async def back_to_menu(cb: CallbackQuery, state: FSMContext, locale: str):
    await state.clear()
    await _show_main_menu(cb.message, locale, edit=True)
    await cb.answer()


async def _show_main_menu(message: Message, locale: str, edit: bool = False):
    text = t("start_message", locale, company=COMPANY_NAME)
    kb = services_keyboard(locale)

    if edit:
        await message.edit_text(text, reply_markup=kb)
    else:
        await message.answer(text, reply_markup=kb)
