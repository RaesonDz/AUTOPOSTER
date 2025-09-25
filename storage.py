import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class ArticleStorage:
    def __init__(self, db_path: str = "articles.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the SQLite database with required tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create articles table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS articles (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        url TEXT UNIQUE NOT NULL,
                        original_content TEXT,
                        translated_content TEXT,
                        enhanced_content TEXT,
                        image_url TEXT,
                        facebook_post_id TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        published_at TIMESTAMP
                    )
                ''')
                
                # Create settings table for bot configuration
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS settings (
                        key TEXT PRIMARY KEY,
                        value TEXT NOT NULL,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                conn.commit()
                logger.info("Database initialized successfully")
                
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            raise
    
    def is_article_published(self, url: str) -> bool:
        """Check if an article has already been published"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM articles WHERE url = ?", (url,))
                count = cursor.fetchone()[0]
                return count > 0
        except Exception as e:
            logger.error(f"Error checking if article is published: {e}")
            return False
    
    def save_article(self, article_data: Dict) -> Optional[int]:
        """Save a new article to the database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO articles (
                        title, url, original_content, translated_content, 
                        enhanced_content, image_url, facebook_post_id, published_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    article_data.get('title'),
                    article_data.get('url'),
                    article_data.get('original_content'),
                    article_data.get('translated_content'),
                    article_data.get('enhanced_content'),
                    article_data.get('image_url'),
                    article_data.get('facebook_post_id'),
                    datetime.now()
                ))
                conn.commit()
                logger.info(f"Article saved with ID: {cursor.lastrowid}")
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"Error saving article: {e}")
            return None
    
    def get_recent_articles(self, limit: int = 10) -> List[Dict]:
        """Get recent articles from the database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, title, url, published_at, facebook_post_id
                    FROM articles 
                    ORDER BY published_at DESC 
                    LIMIT ?
                ''', (limit,))
                
                rows = cursor.fetchall()
                articles = []
                for row in rows:
                    articles.append({
                        'id': row[0],
                        'title': row[1],
                        'url': row[2],
                        'published_at': row[3],
                        'facebook_post_id': row[4]
                    })
                return articles
        except Exception as e:
            logger.error(f"Error getting recent articles: {e}")
            return []
    
    def get_setting(self, key: str) -> Optional[str]:
        """Get a setting value"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
                result = cursor.fetchone()
                return result[0] if result else None
        except Exception as e:
            logger.error(f"Error getting setting {key}: {e}")
            return None
    
    def set_setting(self, key: str, value: str) -> bool:
        """Set a setting value"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO settings (key, value, updated_at)
                    VALUES (?, ?, CURRENT_TIMESTAMP)
                ''', (key, value))
                conn.commit()
                logger.info(f"Setting {key} updated")
                return True
        except Exception as e:
            logger.error(f"Error setting {key}: {e}")
            return False
    
    def get_stats(self) -> Dict:
        """Get statistics about published articles"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Total articles
                cursor.execute("SELECT COUNT(*) FROM articles")
                total_articles = cursor.fetchone()[0]
                
                # Articles published today
                cursor.execute('''
                    SELECT COUNT(*) FROM articles 
                    WHERE DATE(published_at) = DATE('now')
                ''')
                today_articles = cursor.fetchone()[0]
                
                # Articles published this week
                cursor.execute('''
                    SELECT COUNT(*) FROM articles 
                    WHERE published_at >= DATE('now', '-7 days')
                ''')
                week_articles = cursor.fetchone()[0]
                
                return {
                    'total_articles': total_articles,
                    'today_articles': today_articles,
                    'week_articles': week_articles
                }
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {
                'total_articles': 0,
                'today_articles': 0,
                'week_articles': 0
            }