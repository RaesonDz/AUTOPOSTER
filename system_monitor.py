
import logging
import traceback
import os
import sys
from datetime import datetime
from typing import Dict, List
import sqlite3
from error_tracker import error_tracker

# إعداد اللوغ
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/system_monitor.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class SystemMonitor:
    def __init__(self):
        self.ensure_directories()
        
    def ensure_directories(self):
        """التأكد من وجود المجلدات المطلوبة"""
        directories = ['logs', 'data', 'backup']
        for directory in directories:
            if not os.path.exists(directory):
                os.makedirs(directory)
                logger.info(f"Created directory: {directory}")

    def check_environment_variables(self) -> Dict:
        """فحص متغيرات البيئة المطلوبة"""
        required_vars = [
            'TELEGRAM_BOT_TOKEN',
            'ADMIN_CHAT_ID',
            'NEWSAPI_KEY',
            'GEMINI_API_KEY',
            'UNSPLASH_ACCESS_KEY',
            'FACEBOOK_PAGE_ACCESS_TOKEN',
            'FACEBOOK_PAGE_ID'
        ]
        
        results = {}
        missing_vars = []
        
        for var in required_vars:
            value = os.getenv(var)
            if value:
                results[var] = "✅ موجود"
            else:
                results[var] = "❌ مفقود"
                missing_vars.append(var)
        
        if missing_vars:
            logger.warning(f"Missing environment variables: {missing_vars}")
        
        return results

    def check_database_integrity(self) -> Dict:
        """فحص سلامة قواعد البيانات"""
        databases = [
            'articles.db',
            'content_analytics.db',
            'error_logs.db'
        ]
        
        results = {}
        
        for db_name in databases:
            try:
                if os.path.exists(db_name):
                    conn = sqlite3.connect(db_name)
                    cursor = conn.cursor()
                    cursor.execute("PRAGMA integrity_check;")
                    result = cursor.fetchone()[0]
                    conn.close()
                    
                    if result == "ok":
                        results[db_name] = "✅ سليمة"
                    else:
                        results[db_name] = f"❌ خطأ: {result}"
                else:
                    results[db_name] = "⚠️ غير موجودة"
            except Exception as e:
                results[db_name] = f"❌ خطأ: {str(e)}"
                logger.error(f"Database check failed for {db_name}: {e}")
        
        return results

    def check_file_permissions(self) -> Dict:
        """فحص صلاحيات الملفات"""
        critical_files = [
            'bot.py',
            'storage.py',
            'fb_publisher.py',
            'news_fetcher.py',
            'image_generator.py'
        ]
        
        results = {}
        
        for file_name in critical_files:
            try:
                if os.path.exists(file_name):
                    if os.access(file_name, os.R_OK):
                        results[file_name] = "✅ قابل للقراءة"
                    else:
                        results[file_name] = "❌ غير قابل للقراءة"
                else:
                    results[file_name] = "❌ غير موجود"
            except Exception as e:
                results[file_name] = f"❌ خطأ: {str(e)}"
        
        return results

    def memory_usage_check(self) -> Dict:
        """فحص استخدام الذاكرة"""
        try:
            import psutil
            memory = psutil.virtual_memory()
            
            return {
                'total_memory': f"{memory.total / (1024**3):.2f} GB",
                'available_memory': f"{memory.available / (1024**3):.2f} GB",
                'memory_percent': f"{memory.percent}%",
                'status': "✅ طبيعي" if memory.percent < 80 else "⚠️ مرتفع"
            }
        except ImportError:
            return {'status': '⚠️ psutil غير مثبت'}
        except Exception as e:
            return {'status': f'❌ خطأ: {str(e)}'}

    def disk_space_check(self) -> Dict:
        """فحص مساحة القرص"""
        try:
            import shutil
            total, used, free = shutil.disk_usage("/")
            
            free_gb = free / (1024**3)
            total_gb = total / (1024**3)
            used_percent = (used / total) * 100
            
            return {
                'total_space': f"{total_gb:.2f} GB",
                'free_space': f"{free_gb:.2f} GB",
                'used_percent': f"{used_percent:.1f}%",
                'status': "✅ كافية" if free_gb > 1 else "⚠️ منخفضة"
            }
        except Exception as e:
            return {'status': f'❌ خطأ: {str(e)}'}

    def network_connectivity_check(self) -> Dict:
        """فحص الاتصال بالشبكة"""
        import requests
        
        endpoints = {
            'Google': 'https://www.google.com',
            'NewsAPI': 'https://newsapi.org',
            'Unsplash': 'https://api.unsplash.com',
            'Facebook': 'https://graph.facebook.com'
        }
        
        results = {}
        
        for name, url in endpoints.items():
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    results[name] = "✅ متصل"
                else:
                    results[name] = f"⚠️ رمز الاستجابة: {response.status_code}"
            except requests.exceptions.Timeout:
                results[name] = "❌ انتهت مهلة الاتصال"
            except requests.exceptions.ConnectionError:
                results[name] = "❌ خطأ في الاتصال"
            except Exception as e:
                results[name] = f"❌ خطأ: {str(e)[:50]}"
        
        return results

    def generate_comprehensive_report(self) -> str:
        """إنشاء تقرير شامل للنظام"""
        report = []
        
        report.append("🔍 تقرير النظام الشامل")
        report.append("=" * 50)
        report.append(f"⏰ التاريخ والوقت: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # فحص متغيرات البيئة
        report.append("🔐 متغيرات البيئة:")
        env_results = self.check_environment_variables()
        for var, status in env_results.items():
            report.append(f"   {var}: {status}")
        report.append("")
        
        # فحص قواعد البيانات
        report.append("🗄️ قواعد البيانات:")
        db_results = self.check_database_integrity()
        for db, status in db_results.items():
            report.append(f"   {db}: {status}")
        report.append("")
        
        # فحص الملفات
        report.append("📁 الملفات الأساسية:")
        file_results = self.check_file_permissions()
        for file, status in file_results.items():
            report.append(f"   {file}: {status}")
        report.append("")
        
        # فحص الذاكرة
        report.append("💾 الذاكرة:")
        memory_results = self.memory_usage_check()
        for key, value in memory_results.items():
            report.append(f"   {key}: {value}")
        report.append("")
        
        # فحص مساحة القرص
        report.append("💿 مساحة القرص:")
        disk_results = self.disk_space_check()
        for key, value in disk_results.items():
            report.append(f"   {key}: {value}")
        report.append("")
        
        # فحص الشبكة
        report.append("🌐 الاتصال بالشبكة:")
        network_results = self.network_connectivity_check()
        for service, status in network_results.items():
            report.append(f"   {service}: {status}")
        report.append("")
        
        # فحص APIs
        report.append("🔗 حالة APIs:")
        api_results = error_tracker.test_apis()
        for api, status in api_results.items():
            report.append(f"   {api}: {status}")
        report.append("")
        
        # أخطاء حديثة
        report.append("🚨 آخر الأخطاء:")
        recent_errors = error_tracker.get_recent_errors(5)
        if recent_errors:
            for error in recent_errors:
                message = error.get('error_message', error.get('message', 'No message'))
                report.append(f"   - {error['error_type']}: {message[:50]}...")
        else:
            report.append("   لا توجد أخطاء حديثة")
        
        return "\n".join(report)

    def fix_common_issues(self) -> List[str]:
        """إصلاح المشاكل الشائعة تلقائياً"""
        fixes_applied = []
        
        try:
            # إنشاء المجلدات المفقودة
            self.ensure_directories()
            fixes_applied.append("✅ تم إنشاء المجلدات المطلوبة")
            
            # إنشاء ملفات اللوغ إذا لم تكن موجودة
            log_files = ['logs/error_log.txt', 'logs/system_monitor.log']
            for log_file in log_files:
                if not os.path.exists(log_file):
                    with open(log_file, 'w', encoding='utf-8') as f:
                        f.write(f"# Log file created on {datetime.now()}\n")
                    fixes_applied.append(f"✅ تم إنشاء ملف اللوغ: {log_file}")
            
            # تنظيف ملفات اللوغ الكبيرة
            for log_file in log_files:
                if os.path.exists(log_file) and os.path.getsize(log_file) > 10 * 1024 * 1024:  # 10MB
                    # حفظ آخر 1000 سطر فقط
                    with open(log_file, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                    
                    if len(lines) > 1000:
                        with open(log_file, 'w', encoding='utf-8') as f:
                            f.writelines(lines[-1000:])
                        fixes_applied.append(f"✅ تم تنظيف ملف اللوغ: {log_file}")
            
        except Exception as e:
            logger.error(f"Error in fix_common_issues: {e}")
            fixes_applied.append(f"❌ خطأ في الإصلاح: {str(e)}")
        
        return fixes_applied

def main():
    """الدالة الرئيسية"""
    monitor = SystemMonitor()
    
    print("🔍 بدء الفحص الشامل للنظام...")
    print("=" * 60)
    
    # إصلاح المشاكل الشائعة
    fixes = monitor.fix_common_issues()
    if fixes:
        print("🔧 الإصلاحات المطبقة:")
        for fix in fixes:
            print(f"   {fix}")
        print()
    
    # إنشاء التقرير الشامل
    report = monitor.generate_comprehensive_report()
    print(report)
    
    # حفظ التقرير في ملف
    try:
        report_filename = f"logs/system_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(report_filename, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\n📄 تم حفظ التقرير في: {report_filename}")
    except Exception as e:
        print(f"❌ خطأ في حفظ التقرير: {e}")

if __name__ == "__main__":
    main()
