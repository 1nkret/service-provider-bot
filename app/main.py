import asyncio
import logging

from app.core.config import bot, dp
from app.db.mongo import ensure_indexes
from app.utils.load_routers import load_routers
from app.utils.middlewares import LocaleMiddleware, RegisterMiddleware

logger = logging.getLogger(__name__)


async def main():
    dp.update.outer_middleware(RegisterMiddleware())
    dp.update.outer_middleware(LocaleMiddleware())
    dp.include_router(load_routers())

    await ensure_indexes()

    logger.info("Bot starting...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
