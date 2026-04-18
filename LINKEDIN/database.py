import sqlite3
from datetime import datetime
from config import DATABASE_URL
from logger import logger

class Database:
    def __init__(self):
        self.db_path = DATABASE_URL.replace('sqlite:///', '')
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                telegram_id INTEGER UNIQUE,
                created_at TIMESTAMP
            )
        ''')
        
        # Posts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                post_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                content TEXT,
                created_at TIMESTAMP,
                scheduled_at TIMESTAMP,
                posted_at TIMESTAMP,
                status TEXT,
                linkedin_post_id TEXT,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # LinkedIn Credentials table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS linkedin_credentials (
                cred_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE,
                email TEXT,
                access_token TEXT,
                created_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("Database initialized successfully")
    
    def add_user(self, telegram_id):
        """Add new user"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO users (telegram_id, created_at) VALUES (?, ?)',
                (telegram_id, datetime.now())
            )
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            logger.info(f"User added: {telegram_id}")
            return user_id
        except sqlite3.IntegrityError:
            logger.info(f"User already exists: {telegram_id}")
            return self.get_user_id(telegram_id)
    
    def get_user_id(self, telegram_id):
        """Get user_id by telegram_id"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT user_id FROM users WHERE telegram_id = ?', (telegram_id,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    
    def save_linkedin_credentials(self, user_id, email, access_token):
        """Save LinkedIn credentials"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO linkedin_credentials 
            (user_id, email, access_token, created_at)
            VALUES (?, ?, ?, ?)
        ''', (user_id, email, access_token, datetime.now()))
        conn.commit()
        conn.close()
        logger.info(f"LinkedIn credentials saved for user: {user_id}")
    
    def get_linkedin_credentials(self, user_id):
        """Get LinkedIn credentials"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'SELECT email, access_token FROM linkedin_credentials WHERE user_id = ?',
            (user_id,)
        )
        result = cursor.fetchone()
        conn.close()
        return result if result else None
    
    def save_post(self, user_id, content, scheduled_at=None):
        """Save post to database"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO posts 
            (user_id, content, created_at, scheduled_at, status)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, content, datetime.now(), scheduled_at, 'draft'))
        conn.commit()
        post_id = cursor.lastrowid
        conn.close()
        logger.info(f"Post saved: {post_id}")
        return post_id
    
    def get_user_posts(self, user_id, status='all'):
        """Get user's posts"""
        conn = self.get_connection()
        cursor = conn.cursor()
        if status == 'all':
            cursor.execute('SELECT * FROM posts WHERE user_id = ? ORDER BY created_at DESC', (user_id,))
        else:
            cursor.execute('SELECT * FROM posts WHERE user_id = ? AND status = ? ORDER BY created_at DESC', (user_id, status))
        posts = cursor.fetchall()
        conn.close()
        return posts
    
    def update_post_status(self, post_id, status):
        """Update post status"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE posts SET status = ? WHERE post_id = ?', (status, post_id))
        conn.commit()
        conn.close()
        logger.info(f"Post {post_id} status updated to: {status}")
    
    def get_scheduled_posts(self):
        """Get all scheduled posts ready to post"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT post_id, user_id, content, scheduled_at 
            FROM posts 
            WHERE status = 'scheduled' AND scheduled_at <= ?
            ORDER BY scheduled_at ASC
        ''', (datetime.now(),))
        posts = cursor.fetchall()
        conn.close()
        return posts

db = Database()
