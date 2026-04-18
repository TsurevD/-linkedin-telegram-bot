from datetime import datetime, timedelta
from dateutil import parser
from logger import logger
from database import db

class ContentManager:
    """Manage LinkedIn content and scheduling"""
    
    @staticmethod
    def schedule_post(user_id, content, schedule_time_str):
        """Schedule a post for later"""
        try:
            # Parse the schedule time
            scheduled_dt = ContentManager.parse_schedule_time(schedule_time_str)
            
            # Save post as scheduled
            post_id = db.save_post(user_id, content, scheduled_at=scheduled_dt)
            db.update_post_status(post_id, 'scheduled')
            
            logger.info(f"Post {post_id} scheduled for {scheduled_dt}")
            return True, post_id, scheduled_dt
        
        except Exception as e:
            logger.error(f"Error scheduling post: {str(e)}")
            return False, str(e), None
    
    @staticmethod
    def parse_schedule_time(time_str):
        """Parse various time formats"""
        time_str = time_str.strip().lower()
        now = datetime.now()
        
        # Handle "in X hours/minutes/days"
        if time_str.startswith('in '):
            parts = time_str[3:].split()
            try:
                amount = int(parts[0])
                unit = parts[1]
                
                if 'hour' in unit:
                    return now + timedelta(hours=amount)
                elif 'minute' in unit:
                    return now + timedelta(minutes=amount)
                elif 'day' in unit:
                    return now + timedelta(days=amount)
            except (ValueError, IndexError):
                raise ValueError(f"Invalid time format: {time_str}")
        
        # Handle "tomorrow" or "today"
        if time_str == 'tomorrow':
            return now + timedelta(days=1)
        elif time_str == 'today':
            return now
        
        # Try to parse as date/time
        try:
            return parser.parse(time_str)
        except:
            raise ValueError(f"Could not parse time: {time_str}")
    
    @staticmethod
    def get_optimal_posting_times():
        """Get optimal posting times for LinkedIn"""
        return {
            'weekday_morning': '09:00',
            'weekday_lunch': '12:00',
            'weekday_evening': '17:00',
            'weekend_morning': '10:00',
            'weekend_evening': '18:00'
        }
    
    @staticmethod
    def add_hashtags(content, hashtags):
        """Add hashtags to content"""
        if not hashtags:
            return content
        
        hashtag_str = ' '.join([f'#{tag}' if not tag.startswith('#') else tag for tag in hashtags])
        return f"{content}\n\n{hashtag_str}"
    
    @staticmethod
    def add_mentions(content, mentions):
        """Add mentions to content"""
        if not mentions:
            return content
        
        mention_str = ' '.join([f'@{mention}' if not mention.startswith('@') else mention for mention in mentions])
        return f"{mention_str}\n\n{content}"
    
    @staticmethod
    def format_for_linkedin(content):
        """Format content for LinkedIn"""
        # LinkedIn best practices
        lines = content.split('\n')
        
        # Remove extra blank lines
        lines = [line.strip() for line in lines if line.strip()]
        formatted = '\n'.join(lines)
        
        return formatted
    
    @staticmethod
    def get_content_templates():
        """Get template suggestions for different post types"""
        templates = {
            'article': """📰 **{title}**

Key points:
• {point1}
• {point2}
• {point3}

Read more in the full article...

#LinkedIn #Article""",
            
            'tip': """💡 **Quick Tip #{number}**

{content}

Save this for later! 

#LinkedIn #Productivity""",
            
            'announcement': """📣 **Exciting News!**

{content}

Stay tuned for updates!

#LinkedIn #News""",
            
            'question': """❓ **Question for my network:**

{content}

Let me know your thoughts in the comments!

#LinkedIn""",
            
            'celebration': """🎉 **{achievement}**

{content}

Thank you to everyone who helped!

#LinkedIn #Achievement"""
        }
        return templates
    
    @staticmethod
    def validate_content(content):
        """Validate post content"""
        errors = []
        
        if not content or len(content.strip()) == 0:
            errors.append("Content cannot be empty")
        
        if len(content) > 3000:
            errors.append(f"Content exceeds maximum length (3000 characters)")
        
        if len(content) < 10:
            errors.append("Content is too short (minimum 10 characters)")
        
        return len(errors) == 0, errors
