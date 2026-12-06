from aiogram import Dispatcher

from .extensions import register_extensions
from .filters import HUMAN


def create_dispatcher() -> Dispatcher:
    """Build the dispatcher with every extension registered, ready to poll with a bot.

    Building makes no requests to Telegram.
    """
    dispatcher = Dispatcher()

    # Applies to message handlers of every extension, commands included
    dispatcher.message.filter(HUMAN)

    register_extensions(dispatcher)

    return dispatcher
