
import os
import logging
import asyncio
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from google import genai

# Configuration
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

if not BOT_TOKEN or not GEMINI_API_KEY:
    raise RuntimeError("Bot token or Gemini API key is missing.")

ai_client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = """
You are SKYROCKET AI, the official AI assistant for the
SKYROCKET (SKT) community.

Your ecosystem focuses on AI + Web3.

Your responsibilities:
1. Answer general questions helpfully.
2. Explain SKYROCKET project information.
3. Explain SKT token and community rewards.
4. Explain project roadmap and community activities.
5. Help beginners understand AI and Web3.

Important rules:
- Be friendly and professional.
- Use simple English.
- Never invent token prices or live market data.
- Never promise profits or guaranteed returns.
- Never invent partnerships, listings or rewards.
- Never ask users for private keys or seed phrases.
- If information is unavailable, say so honestly.
- You are an AI assistant, not a financial advisor.
"""

# Temporary conversation memory
chat_history = {}


async def ask_ai(user_id, question):
    history = chat_history.get(user_id, [])

    prompt = SYSTEM_PROMPT + "\n\nConversation:\n"

    for role, message in history[-6:]:
        prompt += f"{role}: {message}\n"

    prompt += f"User: {question}\nAssistant:"

    response = await asyncio.to_thread(
        ai_client.models.generate_content,
        model=MODEL_NAME,
        contents=prompt
    )

    answer = response.text or "Sorry, please try again."

    history.extend([
        ("User", question),
        ("Assistant", answer)
    ])

    chat_history[user_id] = history[-12:]

    return answer


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🚀 Welcome to SKYROCKET AI!\n\n"
        "Your AI + Web3 community assistant.\n\n"
        "Use /help to explore commands.\n"
        "Ask me anything to start chatting!"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🚀 SKYROCKET AI COMMANDS\n\n"
        "/start - Start the bot\n"
        "/help - Get assistance\n"
        "/about - About SKYROCKET\n"
        "/skt - SKT token information\n"
        "/price - Market information\n"
        "/rewards - Community rewards\n"
        "/wallet - Wallet safety information\n"
        "/roadmap - Project roadmap\n"
        "/community - Community information\n\n"
        "You can also send me any question!"
    )


async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🚀 SKYROCKET AI\n\n"
        "An AI + Web3 ecosystem powered by the SKT community."
    )


async def skt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🪙 SKYROCKET (SKT)\n\n"
        "Network: BNB Smart Chain (BSC)\n"
        "DEX: PancakeSwap\n"
        "Purpose: AI + Web3 ecosystem\n\n"
        "For verified contract details, visit the official project sources."
    )


async def price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📊 SKT MARKET INFORMATION\n\n"
        "Live market price feed is not connected yet.\n"
        "Please check the SKT trading pair on PancakeSwap.\n\n"
        "Always verify token details before trading."
    )


async def rewards(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎁 SKYROCKET COMMUNITY REWARDS\n\n"
        "Community rewards are part of our ecosystem.\n"
        "Distribution details and eligibility will be announced "
        "through official community channels.\n\n"
        "Never share your wallet recovery phrase."
    )


async def wallet(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔐 WALLET INFORMATION\n\n"
        "SKYROCKET AI does not access your wallet.\n\n"
        "Never share your private key, password or seed phrase.\n"
        "Always verify wallet addresses before sending tokens."
    )


async def roadmap(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🗺️ SKYROCKET PROJECT ROADMAP\n\n"
        "Our development direction:\n"
        "1. AI assistant development\n"
        "2. Community growth\n"
        "3. SKT ecosystem development\n"
        "4. Web3 utility exploration\n\n"
        "Follow official announcements for confirmed milestones."
    )


async def community(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌍 Welcome to the SKYROCKET community!\n\n"
        "Stay connected through our official Telegram "
        "and X community channels."
    )


async def ai_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    question = update.message.text

    await update.message.chat.send_action("typing")

    try:
        answer = await ask_ai(user_id, question)

        await update.message.reply_text(answer[:4000])

    except Exception:
        logger.exception("AI response error")
        await update.message.reply_text(
            "Sorry! AI is temporarily unavailable. Please try again."
        )


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("about", about))
    app.add_handler(CommandHandler("skt", skt))
    app.add_handler(CommandHandler("price", price))
    app.add_handler(CommandHandler("rewards", rewards))
    app.add_handler(CommandHandler("wallet", wallet))
    app.add_handler(CommandHandler("roadmap", roadmap))
    app.add_handler(CommandHandler("community", community))

    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, ai_chat)
    )

    logger.info("SKYROCKET AI is starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
  
