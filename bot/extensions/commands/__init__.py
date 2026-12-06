from aiogram import Dispatcher, Router
from aiogram.filters import Command

from .no import no_callback
from .start import start_callback


def register(dispatcher: Dispatcher) -> None:
    # A router can belong to one dispatcher only, so each call builds a new one
    router = Router(name=__name__)
    router.message.register(no_callback, Command("no", ignore_case=True))
    router.message.register(start_callback, Command("start", ignore_case=True))
    dispatcher.include_router(router)
