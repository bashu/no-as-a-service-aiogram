import random

from aiogram.types import Message

from ...reasons import REASONS


async def direct_message_callback(message: Message) -> None:
    """If someone DMs your bot, reply with a random reason to say no."""
    await message.reply(random.choice(REASONS))
