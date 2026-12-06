import random

from aiogram.types import Message

from ...reasons import REASONS


async def no_callback(message: Message) -> None:
    """The /no command: replies with a random reason to say no."""
    await message.reply(random.choice(REASONS))
