from collections.abc import Awaitable, Callable
from typing import Any

import pytest
from aiogram.methods import SendMessage, TelegramMethod

from bot.reasons import REASONS

SendMessageToBot = Callable[..., Awaitable[None]]


@pytest.mark.parametrize("text", ["/no", "/NO", "/no@no_telegram_bot"])
@pytest.mark.parametrize("chat", ["group", "private"])
async def test_no_gets_reply_with_reason(
    message_sender: SendMessageToBot,
    sent_requests: list[TelegramMethod[Any]],
    text: str,
    chat: str,
) -> None:
    await message_sender(text, chat=chat)

    [reply] = sent_requests
    assert isinstance(reply, SendMessage)
    assert reply.text in REASONS


async def test_no_for_another_bot_gets_no_reply(
    message_sender: SendMessageToBot, sent_requests: list[TelegramMethod[Any]]
) -> None:
    await message_sender("/no@other_bot")

    assert not sent_requests


@pytest.mark.parametrize("text", ["/no", "/start"])
@pytest.mark.parametrize("sender", ["bot", "anonymous_admin", "channel"])
async def test_command_from_non_person_gets_no_reply(
    message_sender: SendMessageToBot,
    sent_requests: list[TelegramMethod[Any]],
    text: str,
    sender: str,
) -> None:
    await message_sender(text, sender=sender)

    assert not sent_requests


async def test_start_explains_how_to_use_bot(
    message_sender: SendMessageToBot, sent_requests: list[TelegramMethod[Any]]
) -> None:
    await message_sender("/start", chat="private")

    [reply] = sent_requests
    assert isinstance(reply, SendMessage)
    assert "@no_telegram_bot" in reply.text
