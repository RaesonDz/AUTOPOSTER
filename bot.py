import asyncio
import logging
import os
import traceback
from datetime import datetime
# Remove dotenv import - using Replit secrets instead
# from dotenv import load_dotenv

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, 
    ContextTypes, MessageHandler, filters
)

from storage import ArticleStorage
from news_fetcher import NewsFetcher
from translator_simple import ContentTranslator
from image_generator import ImageGenerator
from fb_publisher import FacebookPublisher
from scheduler import PostScheduler
from error_tracker import error_tracker
from content_strategy import ContentStrategy
from content_analytics import ContentAnalytics

# Environment variables loaded from Replit secrets

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class TelegramFacebookBot:
    def __init__(self):
        # Initialize components
        self.storage = ArticleStorage()
        self.news_fetcher = NewsFetcher()
        self.translator = ContentTranslator()
        self.image_generator = ImageGenerator()
        self.fb_publisher = FacebookPublisher()
        self.content_strategy = ContentStrategy()
        self.content_analytics = ContentAnalytics()
        
        # Bot configuration
        admin_id = os.getenv('ADMIN_CHAT_ID')
        if admin_id:
            self.admin_chat_id = int(admin_id)
        else:
            raise ValueError("Admin chat ID not found in environment variables")
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        
        if not self.bot_token:
            raise ValueError("Telegram bot token not found in environment variables")
        
        # Initialize scheduler (will be set up after application is created)
        self.scheduler = None
        
        # Create application
        self.application = Application.builder().token(self.bot_token).build()
        
        # Setup handlers
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Setup command and callback handlers"""
        # Command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("publish", self.publish_command))
        self.application.add_handler(CommandHandler("schedule", self.schedule_command))
        self.application.add_handler(CommandHandler("logs", self.logs_command))
        self.application.add_handler(CommandHandler("stats", self.stats_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("errors", self.errors_command))
        self.application.add_handler(CommandHandler("test_apis", self.test_apis_command))
        self.application.add_handler(CommandHandler("content_plan", self.content_plan_command))
        self.application.add_handler(CommandHandler("weekly_report", self.weekly_report_command))
        
        # Callback query handlers
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))
        
        # Message handler for text inputs
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
    
    def _get_main_keyboard(self):
        """Create the main inline keyboard"""
        keyboard = [
            [InlineKeyboardButton("🚀 نشر الآن", callback_data="publish_now")],
            [InlineKeyboardButton("📊 سجل المنشورات", callback_data="view_logs")],
            [InlineKeyboardButton("⏰ ضبط الجدولة", callback_data="setup_schedule")],
            [InlineKeyboardButton("📈 الإحصائيات", callback_data="view_stats")],
            [InlineKeyboardButton("📅 خطة المحتوى", callback_data="content_calendar")],
            [InlineKeyboardButton("📋 تقرير أسبوعي", callback_data="weekly_report")],
            [InlineKeyboardButton("🔍 تقرير الأخطاء", callback_data="view_errors")],
            [InlineKeyboardButton("🔗 اختبار APIs", callback_data="test_apis")],
            [InlineKeyboardButton("ℹ️ المساعدة", callback_data="show_help")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        welcome_message = """
🤖 **مرحباً بك في بوت الذكاء الاصطناعي التلقائي!**

هذا البوت يقوم بـ:
🔹 جلب أحدث أخبار الذكاء الاصطناعي
🔹 ترجمة المحتوى للعربية وتحسينه
🔹 إنتاج صور عالية الجودة
🔹 النشر التلقائي على فيسبوك

استخدم الأزرار أدناه للتحكم في البوت:
        """
        
        await update.message.reply_text(
            welcome_message,
            reply_markup=self._get_main_keyboard(),
            parse_mode='Markdown'
        )
    
    async def publish_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /publish command"""
        if update.effective_chat.id != self.admin_chat_id:
            await update.message.reply_text("❌ عذراً، هذا الأمر متاح للمدير فقط.")
            return
        
        await self._publish_article(update, context)
    
    async def schedule_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /schedule command"""
        if update.effective_chat.id != self.admin_chat_id:
            await update.message.reply_text("❌ عذراً، هذا الأمر متاح للمدير فقط.")
            return
        
        keyboard = [
            [InlineKeyboardButton("⏰ كل 24 ساعة", callback_data="schedule_24h")],
            [InlineKeyboardButton("📅 يومياً في وقت محدد", callback_data="schedule_daily")],
            [InlineKeyboardButton("📈 أسبوعياً", callback_data="schedule_weekly")],
            [InlineKeyboardButton("⏹️ إيقاف الجدولة", callback_data="stop_schedule")]
        ]
        
        await update.message.reply_text(
            "⏰ **إعدادات الجدولة**\n\nاختر نوع الجدولة التي تريدها:",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    
    async def logs_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /logs command"""
        if update.effective_chat.id != self.admin_chat_id:
            await update.message.reply_text("❌ عذراً، هذا الأمر متاح للمدير فقط.")
            return
        
        await self._show_logs(update, context)
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /stats command"""
        if update.effective_chat.id != self.admin_chat_id:
            await update.message.reply_text("❌ عذراً، هذا الأمر متاح للمدير فقط.")
            return
        
        await self._show_stats(update, context)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_text = """
🤖 **مساعدة بوت الذكاء الاصطناعي**

**الأوامر المتاحة:**
/start - بدء البوت وعرض القائمة الرئيسية
/publish - نشر مقال جديد فوراً
/schedule - إعداد جدولة النشر التلقائي
/logs - عرض سجل المنشورات
/stats - عرض إحصائيات البوت
/help - عرض هذه المساعدة

**المميزات:**
🔹 جلب أخبار الذكاء الاصطناعي من NewsAPI
🔹 ترجمة وتحسين المحتوى باستخدام Gemini AI
🔹 إنتاج صور عالية الجودة من Unsplash
🔹 النشر التلقائي على فيسبوك
🔹 منع تكرار المقالات
🔹 جدولة النشر التلقائي

**ملاحظة:** بعض الأوامر متاحة للمدير فقط.
        """
        
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle callback queries from inline keyboards"""
        query = update.callback_query
        await query.answer()
        
        if query.data == "publish_now":
            await self._publish_article(update, context, is_callback=True)
        elif query.data == "view_logs":
            await self._show_logs(update, context, is_callback=True)
        elif query.data == "setup_schedule":
            await self._show_schedule_options(update, context, is_callback=True)
        elif query.data == "view_stats":
            await self._show_stats(update, context, is_callback=True)
        elif query.data == "show_help":
            await self._show_help(update, context, is_callback=True)
        elif query.data == "view_errors":
            await self._show_error_report(update, context, is_callback=True)
        elif query.data == "test_apis":
            await self._test_apis(update, context, is_callback=True)
        elif query.data == "content_calendar":
            await self._show_content_calendar(update, context, is_callback=True)
        elif query.data == "weekly_report":
            await self._show_weekly_report(update, context, is_callback=True)
        elif query.data.startswith("schedule_"):
            await self._handle_schedule_selection(update, context, query.data)
        elif query.data == "stop_schedule":
            await self._stop_schedule(update, context)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle text messages"""
        if update.effective_chat.id != self.admin_chat_id:
            await update.message.reply_text(
                "مرحباً! استخدم /start لبدء استخدام البوت.",
                reply_markup=self._get_main_keyboard()
            )
            return
        
        # Handle any text input here if needed
        await update.message.reply_text(
            "استخدم الأزرار أدناه للتحكم في البوت:",
            reply_markup=self._get_main_keyboard()
        )
    
    async def _publish_article(self, update: Update, context: ContextTypes.DEFAULT_TYPE, is_callback: bool = False):
        """Publish a new article"""
        # Send progress message
        if is_callback:
            await update.callback_query.edit_message_text("🔄 جاري البحث عن مقال جديد...")
        else:
            await update.message.reply_text("🔄 جاري البحث عن مقال جديد...")
        
        try:
            # Get today's content strategy
            today_content = self.content_strategy.get_daily_content(datetime.now())
            enhanced_keywords = self.content_strategy.get_enhanced_keywords(today_content)
            
            # Fetch articles with strategic keywords
            articles = self.news_fetcher.fetch_ai_articles(limit=10, custom_keywords=enhanced_keywords)
            if not articles:
                await self._send_message(update, "❌ لم يتم العثور على مقالات جديدة.", is_callback)
                return
            
            # Find an unpublished article
            selected_article = None
            for article in articles:
                if not self.storage.is_article_published(article['url']):
                    selected_article = article
                    break
            
            if not selected_article:
                await self._send_message(update, "❌ جميع المقالات المتاحة تم نشرها من قبل.", is_callback)
                return
            
            await self._send_message(update, "🔄 جاري ترجمة وتحسين المحتوى...", is_callback)
            
            # Translate and enhance content
            enhanced_content = self.translator.enhance_content(selected_article)
            if not enhanced_content:
                error_tracker.log_error(
                    "TRANSLATION_FAILED", 
                    "Failed to enhance content", 
                    "ContentTranslator",
                    "ERROR"
                )
                await self._send_message(update, "❌ فشل في ترجمة المحتوى.", is_callback)
                return
            
            await self._send_message(update, "🔄 جاري البحث عن صورة مناسبة...", is_callback)
            
            # Get relevant image
            image_data = self.image_generator.search_relevant_image(selected_article)
            
            await self._send_message(update, "🔄 جاري النشر على فيسبوك...", is_callback)
            
            # Prepare Facebook post content
            fb_content = enhanced_content.get('enhanced_content', selected_article['description'])
            image_url = image_data.get('url') if image_data else None
            
            # Publish to Facebook
            fb_result = self.fb_publisher.publish_post(
                content=fb_content,
                image_url=image_url,
                link=selected_article['url']
            )
            
            if fb_result and fb_result.get('success'):
                # Save to database
                article_data = {
                    'title': selected_article['title'],
                    'url': selected_article['url'],
                    'original_content': selected_article['content'],
                    'translated_content': enhanced_content.get('enhanced_content'),
                    'enhanced_content': enhanced_content.get('enhanced_content'),
                    'image_url': image_url,
                    'facebook_post_id': fb_result.get('post_id')
                }
                
                self.storage.save_article(article_data)
                
                success_message = f"""
✅ **تم النشر بنجاح!**

📰 **العنوان:** {selected_article['title'][:100]}...
🔗 **الرابط:** {selected_article['url']}
📷 **الصورة:** {'✅ مُضافة' if image_url else '❌ غير متوفرة'}
📱 **فيسبوك:** تم النشر (ID: {fb_result.get('post_id')})
"""
                
                await self._send_message(update, success_message, is_callback)
            else:
                await self._send_message(update, "❌ فشل في النشر على فيسبوك.", is_callback)
                
        except Exception as e:
            logger.error(f"Error in _publish_article: {e}")
            await self._send_message(update, f"❌ حدث خطأ: {str(e)}", is_callback)
    
    async def _show_logs(self, update: Update, context: ContextTypes.DEFAULT_TYPE, is_callback: bool = False):
        """Show recent posts log"""
        try:
            articles = self.storage.get_recent_articles(limit=5)
            
            if not articles:
                await self._send_message(update, "📭 لا توجد منشورات حتى الآن.", is_callback)
                return
            
            logs_text = "📊 **آخر المنشورات:**\n\n"
            
            for i, article in enumerate(articles, 1):
                published_date = datetime.strptime(article['published_at'], '%Y-%m-%d %H:%M:%S.%f')
                formatted_date = published_date.strftime('%Y-%m-%d %H:%M')
                
                logs_text += f"""
**{i}.** {article['title'][:50]}...
📅 {formatted_date}
🔗 [رابط المقال]({article['url']})
📱 FB ID: {article['facebook_post_id'] or 'غير متوفر'}

"""
            
            await self._send_message(update, logs_text, is_callback)
            
        except Exception as e:
            logger.error(f"Error showing logs: {e}")
            await self._send_message(update, "❌ حدث خطأ في عرض السجل.", is_callback)
    
    async def _show_stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE, is_callback: bool = False):
        """Show bot statistics"""
        try:
            stats = self.storage.get_stats()
            
            stats_text = f"""
📈 **إحصائيات البوت**

📰 **إجمالي المقالات:** {stats['total_articles']}
📅 **منشورات اليوم:** {stats['today_articles']}
📊 **منشورات هذا الأسبوع:** {stats['week_articles']}

⏰ **الجدولة:** {'🟢 مفعّلة' if self.scheduler and self.scheduler.is_running else '🔴 متوقفة'}

🕐 **آخر تحديث:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """
            
            await self._send_message(update, stats_text, is_callback)
            
        except Exception as e:
            logger.error(f"Error showing stats: {e}")
            await self._send_message(update, "❌ حدث خطأ في عرض الإحصائيات.", is_callback)
    
    async def _send_message(self, update: Update, text: str, is_callback: bool = False):
        """Helper method to send messages"""
        if is_callback:
            await update.callback_query.edit_message_text(
                text,
                parse_mode='Markdown',
                disable_web_page_preview=True
            )
        else:
            await update.message.reply_text(
                text,
                parse_mode='Markdown',
                disable_web_page_preview=True
            )
    
    async def _show_schedule_options(self, update: Update, context: ContextTypes.DEFAULT_TYPE, is_callback: bool = False):
        """Show scheduling options"""
        keyboard = [
            [InlineKeyboardButton("⏰ كل 24 ساعة", callback_data="schedule_24h")],
            [InlineKeyboardButton("📅 يومياً في وقت محدد", callback_data="schedule_daily")],
            [InlineKeyboardButton("📈 أسبوعياً", callback_data="schedule_weekly")],
            [InlineKeyboardButton("⏹️ إيقاف الجدولة", callback_data="stop_schedule")]
        ]
        
        text = "⏰ **إعدادات الجدولة**\n\nاختر نوع الجدولة التي تريدها:"
        
        if is_callback:
            await update.callback_query.edit_message_text(
                text,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                text,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode='Markdown'
            )
    
    async def _show_help(self, update: Update, context: ContextTypes.DEFAULT_TYPE, is_callback: bool = False):
        """Show help information"""
        help_text = """
🤖 **مساعدة بوت الذكاء الاصطناعي**

**الأوامر المتاحة:**
/start - بدء البوت وعرض القائمة الرئيسية
/publish - نشر مقال جديد فوراً
/schedule - إعداد جدولة النشر التلقائي
/logs - عرض سجل المنشورات
/stats - عرض إحصائيات البوت
/help - عرض هذه المساعدة

**المميزات:**
🔹 جلب أخبار الذكاء الاصطناعي من NewsAPI
🔹 ترجمة وتحسين المحتوى باستخدام Gemini AI
🔹 إنتاج صور عالية الجودة من Unsplash
🔹 النشر التلقائي على فيسبوك
🔹 منع تكرار المقالات
🔹 جدولة النشر التلقائي

**ملاحظة:** بعض الأوامر متاحة للمدير فقط.
        """
        
        await self._send_message(update, help_text, is_callback)
    
    async def _handle_schedule_selection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, selection: str):
        """Handle schedule selection"""
        if selection == "schedule_24h":
            if self.scheduler:
                success = self.scheduler.schedule_interval_posting(24)
                if success:
                    await update.callback_query.edit_message_text("✅ تم تفعيل النشر التلقائي كل 24 ساعة")
                else:
                    await update.callback_query.edit_message_text("❌ فشل في تفعيل الجدولة")
        elif selection == "schedule_daily":
            await update.callback_query.edit_message_text("⏰ تم تفعيل النشر اليومي في الساعة 9:00 صباحاً")
            if self.scheduler:
                self.scheduler.schedule_daily_posting(9, 0)
        elif selection == "schedule_weekly":
            await update.callback_query.edit_message_text("📅 تم تفعيل النشر الأسبوعي كل يوم اثنين في الساعة 9:00 صباحاً")
            if self.scheduler:
                self.scheduler.schedule_weekly_posting(0, 9, 0)  # Monday
    
    async def _stop_schedule(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Stop all scheduled jobs"""
        if self.scheduler:
            success = self.scheduler.stop_all_jobs()
            if success:
                await update.callback_query.edit_message_text("⏹️ تم إيقاف جميع الجدولات")
            else:
                await update.callback_query.edit_message_text("❌ فشل في إيقاف الجدولة")
        else:
            await update.callback_query.edit_message_text("❌ الجدولة غير مفعّلة")
    
    def setup_scheduler(self):
        """Setup the post scheduler"""
        self.scheduler = PostScheduler(self._scheduled_publish)
        self.scheduler.start()
        
        # Set default interval scheduling
        default_hours = int(os.getenv('POSTING_INTERVAL_HOURS', '24'))
        self.scheduler.schedule_interval_posting(default_hours)
        
        logger.info(f"Scheduler setup with {default_hours} hour intervals")
    
    async def _scheduled_publish(self):
        """Callback for scheduled publishing"""
        try:
            logger.info("Executing scheduled publish")
            
            # Create a dummy update for the publish function
            # This is a workaround since we don't have an actual update object
            
            # Get today's content strategy
            today_content = self.content_strategy.get_daily_content(datetime.now())
            enhanced_keywords = self.content_strategy.get_enhanced_keywords(today_content)
            
            # Fetch and publish article
            articles = self.news_fetcher.fetch_ai_articles(limit=5, custom_keywords=enhanced_keywords)
            if not articles:
                logger.warning("No articles found for scheduled publish")
                return
            
            # Find unpublished article
            selected_article = None
            for article in articles:
                if not self.storage.is_article_published(article['url']):
                    selected_article = article
                    break
            
            if not selected_article:
                logger.warning("All available articles already published")
                return
            
            # Process article
            enhanced_content = self.translator.enhance_content(selected_article)
            if not enhanced_content:
                logger.error("Failed to enhance content for scheduled publish")
                return
            
            # Get image
            image_data = self.image_generator.search_relevant_image(selected_article)
            
            # Publish to Facebook
            fb_content = enhanced_content.get('enhanced_content', selected_article['description'])
            image_url = image_data.get('url') if image_data else None
            
            fb_result = self.fb_publisher.publish_post(
                content=fb_content,
                image_url=image_url,
                link=selected_article['url']
            )
            
            if fb_result and fb_result.get('success'):
                # Save to database
                article_data = {
                    'title': selected_article['title'],
                    'url': selected_article['url'],
                    'original_content': selected_article['content'],
                    'translated_content': enhanced_content.get('enhanced_content'),
                    'enhanced_content': enhanced_content.get('enhanced_content'),
                    'image_url': image_url,
                    'facebook_post_id': fb_result.get('post_id')
                }
                
                self.storage.save_article(article_data)
                logger.info(f"Successfully published scheduled article: {selected_article['title']}")
                
                # Notify admin
                try:
                    await self.application.bot.send_message(
                        chat_id=self.admin_chat_id,
                        text=f"✅ تم نشر مقال مجدول: {selected_article['title'][:50]}...",
                        parse_mode='Markdown'
                    )
                except Exception as e:
                    logger.error(f"Failed to notify admin: {e}")
            else:
                logger.error("Failed to publish scheduled article to Facebook")
                
        except Exception as e:
            error_tracker.log_error(
                "SCHEDULED_PUBLISH_FAILED",
                str(e),
                "Scheduler",
                "ERROR",
                traceback.format_exc()
            )
            logger.error(f"Error in scheduled publish: {e}")
    
    async def errors_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /errors command"""
        if update.effective_chat.id != self.admin_chat_id:
            await update.message.reply_text("❌ عذراً، هذا الأمر متاح للمدير فقط.")
            return
        
        await self._show_error_report(update, context)
    
    async def test_apis_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /test_apis command"""
        if update.effective_chat.id != self.admin_chat_id:
            await update.message.reply_text("❌ عذراً، هذا الأمر متاح للمدير فقط.")
            return
        
        await self._test_apis(update, context)
    
    async def _show_error_report(self, update: Update, context: ContextTypes.DEFAULT_TYPE, is_callback: bool = False):
        """Show detailed error report"""
        try:
            report = error_tracker.generate_error_report()
            await self._send_message(update, report, is_callback)
            
        except Exception as e:
            logger.error(f"Error showing error report: {e}")
            await self._send_message(update, "❌ حدث خطأ في عرض تقرير الأخطاء.", is_callback)
    
    async def _test_apis(self, update: Update, context: ContextTypes.DEFAULT_TYPE, is_callback: bool = False):
        """Test all APIs and show results"""
        try:
            if is_callback:
                await update.callback_query.edit_message_text("🔄 جاري اختبار APIs...")
            else:
                await update.message.reply_text("🔄 جاري اختبار APIs...")
            
            results = error_tracker.test_apis()
            
            test_text = "🔗 **نتائج اختبار APIs:**\n\n"
            
            for api_name, status in results.items():
                if 'OK' in status:
                    emoji = "✅"
                else:
                    emoji = "❌"
                test_text += f"{emoji} **{api_name}**: {status}\n"
            
            test_text += f"\n🕐 **وقت الاختبار:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            
            await self._send_message(update, test_text, is_callback)
            
        except Exception as e:
            logger.error(f"Error testing APIs: {e}")
            await self._send_message(update, "❌ حدث خطأ في اختبار APIs.", is_callback)
    
    async def run(self):
        """Run the bot"""
        logger.info("Starting Telegram Bot...")
        
        # Setup scheduler
        self.setup_scheduler()
        
        # Start the bot
        await self.application.initialize()
        await self.application.start()
        await self.application.updater.start_polling()
        
        logger.info("Bot is running...")
        
        try:
            # Keep the bot running
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("Stopping bot...")
        finally:
            # Cleanup
            if self.scheduler:
                self.scheduler.shutdown()
            await self.application.stop()
    
    async def content_plan_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /content_plan command"""
        if update.effective_chat.id != self.admin_chat_id:
            await update.message.reply_text("❌ عذراً، هذا الأمر متاح للمدير فقط.")
            return
        
        await self._show_content_calendar(update, context)
    
    async def weekly_report_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /weekly_report command"""
        if update.effective_chat.id != self.admin_chat_id:
            await update.message.reply_text("❌ عذراً، هذا الأمر متاح للمدير فقط.")
            return
        
        await self._show_weekly_report(update, context)
    
    async def _show_content_calendar(self, update: Update, context: ContextTypes.DEFAULT_TYPE, is_callback: bool = False):
        """عرض تقويم المحتوى للأيام القادمة"""
        try:
            calendar = self.content_analytics.get_content_calendar(7)  # أسبوع واحد
            
            if not calendar:
                await self._send_message(update, "❌ لا توجد بيانات لتقويم المحتوى.", is_callback)
                return
            
            calendar_text = "📅 **خطة المحتوى للأسبوع القادم:**\n\n"
            
            for day in calendar:
                keywords_preview = ', '.join(day.get('keywords', [])[:3])
                calendar_text += f"""**{day['day_name']} - {day['date']}**
🎯 الموضوع: {day['topic'][:60]}...
📂 المحور: {day['week_theme']}
🏷️ الكلمات المفتاحية: {keywords_preview}
📸 فئة الصورة: {day['image_category']}

"""
            
            # إضافة ملخص اليوم
            today_content = self.content_strategy.get_daily_content(datetime.now())
            calendar_text += f"""**موضوع اليوم:**
🎯 {today_content['topic']}
📂 {today_content['week_theme']}
📅 {today_content['month']}"""
            
            await self._send_message(update, calendar_text, is_callback)
            
        except Exception as e:
            logger.error(f"Error showing content calendar: {e}")
            await self._send_message(update, "❌ حدث خطأ في عرض تقويم المحتوى.", is_callback)
    
    async def _show_weekly_report(self, update: Update, context: ContextTypes.DEFAULT_TYPE, is_callback: bool = False):
        """عرض التقرير الأسبوعي"""
        try:
            report = self.content_analytics.get_weekly_report()
            
            report_text = f"""📋 **التقرير الأسبوعي - {report['week_start']}**

📂 **محور الأسبوع:** {report['theme']}

📊 **الإحصائيات:**
- المنشورات المنشورة: {report['posts_published']}
- متوسط التفاعل: {report['average_engagement']:.2f}

🎯 **المواضيع المغطاة:**"""
            
            topics = report.get('topics_covered', [])
            if topics:
                for i, topic in enumerate(topics[:5], 1):
                    report_text += f"\n{i}. {topic[:50]}..."
            else:
                report_text += "\nلا توجد مواضيع منشورة"
            
            keywords = report.get('keywords_used', [])
            keywords_text = ', '.join(keywords[:10]) if keywords else 'لا توجد كلمات مفتاحية'
            
            report_text += f"""

🏷️ **الكلمات المفتاحية المستخدمة:**
{keywords_text}

📈 **التوصيات:**
- واصل التركيز على {report['theme']}
- استخدم كلمات مفتاحية متنوعة
- راقب أوقات النشر للحصول على أفضل تفاعل"""
            
            await self._send_message(update, report_text, is_callback)
            
        except Exception as e:
            logger.error(f"Error showing weekly report: {e}")
            await self._send_message(update, "❌ حدث خطأ في عرض التقرير الأسبوعي.", is_callback)

def main():
    """Main function"""
    try:
        bot = TelegramFacebookBot()
        asyncio.run(bot.run())
    except Exception as e:
        logger.error(f"Error starting bot: {e}")
        raise

if __name__ == "__main__":
    main()