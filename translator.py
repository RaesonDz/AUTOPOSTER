import os
import logging
from typing import Optional, Dict
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

class ContentTranslator:
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("Gemini API key not found in environment variables")
        
        self.client = genai.Client(api_key=api_key)
    
    def translate_to_arabic(self, text: str) -> Optional[str]:
        """Translate English text to Arabic using Gemini API"""
        try:
            prompt = f"""
            Translate the following English text to Arabic. 
            Make sure the translation is:
            1. Accurate and natural sounding
            2. Preserves technical terms appropriately
            3. Maintains the original meaning and tone
            4. Uses proper Arabic grammar and structure
            
            Text to translate:
            {text}
            
            Provide only the Arabic translation without any additional text or explanations.
            """
            
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            
            if response.text:
                logger.info("Successfully translated text to Arabic")
                return response.text.strip()
            else:
                logger.error("Empty response from Gemini API")
                return None
                
        except Exception as e:
            logger.error(f"Error translating to Arabic: {e}")
            return None
    
    def enhance_content(self, article_data: Dict) -> Optional[Dict]:
        """Enhance and improve the article content using Gemini API"""
        try:
            title = article_data.get('title', '')
            content = article_data.get('content', '')
            description = article_data.get('description', '')
            
            prompt = f"""
            You are a professional content creator and AI news expert. 
            Enhance the following AI-related article by:
            
            1. Creating an engaging and informative Arabic title
            2. Writing a compelling Arabic summary (2-3 paragraphs)
            3. Adding relevant hashtags in Arabic and English
            4. Ensuring the content is engaging for social media
            5. Maintaining accuracy and technical correctness
            
            Original Title: {title}
            Original Description: {description}
            Original Content: {content[:1000]}...
            
            Please provide the response in the following format:
            
            العنوان:
            [Enhanced Arabic title]
            
            المحتوى:
            [Enhanced Arabic content with 2-3 paragraphs]
            
            الهاشتاغات:
            [Relevant hashtags in Arabic and English]
            
            Make sure the content is engaging, informative, and suitable for Facebook posting.
            """
            
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            
            if response.text:
                enhanced_text = response.text.strip()
                
                # Parse the response
                sections = enhanced_text.split('\n\n')
                enhanced_data = {
                    'original_title': title,
                    'original_content': content,
                    'enhanced_content': enhanced_text,
                    'hashtags': self._extract_hashtags(enhanced_text)
                }
                
                logger.info("Successfully enhanced content")
                return enhanced_data
            else:
                logger.error("Empty response from Gemini API for content enhancement")
                return None
                
        except Exception as e:
            logger.error(f"Error enhancing content: {e}")
            return None
    
    def summarize_article(self, content: str, max_length: int = 300) -> Optional[str]:
        """Create a concise summary of the article in Arabic"""
        try:
            prompt = f"""
            Create a concise and engaging Arabic summary of the following AI-related article.
            The summary should be:
            1. Maximum {max_length} characters
            2. In clear, modern Arabic
            3. Capturing the main points
            4. Engaging for social media audience
            
            Article content:
            {content}
            
            Provide only the Arabic summary without any additional text.
            """
            
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            
            if response.text:
                summary = response.text.strip()
                # Ensure it doesn't exceed max length
                if len(summary) > max_length:
                    summary = summary[:max_length-3] + "..."
                
                logger.info("Successfully created article summary")
                return summary
            else:
                logger.error("Empty response from Gemini API for summarization")
                return None
                
        except Exception as e:
            logger.error(f"Error creating summary: {e}")
            return None
    
    def generate_social_media_caption(self, article_data: Dict) -> Optional[str]:
        """Generate an engaging social media caption for the article"""
        try:
            title = article_data.get('title', '')
            enhanced_content = article_data.get('enhanced_content', '')
            
            prompt = f"""
            Create an engaging Facebook post caption in Arabic for this AI article.
            The caption should be:
            1. Engaging and attention-grabbing
            2. Include relevant emojis
            3. Have a clear call-to-action
            4. Include relevant hashtags
            5. Be suitable for Facebook audience
            6. Maximum 500 characters
            
            Article title: {title}
            Enhanced content: {enhanced_content[:500]}
            
            Create a compelling Facebook post that will encourage engagement.
            """
            
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            
            if response.text:
                logger.info("Successfully generated social media caption")
                return response.text.strip()
            else:
                logger.error("Empty response from Gemini API for caption generation")
                return None
                
        except Exception as e:
            logger.error(f"Error generating social media caption: {e}")
            return None
    
    def _extract_hashtags(self, text: str) -> list:
        """Extract hashtags from enhanced content"""
        import re
        hashtags = re.findall(r'#\w+', text)
        return hashtags