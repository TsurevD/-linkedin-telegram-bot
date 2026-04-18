import requests
from logger import logger
from config import LINKEDIN_ACCESS_TOKEN

class LinkedInAPI:
    """LinkedIn API integration"""
    
    BASE_URL = "https://api.linkedin.com/v2"
    
    def __init__(self, access_token=None):
        self.access_token = access_token or LINKEDIN_ACCESS_TOKEN
        self.headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
    
    def post_content(self, content):
        """Post content to LinkedIn"""
        try:
            # Get user profile first
            profile_url = f"{self.BASE_URL}/me"
            profile_resp = requests.get(profile_url, headers=self.headers)
            
            if profile_resp.status_code != 200:
                logger.error(f"Failed to get profile: {profile_resp.text}")
                return False, "Failed to authenticate with LinkedIn"
            
            user_id = profile_resp.json().get('id')
            
            # Post content
            post_url = f"{self.BASE_URL}/ugcPosts"
            
            payload = {
                "author": f"urn:li:person:{user_id}",
                "lifecycleState": "PUBLISHED",
                "specificContent": {
                    "com.linkedin.ugc.PublishContent": {
                        "shareMediaCategory": "ARTICLE",
                        "shareContent": {
                            "shareCommentary": {
                                "text": content
                            }
                        }
                    }
                },
                "visibility": {
                    "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
                }
            }
            
            response = requests.post(post_url, json=payload, headers=self.headers)
            
            if response.status_code in [200, 201]:
                post_id = response.json().get('id', 'unknown')
                logger.info(f"Post published successfully: {post_id}")
                return True, post_id
            else:
                logger.error(f"Failed to post: {response.text}")
                return False, f"Error: {response.status_code}"
        
        except Exception as e:
            logger.error(f"Exception in post_content: {str(e)}")
            return False, str(e)
    
    def get_profile(self):
        """Get user profile info"""
        try:
            url = f"{self.BASE_URL}/me"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                return True, response.json()
            else:
                return False, response.text
        
        except Exception as e:
            logger.error(f"Exception in get_profile: {str(e)}")
            return False, str(e)
    
    def validate_token(self):
        """Validate if access token is valid"""
        success, _ = self.get_profile()
        return success
