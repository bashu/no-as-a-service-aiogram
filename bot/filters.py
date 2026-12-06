from aiogram import F
from aiogram.enums import MessageEntityType
from aiogram.filters import Filter
from aiogram.types import Message

# Telegram sends messages from anonymous admins and channels on behalf of service
# accounts marked as bots, so this also skips them
HUMAN = F.from_user & ~F.from_user.is_bot


class StartsWithCommand(Filter):
    """Match messages whose text starts with a /command, the way Telegram marks it."""

    async def __call__(self, message: Message) -> bool:
        entities = message.entities

        return (
            bool(entities)
            and entities[0].type == MessageEntityType.BOT_COMMAND
            and entities[0].offset == 0
        )
