import logging
import os
import sys

from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.error import TelegramError
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)


START_GENERATION = "start_generation"
SUPPORT_LANGUAGE = "support_language"


logger = logging.getLogger(__name__)


def load_config() -> tuple[str, int]:
    load_dotenv()

    bot_token = os.getenv("BOT_TOKEN")
    channel_id_raw = os.getenv("CHANNEL_ID")

    if not bot_token:
        raise RuntimeError("Missing BOT_TOKEN. Add it to your .env file.")

    if not channel_id_raw:
        raise RuntimeError("Missing CHANNEL_ID. Add it to your .env file.")

    try:
        channel_id = int(channel_id_raw)
    except ValueError as exc:
        raise RuntimeError(
            "Invalid CHANNEL_ID. Use the numeric channel ID, for example -1001234567890."
        ) from exc

    return bot_token, channel_id


def start_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🎬 Start generation", callback_data=START_GENERATION)],
            [
                InlineKeyboardButton(
                    "🛟 Support & Language 🇬🇧", callback_data=SUPPORT_LANGUAGE
                )
            ],
        ]
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return

    await update.message.reply_text(
        "📸 Start generation",
        reply_markup=start_keyboard(),
    )


async def handle_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if not query:
        return

    await query.answer()

    if query.data == START_GENERATION:
        await query.edit_message_text("📸 Send your image")
        context.user_data["awaiting_photo"] = True
        return

    if query.data == SUPPORT_LANGUAGE:
        await query.edit_message_text("🛟 Support & Language 🇬🇧")


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.effective_user:
        return

    if not context.user_data.get("awaiting_photo"):
        return

    user = update.effective_user
    username_or_id = f"@{user.username}" if user.username else str(user.id)
    caption = f"New photo received\nUsername: {username_or_id}"
    channel_id = context.application.bot_data["channel_id"]

    try:
        await update.message.copy(chat_id=channel_id, caption=caption)
    except TelegramError as exc:
        logger.warning("Failed to copy photo to configured channel: %s", exc)
        await update.message.reply_text("❌ Something went wrong. Please try again.")
        return

    context.user_data["awaiting_photo"] = False
    await update.message.reply_text("✅ Done")


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.exception("Unhandled bot error.", exc_info=context.error)


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("telegram").setLevel(logging.WARNING)

    try:
        bot_token, channel_id = load_config()
    except RuntimeError as exc:
        logger.error("Startup error: %s", exc)
        sys.exit(1)

    application = Application.builder().token(bot_token).build()
    application.bot_data["channel_id"] = channel_id

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(handle_button))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    application.add_error_handler(error_handler)

    logger.info("Bot started with polling.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
