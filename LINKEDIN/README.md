# LinkedIn Automation Bot for Telegram

A powerful Telegram bot that allows you to manage and automate your LinkedIn posts directly from Telegram.

## Features

✅ **Direct Posting** - Post to LinkedIn instantly from Telegram
✅ **Schedule Posts** - Schedule posts for optimal times
✅ **Draft Management** - Save posts as drafts before publishing
✅ **Profile Integration** - Connect your LinkedIn account easily
✅ **Content Templates** - Pre-built templates for different post types
✅ **Error Handling** - Robust error handling with logging

## Setup

### Prerequisites

- Python 3.8+
- Telegram Bot Token (from BotFather)
- LinkedIn Access Token

### Installation

1. **Clone/Setup the project**
```bash
cd LINKEDIN
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Create .env file**
```bash
cp .env.example .env
```

4. **Fill in your credentials in .env**
```
TELEGRAM_BOT_TOKEN=your_bot_token
LINKEDIN_ACCESS_TOKEN=your_access_token
```

### Getting Your Tokens

#### Telegram Bot Token
1. Open Telegram and find @BotFather
2. Use `/newbot` to create a new bot
3. Copy the token provided

#### LinkedIn Access Token
1. Go to https://www.linkedin.com/developers/apps
2. Create a new app or select existing
3. Go to Auth tab
4. Generate an access token with 'w_member_social' scope

## Usage

### Starting the Bot
```bash
python main.py
```

### Commands

- `/start` - Initialize the bot and see menu
- `/post` - Create a new post
- `/schedule` - Schedule a post for later
- `/drafted` - View all draft posts
- `/scheduled` - View scheduled posts
- `/myprofile` - Show LinkedIn profile
- `/auth` - Authenticate with LinkedIn
- `/help` - Get help

### Workflow

1. **Create Post**
   - Use `/post` or click "📝 Create Post"
   - Type your content
   - Review and choose to post now or schedule

2. **Schedule Post**
   - Use `/schedule` or click "⏰ Schedule Post"
   - Type your content
   - Enter when to post (e.g., "tomorrow 10:00" or "2026-04-20 14:30")

3. **Manage Content**
   - View drafts and scheduled posts
   - Edit or delete as needed

## Project Structure

```
LINKEDIN/
├── main.py              # Main bot application
├── config.py            # Configuration settings
├── database.py          # Database management
├── linkedin_api.py      # LinkedIn API integration
├── content_manager.py   # Content management utilities
├── logger.py            # Logging setup
├── requirements.txt     # Python dependencies
└── .env.example         # Environment variables template
```

## File Descriptions

### main.py
The main bot application with all Telegram handlers and commands.

**Key Classes:**
- `LinkedInTelegramBot` - Main bot class

**Key Methods:**
- `start()` - Start command
- `post_now()` - Post immediately to LinkedIn
- `start_schedule_post()` - Start scheduling flow
- `auth_linkedin()` - LinkedIn authentication

### config.py
Centralized configuration for the bot.

**Settings:**
- Telegram bot token
- LinkedIn credentials
- Database URL
- Post length limits

### database.py
SQLite database management.

**Tables:**
- `users` - Store user info
- `posts` - Store post data
- `linkedin_credentials` - Store auth tokens

**Key Methods:**
- `save_post()` - Save new post
- `get_user_posts()` - Retrieve user posts
- `update_post_status()` - Update post status
- `get_scheduled_posts()` - Get posts to publish

### linkedin_api.py
LinkedIn API wrapper.

**Key Methods:**
- `post_content()` - Post to LinkedIn
- `get_profile()` - Get user profile
- `validate_token()` - Check token validity

### content_manager.py
Content management utilities.

**Key Methods:**
- `schedule_post()` - Schedule a post
- `parse_schedule_time()` - Parse time strings
- `add_hashtags()` - Add hashtags to content
- `get_content_templates()` - Get post templates
- `validate_content()` - Validate post content

### logger.py
Logging configuration.

Logs are saved to `logs/bot.log`

## Database Schema

### users table
```sql
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY,
    telegram_id INTEGER UNIQUE,
    created_at TIMESTAMP
);
```

### posts table
```sql
CREATE TABLE posts (
    post_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    content TEXT,
    created_at TIMESTAMP,
    scheduled_at TIMESTAMP,
    posted_at TIMESTAMP,
    status TEXT,
    linkedin_post_id TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
```

### linkedin_credentials table
```sql
CREATE TABLE linkedin_credentials (
    cred_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE,
    email TEXT,
    access_token TEXT,
    created_at TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
```

## Post Status Values

- `draft` - Post saved but not yet scheduled
- `scheduled` - Post scheduled for future
- `posted` - Post published to LinkedIn
- `failed` - Post failed to publish

## Configuration Guide

### Scheduling Posts

The bot accepts multiple time formats:

- **Absolute time**: "2026-04-20 14:30"
- **Relative time**: "tomorrow 10:00", "today 18:00"
- **Duration**: "in 2 hours", "in 30 minutes", "in 3 days"

### Content Limits

- Minimum: 10 characters
- Maximum: 3000 characters (LinkedIn limit)

## Troubleshooting

### Bot doesn't start
- Check TELEGRAM_BOT_TOKEN in .env
- Verify internet connection
- Check logs in `logs/bot.log`

### Posts not publishing
- Verify LinkedIn access token is valid
- Check LinkedIn credentials are saved (/auth)
- Review error logs for details

### Database errors
- Ensure write permissions in project directory
- Check database file isn't corrupted
- Delete `linkedin_bot.db` to reset (WARNING: loses all data)

## Advanced Usage

### Using Content Templates

The bot includes pre-built templates for:
- Articles
- Tips
- Announcements
- Questions
- Celebrations

Access via content suggestions in future versions.

### Batch Posting

Schedule multiple posts for different times to maintain consistent LinkedIn presence.

### Analytics

Track your posts through LinkedIn, bot logs show posting timestamps and IDs.

## Security Notes

- Never commit .env file to version control
- Keep your access tokens private
- Use strong LinkedIn passwords
- Regularly rotate access tokens

## Limitations

- LinkedIn API may have rate limits
- Posts are text-only (no media yet)
- Scheduling uses local server time
- Single database instance (not multi-server compatible)

## Future Enhancements

- Image/video uploads
- Analytics dashboard
- Comment monitoring
- Multi-account support
- Web UI for management
- Advanced scheduling
- AI-powered content suggestions

## Contributing

To improve this bot:
1. Test thoroughly
2. Follow the existing code style
3. Update documentation
4. Report issues with logs

## License

Open source - modify and distribute freely.

## Support

For issues:
1. Check the troubleshooting section
2. Review logs in `logs/bot.log`
3. Verify all credentials are correct
4. Check GitHub issues

---

**Happy posting! 🚀**
