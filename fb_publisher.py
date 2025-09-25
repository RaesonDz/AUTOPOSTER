import requests
import os
import logging
from typing import Optional, Dict, List
import json

logger = logging.getLogger(__name__)

class FacebookPublisher:
    def __init__(self):
        self.access_token = os.getenv('FACEBOOK_PAGE_TOKEN')
        self.page_id = os.getenv('DEFAULT_FACEBOOK_PAGE_ID', 'me')
        self.base_url = "https://graph.facebook.com/v18.0"
        
        if not self.access_token:
            raise ValueError("Facebook page access token not found in environment variables")
    
    def publish_post(self, content: str, image_url: Optional[str] = None, link: Optional[str] = None) -> Optional[Dict]:
        """Publish a post to Facebook page"""
        try:
            # Prepare post data
            post_data = {
                'message': content,
                'access_token': self.access_token
            }
            
            # Add link if provided
            if link:
                post_data['link'] = link
            
            # If image URL is provided, create a photo post
            if image_url:
                return self._publish_photo_post(content, image_url, link)
            else:
                # Create a text post
                return self._publish_text_post(post_data)
                
        except Exception as e:
            logger.error(f"Error publishing post to Facebook: {e}")
            return None
    
    def _publish_text_post(self, post_data: Dict) -> Optional[Dict]:
        """Publish a text-only post"""
        try:
            url = f"{self.base_url}/{self.page_id}/feed"
            
            response = requests.post(url, data=post_data)
            response.raise_for_status()
            
            result = response.json()
            
            if 'id' in result:
                logger.info(f"Successfully published text post: {result['id']}")
                return {
                    'post_id': result['id'],
                    'type': 'text',
                    'success': True
                }
            else:
                logger.error(f"Failed to publish text post: {result}")
                return None
                
        except requests.exceptions.RequestException as e:
            from error_tracker import error_tracker
            error_details = f"Page ID: {self.page_id}"
            
            if "403" in str(e):
                error_type = "FACEBOOK_PERMISSION_DENIED"
                error_message = "Facebook API permissions insufficient for posting"
            elif "401" in str(e):
                error_type = "FACEBOOK_TOKEN_INVALID"
                error_message = "Facebook access token is invalid or expired"
            else:
                error_type = "FACEBOOK_API_ERROR"
                error_message = f"Facebook API error: {str(e)}"
            
            error_tracker.log_error(
                error_type,
                error_message,
                "FacebookPublisher",
                "ERROR",
                error_details
            )
            
            logger.error(f"Error publishing text post: {e}")
            return None
    
    def _publish_photo_post(self, content: str, image_url: str, link: Optional[str] = None) -> Optional[Dict]:
        """Publish a post with photo"""
        try:
            # First, upload the photo
            photo_data = {
                'url': image_url,
                'caption': content,
                'access_token': self.access_token
            }
            
            if link:
                photo_data['link'] = link
            
            url = f"{self.base_url}/{self.page_id}/photos"
            
            response = requests.post(url, data=photo_data)
            response.raise_for_status()
            
            result = response.json()
            
            if 'id' in result:
                logger.info(f"Successfully published photo post: {result['id']}")
                return {
                    'post_id': result['id'],
                    'type': 'photo',
                    'success': True
                }
            else:
                logger.error(f"Failed to publish photo post: {result}")
                return None
                
        except requests.exceptions.RequestException as e:
            from error_tracker import error_tracker
            error_details = f"URL: {image_url}, Page ID: {self.page_id}"
            
            # تحديد نوع الخطأ
            if "403" in str(e):
                error_type = "FACEBOOK_PERMISSION_DENIED"
                error_message = "Facebook API permissions insufficient for photo posting"
            elif "401" in str(e):
                error_type = "FACEBOOK_TOKEN_INVALID"
                error_message = "Facebook access token is invalid or expired"
            else:
                error_type = "FACEBOOK_API_ERROR"
                error_message = f"Facebook API error: {str(e)}"
            
            error_tracker.log_error(
                error_type,
                error_message,
                "FacebookPublisher",
                "ERROR",
                error_details
            )
            
            logger.error(f"Error publishing photo post: {e}")
            return None
    
    def get_page_info(self) -> Optional[Dict]:
        """Get information about the Facebook page"""
        try:
            url = f"{self.base_url}/{self.page_id}"
            params = {
                'fields': 'id,name,about,followers_count,likes',
                'access_token': self.access_token
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            page_info = response.json()
            logger.info(f"Retrieved page info for: {page_info.get('name', 'Unknown')}")
            return page_info
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting page info: {e}")
            return None
    
    def get_recent_posts(self, limit: int = 5) -> Optional[List[Dict]]:
        """Get recent posts from the Facebook page"""
        try:
            url = f"{self.base_url}/{self.page_id}/posts"
            params = {
                'fields': 'id,message,created_time,likes.summary(true),comments.summary(true)',
                'limit': limit,
                'access_token': self.access_token
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            posts = data.get('data', [])
            
            processed_posts = []
            for post in posts:
                processed_post = {
                    'id': post['id'],
                    'message': post.get('message', ''),
                    'created_time': post['created_time'],
                    'likes_count': post.get('likes', {}).get('summary', {}).get('total_count', 0),
                    'comments_count': post.get('comments', {}).get('summary', {}).get('total_count', 0)
                }
                processed_posts.append(processed_post)
            
            logger.info(f"Retrieved {len(processed_posts)} recent posts")
            return processed_posts
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting recent posts: {e}")
            return None
    
    def delete_post(self, post_id: str) -> bool:
        """Delete a specific post"""
        try:
            url = f"{self.base_url}/{post_id}"
            params = {
                'access_token': self.access_token
            }
            
            response = requests.delete(url, params=params)
            response.raise_for_status()
            
            result = response.json()
            
            if result.get('success'):
                logger.info(f"Successfully deleted post: {post_id}")
                return True
            else:
                logger.error(f"Failed to delete post: {post_id}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error deleting post {post_id}: {e}")
            return False
    
    def validate_token(self) -> bool:
        """Validate the Facebook access token"""
        try:
            url = f"{self.base_url}/me"
            params = {
                'access_token': self.access_token
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            result = response.json()
            
            if 'id' in result:
                logger.info("Facebook access token is valid")
                return True
            else:
                logger.error("Invalid Facebook access token")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error validating Facebook token: {e}")
            return False
    
    def schedule_post(self, content: str, publish_time: int, image_url: Optional[str] = None) -> Optional[Dict]:
        """Schedule a post for future publication"""
        try:
            post_data = {
                'message': content,
                'scheduled_publish_time': publish_time,
                'published': 'false',
                'access_token': self.access_token
            }
            
            if image_url:
                # For scheduled posts with images, we need to upload the photo first
                # and then schedule the post
                return self._schedule_photo_post(content, image_url, publish_time)
            else:
                url = f"{self.base_url}/{self.page_id}/feed"
                
                response = requests.post(url, data=post_data)
                response.raise_for_status()
                
                result = response.json()
                
                if 'id' in result:
                    logger.info(f"Successfully scheduled post: {result['id']}")
                    return {
                        'post_id': result['id'],
                        'type': 'scheduled_text',
                        'success': True
                    }
                else:
                    logger.error(f"Failed to schedule post: {result}")
                    return None
                    
        except requests.exceptions.RequestException as e:
            logger.error(f"Error scheduling post: {e}")
            return None
    
    def _schedule_photo_post(self, content: str, image_url: str, publish_time: int) -> Optional[Dict]:
        """Schedule a photo post for future publication"""
        try:
            # Upload photo first
            upload_data = {
                'url': image_url,
                'published': 'false',
                'scheduled_publish_time': publish_time,
                'caption': content,
                'access_token': self.access_token
            }
            
            url = f"{self.base_url}/{self.page_id}/photos"
            
            response = requests.post(url, data=upload_data)
            response.raise_for_status()
            
            result = response.json()
            
            if 'id' in result:
                logger.info(f"Successfully scheduled photo post: {result['id']}")
                return {
                    'post_id': result['id'],
                    'type': 'scheduled_photo',
                    'success': True
                }
            else:
                logger.error(f"Failed to schedule photo post: {result}")
                return None
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error scheduling photo post: {e}")
            return None