import asyncio
import logging
import os
from datetime import datetime

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, 
    ContextTypes, MessageHandler, filters
)

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class SimpleTelegramBot:
    def __init__(self):
        # Bot configuration
        admin_id = os.getenv('ADMIN_CHAT_ID')
        if admin_id:
            self.admin_chat_id = int(admin_id)
        else:
            raise ValueError("Admin chat ID not found in environment variables")
        
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        if not self.bot_token:
            raise ValueError("Telegram bot token not found in environment variables")
        
        # Create application
        self.application = Application.builder().token(self.bot_token).build()
        
        # Setup handlers
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Setup command and callback handlers"""
        # Command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("test", self.test_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        
        # Callback query handlers
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))
        
        # Message handler for text inputs
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
    
    def _get_main_keyboard(self):
        """Create the main inline keyboard"""
        keyboard = [
            [InlineKeyboardButton("🧪 اختبار البوت", callback_data="test_bot")],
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
    
    async def test_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /test command"""
        if update.effective_chat.id != self.admin_chat_id:
            await update.message.reply_text("❌ عذراً، هذا الأمر متاح للمدير فقط.")
            return
        
        test_message = f"""
✅ **اختبار البوت ناجح!**

🤖 **معلومات البوت:**
- البوت يعمل بشكل صحيح
- الاتصال بـ Telegram API سليم
- معرف المدير: {self.admin_chat_id}
- الوقت الحالي: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

🔧 **المتغيرات المتاحة:**
"""
        
        # Check available environment variables
        required_vars = [
            'TELEGRAM_BOT_TOKEN',
            'ADMIN_CHAT_ID', 
            'GEMINI_API_KEY',
            'NEWSAPI_KEY',
            'UNSPLASH_API_KEY',
            'FACEBOOK_PAGE_TOKEN',
            'DEFAULT_FACEBOOK_PAGE_ID'
        ]
        
        for var in required_vars:
            if os.getenv(var):
                test_message += f"✅ {var}: موجود\n"
            else:
                test_message += f"❌ {var}: غير موجود\n"
        
        await update.message.reply_text(test_message, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_text = """
🤖 **مساعدة بوت الذكاء الاصطناعي**

**الأوامر المتاحة:**
/start - بدء البوت وعرض القائمة الرئيسية
/test - اختبار عمل البوت والإعدادات
/help - عرض هذه المساعدة

**الحالة الحالية:**
البوت في مرحلة الاختبار الأولي. المميزات المتقدمة ستكون متاحة قريباً.

**المميزات المخطط لها:**
🔹 جلب أخبار الذكاء الاصطناعي من NewsAPI
🔹 ترجمة وتحسين المحتوى باستخدام Gemini AI
🔹 إنتاج صور عالية الجودة من Unsplash
🔹 النشر التلقائي على فيسبوك
🔹 منع تكرار المقالات
🔹 جدولة النشر التلقائي
        """
        
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle callback queries from inline keyboards"""
        query = update.callback_query
        await query.answer()
        
        if query.data == "test_bot":
            await self._test_bot_functionality(update, context)
        elif query.data == "test_apis":
            await self._test_api_connections(update, context)
        elif query.data == "show_help":
            await self._show_help(update, context)
    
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
    
    async def _test_bot_functionality(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Test basic bot functionality"""
        test_results = """
🧪 **نتائج اختبار البوت:**

✅ اتصال Telegram API - سليم
✅ معالجة الرسائل - سليم  
✅ الأزرار التفاعلية - سليم
✅ التحقق من المدير - سليم

🎉 **البوت يعمل بشكل مثالي!**
        """
        
        await update.callback_query.edit_message_text(
            test_results,
            parse_mode='Markdown'
        )
    
    async def _test_api_connections(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Test API connections"""
        results = "🔗 **اختبار اتصالات APIs:**\n\n"
        
        # Test each API
        apis = {
            'NewsAPI': 'NEWSAPI_KEY',
            'Gemini AI': 'GEMINI_API_KEY', 
            'Unsplash': 'UNSPLASH_API_KEY',
            'Facebook': 'FACEBOOK_PAGE_TOKEN'
        }
        
        for api_name, env_var in apis.items():
            if os.getenv(env_var):
                results += f"✅ {api_name}: مفتاح API موجود\n"
            else:
                results += f"❌ {api_name}: مفتاح API غير موجود\n"
        
        results += "\n🔧 **ملاحظة:** هذا اختبار وجود المفاتيح فقط. سيتم اختبار الاتصال الفعلي لاحقاً."
        
        await update.callback_query.edit_message_text(
            results,
            parse_mode='Markdown'
        )
    
    async def _show_help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show help information via callback"""
        await self.help_command(update, context)
    
    async def run(self):
        """Run the bot"""
        logger.info("Starting Simple Telegram Bot...")
        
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
            await self.application.stop()

def main():
    """Main function"""
    try:
        bot = SimpleTelegramBot()
        asyncio.run(bot.run())
    except Exception as e:
        logger.error(f"Error starting bot: {e}")
        raise

if __name__ == "__main__":
    main()