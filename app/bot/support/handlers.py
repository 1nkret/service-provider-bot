from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from app.bot.support.keyboards import close_ticket_keyboard, rate_keyboard, take_ticket_keyboard
from app.core.env_data import SUPPORT_CHAT_ID
from app.db.mongo import (
    append_history,
    close_ticket,
    get_active_ticket_by_user,
    get_ticket_by_thread,
    rate_ticket,
    take_ticket,
)
from app.utils.locales import t

router = Router()


# --- Support chat handlers (forum topics) ---

@router.callback_query(F.data == "take_ticket")
async def on_take_ticket(cb: CallbackQuery):
    thread_id = cb.message.message_thread_id
    ticket = await get_ticket_by_thread(thread_id, cb.message.chat.id)
    if not ticket:
        await cb.answer("Ticket not found", show_alert=True)
        return

    if ticket["status"] != "open":
        await cb.answer("Already taken", show_alert=True)
        return

    await take_ticket(ticket["ticket_id"], cb.from_user.id)
    await cb.message.edit_reply_markup(reply_markup=close_ticket_keyboard("en"))

    await cb.message.bot.send_message(
        chat_id=ticket["user_id"],
        text=t("manager_connected", "en"),
    )
    await cb.answer("Ticket taken")


@router.callback_query(F.data == "close_ticket")
async def on_close_ticket(cb: CallbackQuery):
    thread_id = cb.message.message_thread_id
    ticket = await get_ticket_by_thread(thread_id, cb.message.chat.id)
    if not ticket:
        await cb.answer("Ticket not found", show_alert=True)
        return

    await close_ticket(ticket["ticket_id"])
    await cb.message.edit_reply_markup(reply_markup=None)

    await cb.message.bot.send_message(
        chat_id=ticket["user_id"],
        text=t("ticket_closed_rate", "en"),
        reply_markup=rate_keyboard(),
    )

    await cb.message.bot.close_forum_topic(chat_id=cb.message.chat.id, message_thread_id=thread_id)
    await cb.answer("Ticket closed")


@router.message(F.chat.id == SUPPORT_CHAT_ID, F.is_topic_message)
async def support_reply_in_topic(message: Message):
    if message.from_user.is_bot:
        return

    ticket = await get_ticket_by_thread(message.message_thread_id, message.chat.id)
    if not ticket or ticket["status"] != "in_progress":
        return

    await append_history(ticket["ticket_id"], {"from": "support", "text": message.text or ""})

    if message.text:
        await message.bot.send_message(chat_id=ticket["user_id"], text=message.text)
    if message.photo:
        await message.bot.send_photo(chat_id=ticket["user_id"], photo=message.photo[-1].file_id, caption=message.caption)
    if message.document:
        await message.bot.send_document(chat_id=ticket["user_id"], document=message.document.file_id, caption=message.caption)


# --- User PM handlers ---

@router.callback_query(F.data.startswith("rate:"))
async def on_rate(cb: CallbackQuery, locale: str):
    value = int(cb.data.split(":")[1])
    ticket = await get_active_ticket_by_user(cb.from_user.id)

    if not ticket:
        # Rating after close — find the most recent closed ticket
        from app.db.client import db
        ticket = await db.tickets.find_one(
            {"user_id": cb.from_user.id, "status": "closed", "rate": None},
            sort=[("created_at", -1)],
        )

    if ticket:
        await rate_ticket(ticket["ticket_id"], value)

    await cb.message.edit_text(t("thanks_for_rate", locale))
    await cb.answer()
