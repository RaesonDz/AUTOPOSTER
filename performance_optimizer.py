
import os
import logging
import sqlite3
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

class PerformanceOptimizer:
    def __init__(self):
        self.log_file = "logs/performance.log"
        self.setup_logging()

    def setup_logging(self):
        """إعداد نظام اللوغ للأداء"""
        if not os.path.exists('logs'):
            os.makedirs('logs')
        
        logging.basicConfig(
            filename=self.log_file,
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            encoding='utf-8'
        )

    def optimize_databases(self):
        """تحسين قواعد البيانات"""
        databases = ['articles.db', 'content_analytics.db', 'error_logs.db']
        optimized = []
        
        for db_name in databases:
            if os.path.exists(db_name):
                try:
                    conn = sqlite3.connect(db_name)
                    cursor = conn.cursor()
                    
                    # تحسين البيانات
                    cursor.execute("VACUUM;")
                    cursor.execute("REINDEX;")
                    
                    # إحصائيات محدثة
                    cursor.execute("ANALYZE;")
                    
                    conn.commit()
                    conn.close()
                    
                    optimized.append(db_name)
                    logger.info(f"Database optimized: {db_name}")
                    
                except Exception as e:
                    logger.error(f"Error optimizing {db_name}: {e}")
        
        return optimized

    def cleanup_old_logs(self, days_to_keep=30):
        """تنظيف الملفات القديمة"""
        cleaned_files = []
        log_dir = "logs"
        
        if not os.path.exists(log_dir):
            return cleaned_files
        
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        
        for filename in os.listdir(log_dir):
            filepath = os.path.join(log_dir, filename)
            
            if os.path.isfile(filepath):
                file_time = datetime.fromtimestamp(os.path.getctime(filepath))
                
                if file_time < cutoff_date:
                    try:
                        os.remove(filepath)
                        cleaned_files.append(filename)
                        logger.info(f"Removed old log file: {filename}")
                    except Exception as e:
                        logger.error(f"Error removing {filename}: {e}")
        
        return cleaned_files

    def optimize_memory_usage(self):
        """تحسين استخدام الذاكرة"""
        optimizations = []
        
        try:
            # تنظيف المتغيرات غير المستخدمة
            import gc
            collected = gc.collect()
            optimizations.append(f"Garbage collected: {collected} objects")
            
            # إحصائيات الذاكرة
            try:
                import psutil
                process = psutil.Process()
                memory_info = process.memory_info()
                optimizations.append(f"Memory usage: {memory_info.rss / 1024 / 1024:.2f} MB")
            except ImportError:
                optimizations.append("psutil not available for memory stats")
            
        except Exception as e:
            logger.error(f"Error in memory optimization: {e}")
            optimizations.append(f"Memory optimization failed: {e}")
        
        return optimizations

    def check_disk_space(self):
        """فحص مساحة القرص المتاحة"""
        try:
            import shutil
            total, used, free = shutil.disk_usage("/")
            
            free_mb = free / (1024 * 1024)
            total_mb = total / (1024 * 1024)
            used_percent = (used / total) * 100
            
            return {
                'free_space_mb': round(free_mb, 2),
                'total_space_mb': round(total_mb, 2),
                'used_percent': round(used_percent, 2),
                'status': 'good' if free_mb > 1024 else 'low'  # أقل من 1GB
            }
        except Exception as e:
            logger.error(f"Error checking disk space: {e}")
            return {'status': 'error', 'message': str(e)}

    def generate_performance_report(self):
        """إنشاء تقرير الأداء"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'database_optimization': self.optimize_databases(),
            'memory_optimization': self.optimize_memory_usage(),
            'disk_space': self.check_disk_space(),
            'cleaned_logs': self.cleanup_old_logs()
        }
        
        # حفظ التقرير
        report_file = f"logs/performance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            report['report_saved'] = report_file
        except Exception as e:
            logger.error(f"Error saving performance report: {e}")
            report['report_error'] = str(e)
        
        return report

    def run_optimization(self):
        """تشغيل التحسينات"""
        print("🚀 بدء تحسين أداء النظام...")
        print("=" * 50)
        
        report = self.generate_performance_report()
        
        print("📊 نتائج التحسين:")
        print(f"🗄️ قواعد البيانات المحسّنة: {len(report['database_optimization'])}")
        print(f"🧹 ملفات اللوغ المحذوفة: {len(report['cleaned_logs'])}")
        print(f"💾 حالة الذاكرة: {len(report['memory_optimization'])} تحسين")
        
        disk_info = report['disk_space']
        if disk_info.get('status') == 'good':
            print(f"💿 مساحة القرص: {disk_info['free_space_mb']:.2f} MB متاحة")
        else:
            print(f"⚠️ مساحة القرص منخفضة: {disk_info.get('free_space_mb', 0):.2f} MB")
        
        if 'report_saved' in report:
            print(f"📄 تم حفظ التقرير: {report['report_saved']}")
        
        print("✅ انتهى التحسين بنجاح!")
        
        return report

if __name__ == "__main__":
    optimizer = PerformanceOptimizer()
    optimizer.run_optimization()
