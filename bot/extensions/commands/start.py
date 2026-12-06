from aiogram import Bot
from aiogram.types import Message


async def start_callback(message: Message, bot: Bot) -> None:
    """The /start command: tells new users what the bot does."""
    username = (await bot.me()).username
    await message.reply(
        "Hi! I give you a reason to say no.\n\n"
        "Send me anything, or use /no, and I'll reply with a random, creative way "
        f"to say no. In groups, mention me as @{username}.\n\n"
        f"In any other chat, type @{username} and pick a reason to send."
    )
