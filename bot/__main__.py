import asyncio
import logging

from aiogram import Bot
from environs import Env

from .application import create_dispatcher


def main() -> None:
    """Start the bot and poll Telegram for updates until stopped."""
    env = Env()
    # .env is optional and read from the working directory only, never from its parents.
    # Real environment variables take precedence over it.
    env.read_env(".env", recurse=False)

    logging.basicConfig(
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        level=logging.INFO,
    )

    bot = Bot(env.str("TELEGRAM_TOKEN"))
    # Polls only the update types the handlers use, and closes the bot session on exit
    asyncio.run(create_dispatcher().start_polling(bot))


if __name__ == "__main__":
    main()
