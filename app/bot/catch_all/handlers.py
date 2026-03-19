from aiogram import F, Router
from aiogram.types import Message

from app.core.env_data import SUPPORT_CHAT_ID
from app.db.mongo import append_history, get_active_ticket_by_user
from app.utils.locales import t

router = Router()


@router.message(F.chat.type == "private")
async def handle_user_message(message: Message, locale: str):
    ticket = await get_active_ticket_by_user(message.from_user.id)

    if not ticket:
        await message.answer(t("no_active_ticket", locale))
        return

    if ticket["status"] != "in_progress":
        await message.answer(t("waiting_for_manager", locale))
        return

    await append_history(ticket["ticket_id"], {"from": "user", "text": message.text or ""})

    if message.text:
        await message.bot.send_message(
            chat_id=SUPPORT_CHAT_ID,
            message_thread_id=ticket["thread_id"],
            text=message.text,
        )
    if message.photo:
        await message.bot.send_photo(
            chat_id=SUPPORT_CHAT_ID,
            message_thread_id=ticket["thread_id"],
            photo=message.photo[-1].file_id,
            caption=message.caption,
        )
    if message.document:
        await message.bot.send_document(
            chat_id=SUPPORT_CHAT_ID,
            message_thread_id=ticket["thread_id"],
            document=message.document.file_id,
            caption=message.caption,
        )
