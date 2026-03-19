from datetime import datetime, timezone

from app.db.client import db

users = db.users
tickets = db.tickets
counters = db.counters


async def ensure_indexes():
    await users.create_index("user_id", unique=True)
    await tickets.create_index("user_id")
    await tickets.create_index("thread_id")


async def get_or_create_user(user_id: int, username: str, first_name: str, language_code: str = "en") -> dict:
    user = await users.find_one({"user_id": user_id})
    if user:
        return user

    doc = {
        "user_id": user_id,
        "username": username,
        "first_name": first_name,
        "locale": language_code,
        "created_at": datetime.now(timezone.utc),
    }
    await users.insert_one(doc)
    return doc


async def set_locale(user_id: int, locale: str):
    await users.update_one({"user_id": user_id}, {"$set": {"locale": locale}})


async def get_locale(user_id: int) -> str | None:
    user = await users.find_one({"user_id": user_id}, {"locale": 1})
    return user["locale"] if user else None


async def _next_ticket_id() -> int:
    result = await counters.find_one_and_update(
        {"_id": "ticket_id"},
        {"$inc": {"seq": 1}},
        upsert=True,
        return_document=True,
    )
    return result["seq"]


async def create_ticket(
    user_id: int,
    username: str,
    first_name: str,
    thread_id: int,
    chat_id: int,
    survey_answers: list[dict],
) -> dict:
    ticket_id = await _next_ticket_id()
    doc = {
        "ticket_id": ticket_id,
        "user_id": user_id,
        "support_id": None,
        "status": "open",
        "user_info": {"id": user_id, "username": username, "first_name": first_name},
        "thread_id": thread_id,
        "chat_id": chat_id,
        "survey_answers": survey_answers,
        "created_at": datetime.now(timezone.utc),
        "history": [],
        "rate": None,
    }
    await tickets.insert_one(doc)
    return doc


async def get_active_ticket_by_user(user_id: int) -> dict | None:
    return await tickets.find_one({"user_id": user_id, "status": {"$in": ["open", "in_progress"]}})


async def get_ticket_by_thread(thread_id: int, chat_id: int) -> dict | None:
    return await tickets.find_one({"thread_id": thread_id, "chat_id": chat_id, "status": {"$ne": "closed"}})


async def take_ticket(ticket_id: int, support_id: int):
    await tickets.update_one(
        {"ticket_id": ticket_id},
        {"$set": {"support_id": support_id, "status": "in_progress"}},
    )


async def close_ticket(ticket_id: int):
    await tickets.update_one({"ticket_id": ticket_id}, {"$set": {"status": "closed"}})


async def rate_ticket(ticket_id: int, rate: int):
    await tickets.update_one({"ticket_id": ticket_id}, {"$set": {"rate": rate}})


async def append_history(ticket_id: int, entry: dict):
    entry["ts"] = datetime.now(timezone.utc)
    await tickets.update_one({"ticket_id": ticket_id}, {"$push": {"history": entry}})
