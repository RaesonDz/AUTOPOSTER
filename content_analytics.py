
from datetime import datetime, timedelta
from typing import Dict, List
import json
import sqlite3
from content_strategy import ContentStrategy
import logging

logger = logging.getLogger(__name__)

class ContentAnalytics:
    def __init__(self):
        self.content_strategy = ContentStrategy()
        self.db_path = "content_analytics.db"
        self._init_database()

    def _init_database(self):
        """تهيئة قاعدة البيانات للتحليلات"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS content_performance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT,
                    topic TEXT,
                    week_theme TEXT,
                    month_theme TEXT,
                    facebook_post_id TEXT,
                    keywords TEXT,
                    image_category TEXT,
                    engagement_score REAL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            conn.commit()
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
        finally:
            conn.close()

    def log_content_performance(self, content_data: Dict, facebook_post_id: str):
        """تسجيل أداء المحتوى"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            today_content = self.content_strategy.get_daily_content(datetime.now())

            cursor.execute("""
                INSERT INTO content_performance 
                (date, topic, week_theme, month_theme, facebook_post_id, keywords, image_category)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                datetime.now().strftime('%Y-%m-%d'),
                today_content['topic'],
                today_content['week_theme'],
                today_content['month'],
                facebook_post_id,
                ','.join(today_content['keywords']),
                today_content['image_category']
            ))

            conn.commit()
            logger.info(f"Content performance logged for post: {facebook_post_id}")
        except Exception as e:
            logger.error(f"Error logging content performance: {e}")
        finally:
            conn.close()

    def get_content_calendar(self, days: int = 7) -> List[Dict]:
        """الحصول على تقويم المحتوى للأيام القادمة"""
        calendar = []
        day_names = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']

        try:
            for i in range(days):
                date = datetime.now() + timedelta(days=i)
                daily_content = self.content_strategy.get_daily_content(date)

                calendar.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'day_name': day_names[date.weekday()],
                    'topic': daily_content['topic'],
                    'week_theme': daily_content['week_theme'],
                    'month': daily_content['month'],
                    'keywords': daily_content['keywords'][:5],  # أفضل 5 كلمات
                    'image_category': daily_content['image_category']
                })
        except Exception as e:
            logger.error(f"Error getting content calendar: {e}")

        return calendar

    def get_weekly_report(self, week_start: datetime = None) -> Dict:
        """إنشاء تقرير أسبوعي"""
        if not week_start:
            week_start = datetime.now() - timedelta(days=datetime.now().weekday())

        week_end = week_start + timedelta(days=6)

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # احصائيات الأسبوع
            cursor.execute("""
                SELECT COUNT(*), AVG(engagement_score), week_theme
                FROM content_performance 
                WHERE date >= ? AND date <= ?
                GROUP BY week_theme
                ORDER BY COUNT(*) DESC
                LIMIT 1
            """, (week_start.strftime('%Y-%m-%d'), week_end.strftime('%Y-%m-%d')))

            week_stats = cursor.fetchone()

            # المواضيع المنشورة
            cursor.execute("""
                SELECT topic FROM content_performance 
                WHERE date >= ? AND date <= ?
            """, (week_start.strftime('%Y-%m-%d'), week_end.strftime('%Y-%m-%d')))

            topics = [row[0] for row in cursor.fetchall()]

            # الكلمات المفتاحية
            cursor.execute("""
                SELECT keywords FROM content_performance 
                WHERE date >= ? AND date <= ?
            """, (week_start.strftime('%Y-%m-%d'), week_end.strftime('%Y-%m-%d')))

            all_keywords = []
            for row in cursor.fetchall():
                if row[0]:
                    all_keywords.extend(row[0].split(','))

            conn.close()

            return {
                'week_start': week_start.strftime('%Y-%m-%d'),
                'theme': week_stats[2] if week_stats else 'غير محدد',
                'posts_published': week_stats[0] if week_stats else 0,
                'average_engagement': week_stats[1] if week_stats else 0.0,
                'topics_covered': topics,
                'keywords_used': list(set(all_keywords))
            }

        except Exception as e:
            logger.error(f"Error getting weekly report: {e}")
            return {
                'week_start': week_start.strftime('%Y-%m-%d'),
                'theme': 'غير محدد',
                'posts_published': 0,
                'average_engagement': 0.0,
                'topics_covered': [],
                'keywords_used': []
            }

    def get_monthly_insights(self, month: int = None) -> Dict:
        """رؤى شهرية للمحتوى"""
        if not month:
            month = datetime.now().month

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # تحليل الموضوعات الأكثر نجاحاً
            cursor.execute("""
                SELECT topic, AVG(engagement_score), COUNT(*)
                FROM content_performance 
                WHERE strftime('%m', date) = ?
                GROUP BY topic
                ORDER BY AVG(engagement_score) DESC
            """, (f"{month:02d}",))

            topic_performance = cursor.fetchall()

            # تحليل أداء فئات الصور
            cursor.execute("""
                SELECT image_category, AVG(engagement_score), COUNT(*)
                FROM content_performance 
                WHERE strftime('%m', date) = ?
                GROUP BY image_category
                ORDER BY AVG(engagement_score) DESC
            """, (f"{month:02d}",))

            image_performance = cursor.fetchall()
            conn.close()

            return {
                'month': month,
                'top_topics': topic_performance[:5],
                'best_image_categories': image_performance[:5],
                'recommendations': self._generate_recommendations(topic_performance, image_performance)
            }

        except Exception as e:
            logger.error(f"Error getting monthly insights: {e}")
            return {
                'month': month,
                'top_topics': [],
                'best_image_categories': [],
                'recommendations': ['تعذر الحصول على بيانات هذا الشهر']
            }

    def _generate_recommendations(self, topic_perf: List, image_perf: List) -> List[str]:
        """إنتاج توصيات لتحسين المحتوى"""
        recommendations = []

        try:
            if topic_perf and len(topic_perf) > 0:
                best_topic = topic_perf[0]
                recommendations.append(f"الموضوع الأكثر تفاعلاً: {best_topic[0]} - ركز على مواضيع مشابهة")

            if image_perf and len(image_perf) > 0:
                best_image_cat = image_perf[0]
                recommendations.append(f"فئة الصور الأفضل: {best_image_cat[0]} - استخدم المزيد من هذا النوع")

            recommendations.extend([
                "انشر في الأوقات التي تحقق أفضل تفاعل",
                "استخدم الهاشتاغات الأكثر رواجاً في مجالك",
                "حافظ على تنوع المحتوى لتجنب الملل"
            ])
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            recommendations = ["تعذر إنتاج التوصيات"]

        return recommendations

    def export_content_plan(self, days: int = 90) -> str:
        """تصدير خطة المحتوى إلى ملف JSON"""
        try:
            calendar = self.get_content_calendar(days)

            export_data = {
                'export_date': datetime.now().isoformat(),
                'total_days': days,
                'content_calendar': calendar,
                'summary': {
                    'total_topics': len(set(item['topic'] for item in calendar)),
                    'themes_covered': len(set(item['week_theme'] for item in calendar)),
                    'image_categories': len(set(item['image_category'] for item in calendar))
                }
            }

            filename = f"content_plan_{datetime.now().strftime('%Y%m%d')}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)

            logger.info(f"Content plan exported to: {filename}")
            return filename

        except Exception as e:
            logger.error(f"Error exporting content plan: {e}")
            return ""

    def get_performance_stats(self) -> Dict:
        """إحصائيات الأداء العامة"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # إجمالي المنشورات
            cursor.execute("SELECT COUNT(*) FROM content_performance")
            total_posts = cursor.fetchone()[0]

            # متوسط التفاعل
            cursor.execute("SELECT AVG(engagement_score) FROM content_performance")
            avg_engagement = cursor.fetchone()[0] or 0

            # منشورات هذا الشهر
            current_month = datetime.now().strftime('%Y-%m')
            cursor.execute("""
                SELECT COUNT(*) FROM content_performance 
                WHERE strftime('%Y-%m', date) = ?
            """, (current_month,))
            month_posts = cursor.fetchone()[0]

            conn.close()

            return {
                'total_posts': total_posts,
                'average_engagement': round(avg_engagement, 2),
                'month_posts': month_posts,
                'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }

        except Exception as e:
            logger.error(f"Error getting performance stats: {e}")
            return {
                'total_posts': 0,
                'average_engagement': 0,
                'month_posts': 0,
                'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
