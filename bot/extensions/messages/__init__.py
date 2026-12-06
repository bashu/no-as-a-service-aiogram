from aiogram import Dispatcher, F, Router
from aiogram.enums import ChatType

from ...filters import StartsWithCommand
from .direct_message import direct_message_callback
from .mention import MentionsBot, mention_callback


def register(dispatcher: Dispatcher) -> None:
    # A router can belong to one dispatcher only, so each call builds a new one
    router = Router(name=__name__)

    # Commands belong to extensions/commands; unknown ones get no reply
    router.message.filter(~StartsWithCommand())
    router.message.register(direct_message_callback, F.chat.type == ChatType.PRIVATE)
    router.message.register(
        mention_callback,
        F.chat.type.in_({ChatType.GROUP, ChatType.SUPERGROUP}),
        MentionsBot(),
    )
    dispatcher.include_router(router)
