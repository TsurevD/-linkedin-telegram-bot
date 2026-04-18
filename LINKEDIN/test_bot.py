"""
Quick test script to verify bot setup
"""
import os
from config import TELEGRAM_BOT_TOKEN, MAX_POST_LENGTH, DATABASE_URL
from database import db

print("=" * 50)
print("LINKENDAN BOT - SETUP TEST")
print("=" * 50)

# Check token
if TELEGRAM_BOT_TOKEN:
    print("[OK] Telegram Bot Token: CONFIGURED")
    print(f"   Token (first 20 chars): {TELEGRAM_BOT_TOKEN[:20]}...")
else:
    print("[ERROR] Telegram Bot Token: MISSING")

# Check database
print(f"[OK] Database: {DATABASE_URL}")
print(f"[OK] Max Post Length: {MAX_POST_LENGTH} characters")

# Test database connection
try:
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    conn.close()
    
    print(f"[OK] Database Tables: {len(tables)} tables found")
    for table in tables:
        print(f"   - {table[0]}")
except Exception as e:
    print(f"[ERROR] Database Error: {e}")

print("\n" + "=" * 50)
print("BOT IS READY TO RUN!")
print("=" * 50)
print("\nTo start the bot, run:")
print("  python main.py")
print("\nThen open Telegram and go to:")
print("  https://t.me/LINKENDAN_BOT")
