from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Update

from app.db.mongo import get_locale, get_or_create_user


class LocaleMiddleware(BaseMiddleware):
    """Injects `locale` into handler data based on user's saved preference."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        locale = "en"
        user = None

        if isinstance(event, Update):
            if event.message and event.message.from_user:
                user = event.message.from_user
            elif event.callback_query and event.callback_query.from_user:
                user = event.callback_query.from_user

        if user:
            saved_locale = await get_locale(user.id)
            if saved_locale:
                locale = saved_locale
            elif user.language_code:
                locale = user.language_code if user.language_code in ("uk", "en", "ru") else "en"

        data["locale"] = locale
        return await handler(event, data)


class RegisterMiddleware(BaseMiddleware):
    """Ensures user exists in the database on first interaction."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user = None

        if isinstance(event, Update):
            if event.message and event.message.from_user:
                user = event.message.from_user
            elif event.callback_query and event.callback_query.from_user:
                user = event.callback_query.from_user

        if user:
            lang = user.language_code if user.language_code in ("uk", "en", "ru") else "en"
            await get_or_create_user(user.id, user.username or "", user.first_name, lang)

        return await handler(event, data)
