import asyncio
import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    filters,
    ContextTypes
)

from config import TELEGRAM_BOT_TOKEN, MAX_POST_LENGTH
from logger import logger
from database import db
from gemini_ai import ai

# Setup logging
logging.basicConfig(level=logging.INFO)

# Conversation states
TOPIC_INPUT, POST_CONTENT = range(2)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Send a message when /start is issued."""
    user = update.effective_user
    telegram_id = user.id
    
    try:
        user_id = db.add_user(telegram_id)
        logger.info(f"User started: {telegram_id}")
    except Exception as e:
        logger.error(f"Error adding user: {e}")
    
    text = "Welcome to LinkedIn Posts Bot with AI!\n\nChoose what you want to do:"
    
    keyboard = [
        [
            InlineKeyboardButton("AI Generate", callback_data='ai_gen'),
            InlineKeyboardButton("Write Manual", callback_data='manual')
        ],
        [
            InlineKeyboardButton("View Posts", callback_data='view'),
            InlineKeyboardButton("Help", callback_data='help_btn')
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup)
    return TOPIC_INPUT

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle button presses."""
    query = update.callback_query
    await query.answer()
    
    user_id = db.get_user_id(query.from_user.id)
    
    if query.data == 'ai_gen':
        await query.edit_message_text(
            text="Tell me a topic for your LinkedIn post:\n\n"
                 "Examples: Python tips, Remote work, Marketing trends"
        )
        context.user_data['mode'] = 'ai_generate'
        return TOPIC_INPUT
    
    elif query.data == 'manual':
        await query.edit_message_text(
            text="Type your LinkedIn post content (max 3000 chars):"
        )
        context.user_data['mode'] = 'manual'
        return POST_CONTENT
    
    elif query.data == 'view':
        posts = db.get_user_posts(user_id)
        if not posts:
            await query.edit_message_text("You have no posts yet.")
        else:
            msg = "Your Posts:\n\n"
            for p in posts[-5:]:
                if p[6] != 'deleted':
                    content = p[2][:40] + "..." if len(p[2]) > 40 else p[2]
                    msg += f"#{p[0]}: {content}\n"
            await query.edit_message_text(msg)
        return TOPIC_INPUT
    
    elif query.data == 'help_btn':
        await query.edit_message_text(
            text="How to use:\n\n"
                 "1. AI Generate: AI creates a professional post\n"
                 "2. Manual: You write the post\n"
                 "3. Improve: AI improves your draft\n"
                 "4. Copy & Paste to LinkedIn\n\n"
                 "Max 3000 characters per post."
        )
        return TOPIC_INPUT
    
    elif query.data == 'improve':
        content = context.user_data.get('current_content')
        if content:
            await query.edit_message_text("AI is improving...")
            success, improved = ai.improve_post(content)
            if success:
                context.user_data['current_content'] = improved
                keyboard = [
                    [InlineKeyboardButton("Copy", callback_data='copy'),
                     InlineKeyboardButton("Save", callback_data='save')]
                ]
                await query.edit_message_text(
                    f"Improved Post:\n\n{improved}",
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
            else:
                await query.edit_message_text(f"Error: {improved}")
        return POST_CONTENT
    
    elif query.data == 'copy':
        content = context.user_data.get('current_content')
        await query.answer("Post copied! Paste in LinkedIn", show_alert=True)
        await query.edit_message_text(f"Ready to post:\n\n{content}")
        return POST_CONTENT
    
    elif query.data == 'save':
        content = context.user_data.get('current_content')
        post_id = db.save_post(user_id, content)
        db.update_post_status(post_id, 'saved')
        await query.edit_message_text(f"Post #{post_id} saved!")
        return TOPIC_INPUT
    
    return TOPIC_INPUT

async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle text messages."""
    text = update.message.text.strip()
    user_id = db.get_user_id(update.effective_user.id)
    mode = context.user_data.get('mode', 'ai_generate')
    
    if mode == 'ai_generate':
        # Generate post from topic
        msg = await update.message.reply_text("AI is generating... please wait...")
        
        success, post = ai.generate_linkedin_post(text)
        
        if not success:
            await msg.delete()
            await update.message.reply_text(f"Error: {post}")
            return TOPIC_INPUT
        
        # Save post
        post_id = db.save_post(user_id, post)
        context.user_data['current_content'] = post
        context.user_data['current_post_id'] = post_id
        
        char_count = len(post)
        keyboard = [
            [InlineKeyboardButton("Improve", callback_data='improve'),
             InlineKeyboardButton("Copy", callback_data='copy')],
            [InlineKeyboardButton("Save", callback_data='save'),
             InlineKeyboardButton("Back", callback_data='ai_gen')]
        ]
        
        await msg.delete()
        await update.message.reply_text(
            f"Generated Post ({char_count} chars):\n\n{post}",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        
    elif mode == 'manual':
        # Manual post
        if len(text) > MAX_POST_LENGTH:
            await update.message.reply_text(
                f"Too long! Max {MAX_POST_LENGTH} chars, you have {len(text)}"
            )
            return POST_CONTENT
        
        if len(text) < 5:
            await update.message.reply_text("Too short! Minimum 5 characters.")
            return POST_CONTENT
        
        post_id = db.save_post(user_id, text)
        context.user_data['current_content'] = text
        context.user_data['current_post_id'] = post_id
        
        keyboard = [
            [InlineKeyboardButton("Improve", callback_data='improve'),
             InlineKeyboardButton("Copy", callback_data='copy')],
            [InlineKeyboardButton("Save", callback_data='save'),
             InlineKeyboardButton("Back", callback_data='manual')]
        ]
        
        await update.message.reply_text(
            f"Your Post ({len(text)} chars):\n\n{text}",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    return POST_CONTENT

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when /help is issued."""
    await update.message.reply_text("Use /start to see the menu")

async def main() -> None:
    """Start the bot."""
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Conversation handler
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            TOPIC_INPUT: [
                CallbackQueryHandler(button_handler),
                MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler)
            ],
            POST_CONTENT: [
                CallbackQueryHandler(button_handler),
                MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler)
            ]
        },
        fallbacks=[CommandHandler("start", start)]
    )
    
    application.add_handler(conv_handler)
    application.add_handler(CommandHandler("help", help_command))
    
    logger.info("Bot started!")
    
    await application.run_polling()

if __name__ == '__main__':
    asyncio.run(main())
