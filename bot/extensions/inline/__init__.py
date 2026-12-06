from aiogram import Dispatcher, Router

from .no import no_callback


def register(dispatcher: Dispatcher) -> None:
    # A router can belong to one dispatcher only, so each call builds a new one
    router = Router(name=__name__)
    router.inline_query.register(no_callback)
    dispatcher.include_router(router)
