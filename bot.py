#!/usr/bin/env python3
"""
Simple LinkedIn Telegram Bot - Debug Version
"""
import logging
import sys
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes
)

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.DEBUG
)
logger = logging.getLogger(__name__)

TOKEN = "8719570769:AAFv2bTeJHJeRHllQlQrZOxeS92VKWIAv30"

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    try:
        logger.info(f"START command from user {update.effective_user.id}")
        await update.message.reply_text(
            "Hi! I'm LinkedIn Posts Bot!\n\n"
            "Send me any topic and I'll create a LinkedIn post for you.\n\n"
            "Examples:\n"
            "- Python programming\n"
            "- Remote work\n"
            "- Digital marketing"
        )
    except Exception as e:
        logger.error(f"Error in start_command: {e}")

async def text_message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages"""
    try:
        text = update.message.text
        logger.info(f"Text message received: '{text}' from user {update.effective_user.id}")
        
        # Create LinkedIn post
        post = f"""{text} 🚀

In today's digital world, {text.lower()} is crucial for success. Here are key points:

• Point 1: Stay informed about latest developments
• Point 2: Apply best practices daily
• Point 3: Share your insights with others
• Point 4: Never stop learning

What's your experience with {text.lower()}? Share in comments!

#LinkedIn #Professional #{text.split()[0].title()}

---
Copy and paste this on LinkedIn!"""
        
        logger.info(f"Sending response to user {update.effective_user.id}")
        await update.message.reply_text(post)
        logger.info("Message sent successfully")
        
    except Exception as e:
        logger.error(f"Error in text_message_handler: {e}", exc_info=True)
        try:
            await update.message.reply_text("Sorry, there was an error. Try again.")
        except:
            pass

def main():
    logger.info("=" * 50)
    logger.info("Starting LinkedIn Telegram Bot")
    logger.info("=" * 50)
    
    # Create application
    app = Application.builder().token(TOKEN).build()
    logger.info("Application created")
    
    # Add handlers - order matters!
    app.add_handler(CommandHandler("start", start_command))
    logger.info("Start handler added")
    
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_message_handler))
    logger.info("Text message handler added")
    
    logger.info("All handlers configured")
    logger.info("Starting polling...")
    
    app.run_polling()

if __name__ == '__main__':
    if sys.platform == 'win32':
        import asyncio
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        logger.info("Windows event loop policy set")
    
    main()
