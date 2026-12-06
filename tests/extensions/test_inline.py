from typing import Any

import pytest
from aiogram import Bot, Dispatcher
from aiogram.methods import AnswerInlineQuery, TelegramMethod
from aiogram.types import InlineQuery, Update, User

from bot.reasons import REASONS


@pytest.mark.parametrize("query", ["", "can you cover my shift?"])
async def test_inline_query_offers_three_reasons_uncached(
    bot: Bot,
    dispatcher: Dispatcher,
    sent_requests: list[TelegramMethod[Any]],
    query: str,
) -> None:
    person = User(id=1, first_name="Anya", is_bot=False)
    inline_query = InlineQuery(id="1", from_user=person, query=query, offset="")

    await dispatcher.feed_update(bot, Update(update_id=1, inline_query=inline_query))

    [answer] = sent_requests
    assert isinstance(answer, AnswerInlineQuery)
    assert answer.cache_time == 0
    titles = [result.title for result in answer.results]
    assert len(set(titles)) == 3
    assert set(titles) <= set(REASONS)
    assert titles == [
        result.input_message_content.message_text for result in answer.results
    ]
