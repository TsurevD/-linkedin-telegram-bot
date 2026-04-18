"""
Google Gemini AI integration for generating LinkedIn posts
"""
import google.generativeai as genai
from config import GEMINI_API_KEY
from logger import logger

class GeminiAI:
    def __init__(self):
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-pro')
    
    def generate_linkedin_post(self, topic):
        """Generate a LinkedIn post based on topic"""
        try:
            prompt = f"""Create a professional and engaging LinkedIn post based on this topic: "{topic}"

Requirements:
- Maximum 3000 characters
- Include relevant emojis
- Add 3-5 hashtags at the end
- Make it professional but friendly
- Include a call-to-action
- Use line breaks for readability
- Format should be ready to post on LinkedIn

Generate only the post content, nothing else."""
            
            response = self.model.generate_content(prompt)
            post_content = response.text.strip()
            
            logger.info(f"Post generated successfully from topic: {topic}")
            return True, post_content
        
        except Exception as e:
            logger.error(f"Error generating post: {str(e)}")
            return False, f"Error generating post: {str(e)}"
    
    def improve_post(self, existing_post):
        """Improve an existing post"""
        try:
            prompt = f"""Improve this LinkedIn post to make it more engaging and professional:

"{existing_post}"

Requirements:
- Keep the main message
- Add relevant emojis
- Add 3-5 hashtags at the end if not present
- Make it more engaging
- Improve formatting with line breaks
- Maximum 3000 characters
- Keep professional tone

Return only the improved post, nothing else."""
            
            response = self.model.generate_content(prompt)
            improved_post = response.text.strip()
            
            logger.info("Post improved successfully")
            return True, improved_post
        
        except Exception as e:
            logger.error(f"Error improving post: {str(e)}")
            return False, f"Error improving post: {str(e)}"
    
    def add_hashtags(self, post):
        """Add relevant hashtags to post"""
        try:
            prompt = f"""Add 5 relevant hashtags to this LinkedIn post:

"{post}"

Just return the original post with hashtags added at the end (on a new line).
Do not add hashtags if they are already present.
Return only the post with hashtags, nothing else."""
            
            response = self.model.generate_content(prompt)
            post_with_tags = response.text.strip()
            
            return True, post_with_tags
        
        except Exception as e:
            logger.error(f"Error adding hashtags: {str(e)}")
            return False, str(e)
    
    def translate_post(self, post, target_language):
        """Translate post to another language"""
        try:
            prompt = f"""Translate this LinkedIn post to {target_language} while keeping it professional and engaging:

"{post}"

Return only the translated post, nothing else."""
            
            response = self.model.generate_content(prompt)
            translated_post = response.text.strip()
            
            logger.info(f"Post translated to {target_language}")
            return True, translated_post
        
        except Exception as e:
            logger.error(f"Error translating post: {str(e)}")
            return False, str(e)

# Initialize AI
ai = GeminiAI()
