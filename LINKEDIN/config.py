import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Configuration
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

# Google Gemini AI Configuration
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

# Database
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///linkedin_posts.db')

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# Bot Settings
MAX_POST_LENGTH = 3000
MIN_POST_LENGTH = 5
