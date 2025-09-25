import requests
import os
from typing import List, Dict, Optional
import logging
from datetime import datetime, timedelta
from content_strategy import ContentStrategy

logger = logging.getLogger(__name__)

class NewsFetcher:
    def __init__(self):
        self.api_key = os.getenv('NEWSAPI_KEY')
        self.base_url = "https://newsapi.org/v2"
        self.content_strategy = ContentStrategy()

        if not self.api_key:
            raise ValueError("NewsAPI key not found in environment variables")

    def fetch_ai_articles(self, limit: int = 5, custom_keywords: List[str] = None) -> List[Dict]:
        """Fetch articles about Artificial Intelligence from NewsAPI using content strategy"""
        try:
            # الحصول على استراتيجية المحتوى لليوم
            today_content = self.content_strategy.get_daily_content(datetime.now())
            enhanced_keywords = self.content_strategy.get_enhanced_keywords(today_content)

            # بناء استعلام محسّن بناءً على الموضوع اليومي
            base_query = 'artificial intelligence OR machine learning OR AI'

            # Use custom keywords if provided, otherwise use default
            if custom_keywords:
                query = ' OR '.join(custom_keywords[:5])  # Limit to 5 keywords
            else:
                query = base_query

            # إضافة كلمات مفتاحية خاصة بالموضوع
            specific_keywords = enhanced_keywords[:3]  # أفضل 3 كلمات
            if specific_keywords:
                topic_query = ' OR '.join([f'"{kw}"' for kw in specific_keywords])
                query = f'({query}) AND ({topic_query})'
            else:
                query = base_query

            # Calculate date for last 7 days to get recent articles
            from_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')

            params = {
                'q': query,
                'language': 'en',
                'sortBy': 'publishedAt',
                'from': from_date,
                'pageSize': limit * 2,  # جلب مقالات أكثر للحصول على تنوع أفضل
                'apiKey': self.api_key
            }

            logger.info(f"Searching for articles with query: {query[:100]}...")

            response = requests.get(f"{self.base_url}/everything", params=params)
            response.raise_for_status()

            data = response.json()

            if data['status'] == 'ok':
                articles = []
                for article in data['articles']:
                    # Filter out articles with missing content or [Removed] content
                    if (article.get('description') and 
                        article.get('content') and 
                        '[Removed]' not in article.get('content', '') and
                        article.get('title') and
                        article.get('url')):

                        processed_article = {
                            'title': article['title'],
                            'description': article['description'],
                            'content': article['content'],
                            'url': article['url'],
                            'published_at': article['publishedAt'],
                            'source': article['source']['name'],
                            'author': article.get('author', 'Unknown'),
                            'url_to_image': article.get('urlToImage')
                        }
                        articles.append(processed_article)

                logger.info(f"Fetched {len(articles)} AI articles")
                return articles
            else:
                logger.error(f"NewsAPI error: {data.get('message', 'Unknown error')}")
                return []

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching news: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error fetching news: {e}")
            return []

    def fetch_specific_topic(self, topic: str, limit: int = 3) -> List[Dict]:
        """Fetch articles about a specific AI-related topic"""
        try:
            from_date = (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d')

            params = {
                'q': f'"{topic}" AND (artificial intelligence OR AI)',
                'language': 'en',
                'sortBy': 'publishedAt',
                'from': from_date,
                'pageSize': limit,
                'apiKey': self.api_key
            }

            response = requests.get(f"{self.base_url}/everything", params=params)
            response.raise_for_status()

            data = response.json()

            if data['status'] == 'ok':
                articles = []
                for article in data['articles']:
                    if (article.get('description') and 
                        article.get('content') and 
                        '[Removed]' not in article.get('content', '')):

                        processed_article = {
                            'title': article['title'],
                            'description': article['description'],
                            'content': article['content'],
                            'url': article['url'],
                            'published_at': article['publishedAt'],
                            'source': article['source']['name'],
                            'author': article.get('author', 'Unknown'),
                            'url_to_image': article.get('urlToImage')
                        }
                        articles.append(processed_article)

                logger.info(f"Fetched {len(articles)} articles for topic: {topic}")
                return articles
            else:
                logger.error(f"NewsAPI error for topic {topic}: {data.get('message')}")
                return []

        except Exception as e:
            logger.error(f"Error fetching articles for topic {topic}: {e}")
            return []

    def get_trending_ai_topics(self) -> List[str]:
        """Get trending AI-related topics"""
        trending_topics = [
            "ChatGPT",
            "Machine Learning",
            "Neural Networks",
            "Computer Vision",
            "Natural Language Processing",
            "AI Ethics",
            "Autonomous Vehicles",
            "AI in Healthcare",
            "Robotics",
            "AI Startups"
        ]
        return trending_topics

    def validate_article_quality(self, article: Dict) -> bool:
        """Validate if an article meets quality standards"""
        # Check if article has sufficient content
        content = article.get('content', '')
        description = article.get('description', '')

        # Article should have reasonable length
        if len(content) < 100 or len(description) < 50:
            return False

        # Check for spam indicators
        spam_indicators = ['[Removed]', 'Click here', 'Subscribe now', 'Ad:']
        for indicator in spam_indicators:
            if indicator.lower() in content.lower():
                return False

        # Must have a valid URL
        if not article.get('url') or 'http' not in article.get('url', ''):
            return False

        return True