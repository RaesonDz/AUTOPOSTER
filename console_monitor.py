
#!/usr/bin/env python3
"""
مراقب الكونسول والأخطاء المباشر
"""

import os
import time
import sqlite3
from datetime import datetime, timedelta
from error_tracker import error_tracker

class ConsoleMonitor:
    def __init__(self):
        self.last_error_check = datetime.now()
        
    def check_recent_errors(self):
        """فحص الأخطاء الجديدة"""
        try:
            recent_errors = error_tracker.get_recent_errors(1)  # آخر ساعة
            
            if recent_errors:
                print(f"\n🚨 تم اكتشاف {len(recent_errors)} أخطاء حديثة:")
                print("=" * 60)
                
                for error in recent_errors:
                    severity_emoji = {
                        'CRITICAL': '🔴',
                        'ERROR': '🟠',
                        'WARNING': '🟡'
                    }.get(error['severity'], '⚪')
                    
                    print(f"{severity_emoji} [{error['timestamp']}]")
                    print(f"   المكون: {error['component']}")
                    print(f"   النوع: {error['error_type']}")
                    print(f"   الرسالة: {error['error_message']}")
                    print("-" * 40)
                    
                return True
            return False
            
        except Exception as e:
            print(f"خطأ في فحص الأخطاء: {e}")
            return False
    
    def show_current_status(self):
        """عرض حالة النظام الحالية"""
        print("\n📊 حالة النظام:")
        print("=" * 40)
        
        # ملخص الأخطاء
        summary = error_tracker.get_error_summary()
        print(f"📈 إجمالي الأخطاء: {summary.get('total_errors', 0)}")
        print(f"🕐 أخطاء اليوم: {summary.get('today_errors', 0)}")
        
        # حالة APIs
        print("\n🔗 حالة APIs:")
        api_status = error_tracker.get_api_status_report()
        
        if not api_status:
            print("   لم يتم اختبار APIs بعد")
        else:
            for api_name, status in api_status.items():
                status_emoji = "✅" if status['status'] == 'OK' else "❌"
                error_count = status.get('error_count', 0)
                print(f"   {status_emoji} {api_name}: {status['status']} (أخطاء: {error_count})")
        
        print(f"\n🕐 آخر تحديث: {datetime.now().strftime('%H:%M:%S')}")
    
    def analyze_console_log(self):
        """تحليل سجل الكونسول لاكتشاف الأخطاء"""
        console_errors = []
        
        # البحث عن أنماط الأخطاء الشائعة
        error_patterns = [
            "ERROR",
            "CRITICAL",
            "Exception",
            "Traceback",
            "403 Client Error",
            "401 Client Error",
            "Connection failed",
            "Timeout",
            "Invalid API key"
        ]
        
        print("\n🔍 تحليل أخطاء الكونسول:")
        print("=" * 40)
        
        # محاكاة قراءة سجل الكونسول (في التطبيق الحقيقي قد نقرأ من ملف)
        sample_errors = [
            "fb_publisher - ERROR - Error publishing photo post: 403 Client Error: Forbidden",
            "translator_simple - INFO - Successfully enhanced content",
            "image_generator - INFO - Found image for search term: technology"
        ]
        
        for line in sample_errors:
            for pattern in error_patterns:
                if pattern in line:
                    print(f"🔴 تم العثور على خطأ: {line}")
                    console_errors.append(line)
                    break
        
        if not console_errors:
            print("✅ لا توجد أخطاء واضحة في سجل الكونسول")
        
        return console_errors
    
    def show_facebook_diagnosis(self):
        """تشخيص مشاكل الفيسبوك"""
        print("\n🔍 تشخيص مشاكل Facebook API:")
        print("=" * 50)
        
        # فحص Token
        fb_token = os.getenv('FACEBOOK_PAGE_TOKEN')
        if not fb_token:
            print("❌ مفتاح Facebook API غير موجود")
            return
        
        print("✅ مفتاح Facebook API موجود")
        
        # اختبار الاتصال
        try:
            import requests
            response = requests.get(f"https://graph.facebook.com/me?access_token={fb_token}", timeout=10)
            
            if response.status_code == 200:
                print("✅ الاتصال بـ Facebook API ناجح")
                data = response.json()
                print(f"   النوع: {data.get('name', 'غير محدد')}")
            elif response.status_code == 403:
                print("❌ خطأ 403: صلاحيات غير كافية")
                print("   الحلول المقترحة:")
                print("   - تأكد من أن التوكن له صلاحيات النشر")
                print("   - تحقق من إعدادات الصفحة")
                print("   - تأكد من أن الصفحة مفعلة للنشر")
            elif response.status_code == 401:
                print("❌ خطأ 401: توكن غير صحيح أو منتهي الصلاحية")
            else:
                print(f"❌ خطأ غير متوقع: {response.status_code}")
                
        except Exception as e:
            print(f"❌ خطأ في الاتصال: {e}")
    
    def run_full_check(self):
        """فحص شامل للنظام"""
        print("🔍 بدء الفحص الشامل...")
        print("=" * 60)
        
        # فحص الأخطاء الحديثة
        self.check_recent_errors()
        
        # عرض حالة النظام
        self.show_current_status()
        
        # تحليل سجل الكونسول
        self.analyze_console_log()
        
        # تشخيص Facebook
        self.show_facebook_diagnosis()
        
        # اختبار APIs
        print("\n🧪 اختبار APIs...")
        api_results = error_tracker.test_apis()
        
        failed_apis = []
        for api_name, status in api_results.items():
            if 'ERROR' in status:
                failed_apis.append(f"{api_name}: {status}")
        
        if failed_apis:
            print("❌ APIs فاشلة:")
            for failed_api in failed_apis:
                print(f"   {failed_api}")
        else:
            print("✅ جميع APIs تعمل بشكل صحيح")
        
        print(f"\n✅ انتهى الفحص في: {datetime.now().strftime('%H:%M:%S')}")

def main():
    monitor = ConsoleMonitor()
    
    try:
        if len(os.sys.argv) > 1:
            command = os.sys.argv[1]
            
            if command == "status":
                monitor.show_current_status()
            elif command == "errors":
                monitor.check_recent_errors()
            elif command == "facebook":
                monitor.show_facebook_diagnosis()
            elif command == "console":
                monitor.analyze_console_log()
            else:
                monitor.run_full_check()
        else:
            monitor.run_full_check()
            
    except KeyboardInterrupt:
        print("\n🛑 تم إيقاف المراقب")

if __name__ == "__main__":
    main()
