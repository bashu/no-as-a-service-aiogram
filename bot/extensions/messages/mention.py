import random

from aiogram import Bot
from aiogram.enums import MessageEntityType
from aiogram.filters import Filter
from aiogram.types import Message

from ...reasons import REASONS


class MentionsBot(Filter):
    """Match messages that @mention this bot in their text or caption, ignoring case."""

    async def __call__(self, message: Message, bot: Bot) -> bool:
        # A message has either text or a caption, so one of these pairs is always empty
        sources = (
            (message.text, message.entities),
            (message.caption, message.caption_entities),
        )
        mentions = {
            entity.extract_from(text).casefold()
            for text, entities in sources
            if text and entities
            for entity in entities
            if entity.type == MessageEntityType.MENTION
        }

        return bool(mentions) and f"@{(await bot.me()).username}".casefold() in mentions


async def mention_callback(message: Message) -> None:
    """If someone mentions your bot in a group, reply with a random reason to say no."""
    await message.reply(random.choice(REASONS))
