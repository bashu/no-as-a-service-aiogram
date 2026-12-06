import datetime
import re
import socket
from collections.abc import AsyncIterator, Awaitable, Callable
from typing import Any, Literal

import pytest
from aiogram import Bot, Dispatcher
from aiogram.enums import ChatType, MessageEntityType
from aiogram.methods import GetMe, TelegramMethod
from aiogram.types import (
    BotFullInfo,
    Chat,
    Message,
    MessageEntity,
    PhotoSize,
    Update,
    User,
)

from bot.application import create_dispatcher

BOT_INFO = BotFullInfo(
    id=123456,
    is_bot=True,
    first_name="No",
    username="no_telegram_bot",
    can_join_groups=True,
    can_read_all_group_messages=True,
    supports_guest_queries=False,
    supports_inline_queries=True,
    needs_inline_query_location=False,
    can_connect_to_business=False,
    has_main_web_app=False,
    has_topics_enabled=False,
    allows_users_to_create_topics=False,
    has_topic_sidebar=False,
    can_manage_bots=False,
    supports_join_request_queries=False,
)
GROUP = Chat(id=-1001, type=ChatType.SUPERGROUP, title="Team")
CHANNEL = Chat(id=-1002, type=ChatType.CHANNEL, title="News")
PERSON = User(id=1, first_name="Anya", is_bot=False)

# Telegram sends messages from anonymous admins and channels on behalf of these service accounts
SENDERS = {
    "person": (PERSON, None),
    "bot": (User(id=2, first_name="Other", is_bot=True, username="other_bot"), None),
    "anonymous_admin": (
        User(
            id=1087968824, first_name="Group", is_bot=True, username="GroupAnonymousBot"
        ),
        GROUP,
    ),
    "channel": (
        User(id=136817688, first_name="Channel", is_bot=True, username="Channel_Bot"),
        CHANNEL,
    ),
}

Sender = Literal["person", "bot", "anonymous_admin", "channel"]
ChatKind = Literal["group", "private"]


def refuse_connection(*args: object, **kwargs: object) -> None:
    raise RuntimeError("Tests must not reach the network")


@pytest.fixture(autouse=True)
def offline(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fail any test whose code tries to open a network connection."""
    monkeypatch.setattr(socket.socket, "connect", refuse_connection)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse_connection)
    monkeypatch.setattr(socket, "getaddrinfo", refuse_connection)


@pytest.fixture
def sent_requests(monkeypatch: pytest.MonkeyPatch) -> list[TelegramMethod[Any]]:
    """Bot API requests the bot would send, in order; getMe is answered locally."""
    requests = []

    async def record_request(
        bot: Bot, method: TelegramMethod[Any], request_timeout: int | None = None
    ) -> Any:
        if isinstance(method, GetMe):
            return BOT_INFO

        requests.append(method)

        # Handlers ignore what Telegram returns
        return None

    monkeypatch.setattr(Bot, "__call__", record_request)

    return requests


@pytest.fixture
async def bot(sent_requests: list[TelegramMethod[Any]]) -> AsyncIterator[Bot]:
    """The bot with its Bot API calls recorded in sent_requests."""
    bot = Bot("123456:fake-token-for-tests")

    yield bot

    await bot.session.close()


@pytest.fixture
def dispatcher() -> Dispatcher:
    """The dispatcher with every extension registered."""
    return create_dispatcher()


def find_entities(text: str) -> list[MessageEntity]:
    """Mark @mentions and a leading /command the way Telegram does."""
    entities = [
        MessageEntity(
            type=MessageEntityType.MENTION,
            offset=match.start(),
            length=match.end() - match.start(),
        )
        for match in re.finditer(r"@\w+", text)
    ]

    if command := re.match(r"/\w+(@\w+)?", text):
        entities.insert(
            0,
            MessageEntity(
                type=MessageEntityType.BOT_COMMAND, offset=0, length=command.end()
            ),
        )

    return entities


@pytest.fixture
def message_sender(bot: Bot, dispatcher: Dispatcher) -> Callable[..., Awaitable[None]]:
    """Callable that delivers a message to the bot, as text or as a photo caption."""

    async def send(
        text: str,
        *,
        chat: ChatKind = "group",
        in_caption: bool = False,
        sender: Sender = "person",
        edited: bool = False,
    ) -> None:
        from_user, sender_chat = SENDERS[sender]
        now = datetime.datetime.now(datetime.UTC)
        entities = find_entities(text)

        if in_caption:
            content = {
                "photo": [
                    PhotoSize(
                        file_id="file", file_unique_id="unique", width=1, height=1
                    )
                ],
                "caption": text,
                "caption_entities": entities,
            }

        else:
            content = {"text": text, "entities": entities}

        message = Message(
            message_id=1,
            date=now,
            chat=(
                GROUP
                if chat == "group"
                else Chat(id=from_user.id, type=ChatType.PRIVATE)
            ),
            from_user=from_user,
            sender_chat=sender_chat,
            # Unlike date, the Bot API gives edit_date as a bare Unix time
            edit_date=int(now.timestamp()) if edited else None,
            **content,
        )
        update = (
            Update(update_id=1, edited_message=message)
            if edited
            else Update(update_id=1, message=message)
        )

        await dispatcher.feed_update(bot, update)

    return send
