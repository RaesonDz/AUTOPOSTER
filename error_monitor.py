
#!/usr/bin/env python3
"""
مراقب الأخطاء المباشر للبوت
يمكن تشغيله بشكل منفصل لمراقبة الأخطاء
"""

import time
import os
from datetime import datetime
from error_tracker import error_tracker

def monitor_errors():
    """مراقب الأخطاء المباشر"""
    print("🔍 بدء مراقب الأخطاء...")
    print("=" * 50)
    
    last_check = datetime.now()
    
    while True:
        try:
            # التحقق من الأخطاء الجديدة
            recent_errors = error_tracker.get_recent_errors(1)  # آخر ساعة
            
            if recent_errors:
                print(f"\n⚠️  تم العثور على {len(recent_errors)} خطأ جديد:")
                print("-" * 30)
                
                for error in recent_errors[-5:]:  # آخر 5 أخطاء
                    timestamp = error['timestamp']
                    severity = error['severity']
                    component = error['component']
                    error_type = error['error_type']
                    message = error['error_message']
                    
                    severity_emoji = {
                        'CRITICAL': '🔴',
                        'ERROR': '🟠', 
                        'WARNING': '🟡'
                    }.get(severity, '⚪')
                    
                    print(f"{severity_emoji} [{timestamp}] {component}")
                    print(f"   النوع: {error_type}")
                    print(f"   الرسالة: {message[:100]}...")
                    print()
            
            # اختبار APIs كل 30 دقيقة
            current_time = datetime.now()
            if (current_time - last_check).total_seconds() > 1800:  # 30 دقيقة
                print("🔗 اختبار APIs...")
                api_results = error_tracker.test_apis()
                
                failed_apis = [api for api, status in api_results.items() if 'ERROR' in status]
                if failed_apis:
                    print(f"❌ APIs فاشلة: {', '.join(failed_apis)}")
                else:
                    print("✅ جميع APIs تعمل بشكل صحيح")
                
                last_check = current_time
            
            # عرض إحصائيات سريعة
            summary = error_tracker.get_error_summary()
            if summary.get('today_errors', 0) > 0:
                print(f"\n📊 أخطاء اليوم: {summary['today_errors']}")
            
            time.sleep(60)  # فحص كل دقيقة
            
        except KeyboardInterrupt:
            print("\n🛑 تم إيقاف المراقب")
            break
        except Exception as e:
            print(f"❌ خطأ في المراقب: {e}")
            time.sleep(30)

def show_current_status():
    """عرض الحالة الحالية"""
    print("📊 **حالة النظام الحالية**")
    print("=" * 40)
    
    # ملخص الأخطاء
    summary = error_tracker.get_error_summary()
    print(f"إجمالي الأخطاء: {summary.get('total_errors', 0)}")
    print(f"أخطاء اليوم: {summary.get('today_errors', 0)}")
    
    # حالة APIs
    print("\n🔗 **حالة APIs:**")
    api_status = error_tracker.get_api_status_report()
    for api_name, status in api_status.items():
        status_emoji = "✅" if status['status'] == 'OK' else "❌"
        print(f"{status_emoji} {api_name}: {status['status']}")
    
    # آخر الأخطاء
    print("\n⚠️  **آخر 5 أخطاء:**")
    recent_errors = error_tracker.get_recent_errors(24)
    for error in recent_errors[:5]:
        print(f"- [{error['timestamp']}] {error['component']}: {error['error_type']}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "status":
        show_current_status()
    else:
        monitor_errors()
