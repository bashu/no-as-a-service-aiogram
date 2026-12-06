from collections.abc import Awaitable, Callable
from typing import Any

import pytest
from aiogram.methods import SendMessage, TelegramMethod

from bot.reasons import REASONS

SendMessageToBot = Callable[..., Awaitable[None]]

MENTIONS_OF_BOT = [
    pytest.param("@no_telegram_bot can you cover my shift?", id="mention"),
    pytest.param("@No_Telegram_Bot can you cover my shift?", id="different-case"),
    pytest.param("@no_telegram_bot @no_telegram_bot please?", id="mentioned-twice"),
    pytest.param(
        "@someone_else and @no_telegram_bot, any ideas?", id="with-another-account"
    ),
]

# Mentions work the same in message text and in a media caption
in_text_or_caption = pytest.mark.parametrize(
    "in_caption",
    [pytest.param(False, id="text"), pytest.param(True, id="caption")],
)


@in_text_or_caption
@pytest.mark.parametrize("text", MENTIONS_OF_BOT)
async def test_mention_of_bot_gets_one_reply(
    message_sender: SendMessageToBot,
    sent_requests: list[TelegramMethod[Any]],
    text: str,
    in_caption: bool,
) -> None:
    await message_sender(text, in_caption=in_caption)

    assert [type(request) for request in sent_requests] == [SendMessage]


@in_text_or_caption
async def test_mention_of_another_account_gets_no_reply(
    message_sender: SendMessageToBot,
    sent_requests: list[TelegramMethod[Any]],
    in_caption: bool,
) -> None:
    await message_sender("@someone_else can you help?", in_caption=in_caption)

    assert not sent_requests


@in_text_or_caption
@pytest.mark.parametrize("sender", ["bot", "anonymous_admin", "channel"])
async def test_mention_from_non_person_gets_no_reply(
    message_sender: SendMessageToBot,
    sent_requests: list[TelegramMethod[Any]],
    sender: str,
    in_caption: bool,
) -> None:
    await message_sender(
        "@no_telegram_bot can you cover my shift?", sender=sender, in_caption=in_caption
    )

    assert not sent_requests


@in_text_or_caption
async def test_mention_added_by_editing_gets_no_reply(
    message_sender: SendMessageToBot,
    sent_requests: list[TelegramMethod[Any]],
    in_caption: bool,
) -> None:
    await message_sender(
        "@no_telegram_bot can you cover my shift?", edited=True, in_caption=in_caption
    )

    assert not sent_requests


async def test_command_mentioning_bot_gets_one_reply(
    message_sender: SendMessageToBot, sent_requests: list[TelegramMethod[Any]]
) -> None:
    await message_sender("/no @no_telegram_bot")

    assert [type(request) for request in sent_requests] == [SendMessage]


@in_text_or_caption
async def test_direct_message_gets_reply_with_reason(
    message_sender: SendMessageToBot,
    sent_requests: list[TelegramMethod[Any]],
    in_caption: bool,
) -> None:
    await message_sender(
        "can you cover my shift?", chat="private", in_caption=in_caption
    )

    [reply] = sent_requests
    assert reply.chat_id == 1
    assert reply.reply_parameters.message_id == 1
    assert reply.text in REASONS


@pytest.mark.parametrize(
    ("text", "sender"),
    [
        pytest.param("/unknown", "person", id="unknown-command"),
        pytest.param("can you cover my shift?", "bot", id="from-bot"),
    ],
)
async def test_direct_message_gets_no_reply(
    message_sender: SendMessageToBot,
    sent_requests: list[TelegramMethod[Any]],
    text: str,
    sender: str,
) -> None:
    await message_sender(text, chat="private", sender=sender)

    assert not sent_requests
