import random

from aiogram.types import InlineQuery, InlineQueryResultArticle, InputTextMessageContent

from ...reasons import REASONS

# How many reasons to offer above the keyboard
CHOICES = 3


async def no_callback(inline_query: InlineQuery) -> None:
    """Typing @bot in any chat: offers a few random reasons to send from there."""
    indexes = random.sample(range(len(REASONS)), CHOICES)
    await inline_query.answer(
        [
            InlineQueryResultArticle(
                id=f"{index}",
                title=REASONS[index],
                input_message_content=InputTextMessageContent(
                    message_text=REASONS[index]
                ),
            )
            for index in indexes
        ],
        # Telegram caches answers for 5 minutes by default; ask for new reasons every time
        cache_time=0,
    )
