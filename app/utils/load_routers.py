import glob
import importlib
import logging
import os

from aiogram import Router

logger = logging.getLogger(__name__)


def load_routers() -> Router:
    root = Router()
    handlers_dir = os.path.join(os.path.dirname(__file__), "..", "bot")

    handler_files = glob.glob(os.path.join(handlers_dir, "**", "handlers.py"), recursive=True)

    for handler_path in handler_files:
        relative = os.path.relpath(handler_path, os.path.join(handlers_dir, ".."))
        module_name = f"app.{relative.replace(os.sep, '.')[:-3]}"

        try:
            module = importlib.import_module(module_name)
            if hasattr(module, "router"):
                root.include_router(module.router)
                logger.info("Loaded router: %s", module_name)
            else:
                logger.warning("No router in %s", module_name)
        except Exception as e:
            logger.error("Failed to load %s: %s", module_name, e)

    return root
