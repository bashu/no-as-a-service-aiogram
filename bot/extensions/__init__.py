import importlib
import pkgutil

from aiogram import Dispatcher


def register_extensions(dispatcher: Dispatcher) -> None:
    """Import every subpackage of bot/extensions and call its register(dispatcher)."""
    for module in pkgutil.iter_modules(__path__, f"{__name__}."):
        if module.ispkg:
            importlib.import_module(module.name).register(dispatcher)
