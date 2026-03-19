import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.redis import RedisStorage

from app.core.env_data import BOT_TOKEN, REDIS_URI

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
storage = RedisStorage.from_url(REDIS_URI, state_ttl=3600 * 6, data_ttl=3600 * 6)
dp = Dispatcher(storage=storage)
