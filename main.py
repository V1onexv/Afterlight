
import os
import logging
from datetime import datetime, timezone

from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

from core import AfterlightCore
from groq_provider import GroqProvider


# ==========================================
# AFTERLIGHT CONFIGURATION
# ==========================================

BOT_TOKEN = os.getenv("BOT_TOKEN") or os.getenv("Api")

BOT_NAME = "AFTERLIGHT"
VERSION = "2.0.0"

GREETING = (
    "Systems online.\n"
    "Intelligence core initialized.\n"
    "How may I assist you, sir?"
)


# ==========================================
# LOGGING
# ==========================================

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO
)

logger = logging.getLogger("AFTERLIGHT")


# ==========================================
# START
# ==========================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    message = update.effective_message
    user = update.effective_user

    if not message:
        return

    username = user.first_name if user else "User"

    await message.reply_text(
        f"{GREETING}\n\n"
        f"Welcome to {BOT_NAME}, {username}."
    )


# ==========================================
# HELP
# ==========================================

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    message = update.effective_message

    if not message:
        return

    await message.reply_text(
        "AFTERLIGHT | COMMAND CENTER\n\n"
        "/start - Initialize system\n"
        "/help - Show commands\n"
        "/status - System status\n"
        "/time - Current UTC time\n"
        "/about - About AFTERLIGHT\n\n"
        "Send me any message to communicate."
    )


# ==========================================
# STATUS
# ==========================================

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):

    message = update.effective_message

    if not message:
        return

    await message.reply_text(
        "AFTERLIGHT SYSTEM STATUS\n\n"
        "Core: ONLINE\n"
        "Telegram: CONNECTED\n"
        "AI Engine: GROQ CONNECTED\n"
        "Memory: TEMPORARY SESSION MEMORY\n"
        "Voice Engine: NOT CONNECTED\n"
        f"Version: {VERSION}"
    )


# ==========================================
# TIME
# ==========================================

async def time_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    message = update.effective_message

    if not message:
        return

    now = datetime.now(timezone.utc)

    await message.reply_text(
        "SYSTEM CLOCK\n\n"
        + now.strftime("%Y-%m-%d | %H:%M:%S UTC")
    )


# ==========================================
# ABOUT
# ==========================================

async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):

    message = update.effective_message

    if not message:
        return

    await message.reply_text(
        "AFTERLIGHT\n"
        "Personal AI Assistant\n\n"
        "Powered by Groq AI.\n"
        "Designed for intelligent conversation, "
        "memory, voice and automation.\n\n"
        f"Core Version: {VERSION}"
    )


# ==========================================
# AI MESSAGE ENGINE
# ==========================================

async def message_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    message = update.effective_message
    user = update.effective_user

    if not message or not message.text or not user:
        return

    user_text = message.text.strip()

    if not user_text:
        return

    await context.bot.send_chat_action(
        chat_id=message.chat_id,
        action=ChatAction.TYPING
    )

    ai = context.application.bot_data["afterlight_core"]

    try:
        response = await ai.ask(
            user_id=str(user.id),
            message=user_text
        )

        if not response:
            response = "I couldn't generate a response, sir."

        await message.reply_text(response)

    except Exception:
        logger.exception("AI message processing failed")

        await message.reply_text(
            "I'm experiencing a connection issue with my AI engine, sir."
        )


# ==========================================
# ERROR HANDLER
# ==========================================

async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE
):

    logger.error(
        "Exception while handling update:",
        exc_info=context.error
    )


# ==========================================
# MAIN SYSTEM
# ==========================================

def main():

    if not BOT_TOKEN:
        raise RuntimeError(
            "BOT_TOKEN missing. Check GitHub Secrets."
        )

    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError(
            "GROQ_API_KEY missing. Check Codespaces Secrets."
        )

    app = Application.builder().token(BOT_TOKEN).build()

    # Initialize AI engine
    provider = GroqProvider()
    app.bot_data["afterlight_core"] = AfterlightCore(provider)

    # Register commands
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("time", time_command))
    app.add_handler(CommandHandler("about", about))

    # Register AI message handler
    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            message_handler
        )
    )

    app.add_error_handler(error_handler)

    logger.info("AFTERLIGHT %s INITIALIZING", VERSION)
    logger.info("Groq AI Engine initialized")
    logger.info("Telegram connection starting...")

    app.run_polling()


if __name__ == "__main__":
    main()
