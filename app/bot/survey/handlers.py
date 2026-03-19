from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.survey.keyboards import cancel_keyboard, choice_keyboard
from app.bot.survey.states import SurveyStates
from app.core.env_data import SUPPORT_CHAT_ID
from app.db.mongo import create_ticket
from app.bot.support.keyboards import take_ticket_keyboard
from app.services.survey_config import get_service_by_key, get_steps, load_survey_config
from app.utils.locales import t

router = Router()


@router.callback_query(F.data.startswith("service:"))
async def on_service_selected(cb: CallbackQuery, state: FSMContext, locale: str):
    service_key = cb.data.split(":")[1]
    config = load_survey_config()
    service = get_service_by_key(config, service_key)

    if not service:
        await cb.answer(t("service_not_found", locale), show_alert=True)
        return

    steps = get_steps(service)
    await state.update_data(
        service_key=service_key,
        step_index=0,
        answers=[],
        user_id=cb.from_user.id,
        username=cb.from_user.username or "",
        first_name=cb.from_user.first_name or "",
    )
    await _ask_step(cb.message, steps[0], locale, edit=True)
    await state.set_state(SurveyStates.in_progress)
    await cb.answer()


@router.callback_query(F.data.startswith("survey_answer:"), SurveyStates.in_progress)
async def on_choice_answer(cb: CallbackQuery, state: FSMContext, locale: str):
    value = cb.data.split(":")[1]
    await _process_answer(cb.message, state, locale, value, edit=True)
    await cb.answer()


@router.message(SurveyStates.in_progress)
async def on_text_answer(message: Message, state: FSMContext, locale: str):
    await _process_answer(message, state, locale, message.text, edit=False)


@router.callback_query(F.data == "survey_cancel")
async def on_survey_cancel(cb: CallbackQuery, state: FSMContext, locale: str):
    await state.clear()
    await cb.message.edit_text(t("survey_cancelled", locale))
    await cb.answer()

    from app.bot.start.keyboards import services_keyboard
    from app.core.env_data import COMPANY_NAME
    await cb.message.answer(
        t("start_message", locale, company=COMPANY_NAME),
        reply_markup=services_keyboard(locale),
    )


async def _process_answer(message: Message, state: FSMContext, locale: str, value: str, edit: bool):
    data = await state.get_data()
    config = load_survey_config()
    service = get_service_by_key(config, data["service_key"])
    steps = get_steps(service)

    step_index = data["step_index"]
    answers = data["answers"]
    answers.append({"step_key": steps[step_index]["key"], "value": value})

    next_index = step_index + 1

    if next_index < len(steps):
        await state.update_data(step_index=next_index, answers=answers)
        await _ask_step(message, steps[next_index], locale, edit=edit)
    else:
        await state.clear()
        await _finish_survey(message, service, answers, locale, edit=edit, fsm_data=data)


async def _ask_step(message: Message, step: dict, locale: str, edit: bool):
    question = step["question"].get(locale, step["question"]["en"])

    if step["type"] == "choice":
        kb = choice_keyboard(step, locale)
    else:
        kb = cancel_keyboard(locale)

    if edit:
        await message.edit_text(question, reply_markup=kb)
    else:
        await message.answer(question, reply_markup=kb)


async def _finish_survey(
    message: Message, service: dict, answers: list[dict], locale: str, edit: bool, fsm_data: dict
):
    service_name = service["name"].get(locale, service["name"]["en"])
    user_id = fsm_data["user_id"]
    username = fsm_data["username"]
    first_name = fsm_data["first_name"]

    lines = [f"<b>{service_name}</b>", ""]
    for ans in answers:
        lines.append(f"• <b>{ans['step_key']}</b>: {ans['value']}")
    summary = "\n".join(lines)

    topic_title = f"{service_name} — {first_name or username or user_id}"
    forum = await message.bot.create_forum_topic(chat_id=SUPPORT_CHAT_ID, name=topic_title[:128])

    await message.bot.send_message(
        chat_id=SUPPORT_CHAT_ID,
        message_thread_id=forum.message_thread_id,
        text=summary,
        reply_markup=take_ticket_keyboard("en"),
    )

    ticket = await create_ticket(
        user_id=user_id,
        username=username,
        first_name=first_name,
        thread_id=forum.message_thread_id,
        chat_id=SUPPORT_CHAT_ID,
        survey_answers=answers,
    )

    confirmation = t("survey_done", locale, ticket_id=ticket["ticket_id"])
    if edit:
        await message.edit_text(confirmation)
    else:
        await message.answer(confirmation)
