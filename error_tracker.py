
import logging
import sqlite3
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import json
import traceback

class ErrorTracker:
    def __init__(self, db_path: str = "error_logs.db"):
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)
        self._init_database()
        
        # إعداد logger مخصص للأخطاء
        self._setup_error_logger()
    
    def _init_database(self):
        """إنشاء جدول الأخطاء في قاعدة البيانات"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS error_logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        error_type TEXT NOT NULL,
                        error_message TEXT NOT NULL,
                        error_details TEXT,
                        component TEXT NOT NULL,
                        severity TEXT NOT NULL DEFAULT 'ERROR',
                        resolved BOOLEAN DEFAULT FALSE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS api_status (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        api_name TEXT NOT NULL,
                        status TEXT NOT NULL,
                        last_check TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        error_count INTEGER DEFAULT 0,
                        last_error TEXT
                    )
                ''')
                
                conn.commit()
                self.logger.info("Error tracking database initialized")
                
        except Exception as e:
            self.logger.error(f"Error initializing error tracking database: {e}")
    
    def _setup_error_logger(self):
        """إعداد logger مخصص لحفظ الأخطاء في ملف"""
        error_logger = logging.getLogger('error_tracker')
        error_logger.setLevel(logging.ERROR)
        
        # إنشاء handler للملف
        if not os.path.exists('logs'):
            os.makedirs('logs')
            
        file_handler = logging.FileHandler('logs/error_log.txt', encoding='utf-8')
        file_handler.setLevel(logging.ERROR)
        
        # تنسيق الرسائل
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        
        error_logger.addHandler(file_handler)
        self.error_logger = error_logger
    
    def log_error(self, error_type: str, error_message: str, component: str, 
                  severity: str = 'ERROR', error_details: str = None):
        """تسجيل خطأ جديد"""
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # حفظ في قاعدة البيانات
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO error_logs 
                    (timestamp, error_type, error_message, error_details, component, severity)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (timestamp, error_type, error_message, error_details, component, severity))
                conn.commit()
            
            # حفظ في ملف الـ log
            log_message = f"[{component}] {error_type}: {error_message}"
            if error_details:
                log_message += f" | Details: {error_details}"
            
            if severity == 'CRITICAL':
                self.error_logger.critical(log_message)
            elif severity == 'ERROR':
                self.error_logger.error(log_message)
            elif severity == 'WARNING':
                self.error_logger.warning(log_message)
            
            print(f"🔴 Error logged: {error_type} in {component}")
            
        except Exception as e:
            print(f"Failed to log error: {e}")
    
    def log_api_status(self, api_name: str, status: str, error_message: str = None):
        """تسجيل حالة API"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # التحقق من وجود API في الجدول
                cursor.execute('SELECT id, error_count FROM api_status WHERE api_name = ?', (api_name,))
                result = cursor.fetchone()
                
                if result:
                    api_id, current_error_count = result
                    new_error_count = current_error_count + 1 if status == 'ERROR' else 0
                    
                    cursor.execute('''
                        UPDATE api_status 
                        SET status = ?, last_check = CURRENT_TIMESTAMP, 
                            error_count = ?, last_error = ?
                        WHERE id = ?
                    ''', (status, new_error_count, error_message, api_id))
                else:
                    error_count = 1 if status == 'ERROR' else 0
                    cursor.execute('''
                        INSERT INTO api_status (api_name, status, error_count, last_error)
                        VALUES (?, ?, ?, ?)
                    ''', (api_name, status, error_count, error_message))
                
                conn.commit()
                
        except Exception as e:
            print(f"Failed to log API status: {e}")
    
    def get_recent_errors(self, hours: int = 24) -> List[Dict]:
        """الحصول على الأخطاء الحديثة"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                since_time = (datetime.now() - timedelta(hours=hours)).strftime('%Y-%m-%d %H:%M:%S')
                
                cursor.execute('''
                    SELECT timestamp, error_type, error_message, component, severity
                    FROM error_logs 
                    WHERE timestamp >= ?
                    ORDER BY timestamp DESC
                    LIMIT 50
                ''', (since_time,))
                
                errors = []
                for row in cursor.fetchall():
                    errors.append({
                        'timestamp': row[0],
                        'error_type': row[1],
                        'error_message': row[2],
                        'component': row[3],
                        'severity': row[4]
                    })
                
                return errors
                
        except Exception as e:
            self.logger.error(f"Error getting recent errors: {e}")
            return []
    
    def get_api_status_report(self) -> Dict:
        """تقرير حالة جميع APIs"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT api_name, status, last_check, error_count, last_error
                    FROM api_status
                    ORDER BY last_check DESC
                ''')
                
                apis = {}
                for row in cursor.fetchall():
                    apis[row[0]] = {
                        'status': row[1],
                        'last_check': row[2],
                        'error_count': row[3],
                        'last_error': row[4]
                    }
                
                return apis
                
        except Exception as e:
            self.logger.error(f"Error getting API status: {e}")
            return {}
    
    def get_error_summary(self) -> Dict:
        """ملخص الأخطاء"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # إجمالي الأخطاء
                cursor.execute('SELECT COUNT(*) FROM error_logs')
                total_errors = cursor.fetchone()[0]
                
                # أخطاء اليوم
                today = datetime.now().strftime('%Y-%m-%d')
                cursor.execute('SELECT COUNT(*) FROM error_logs WHERE timestamp >= ?', (today,))
                today_errors = cursor.fetchone()[0]
                
                # أخطاء حسب النوع
                cursor.execute('''
                    SELECT component, COUNT(*) as count
                    FROM error_logs
                    WHERE timestamp >= ?
                    GROUP BY component
                    ORDER BY count DESC
                ''', (today,))
                
                component_errors = dict(cursor.fetchall())
                
                # أخطاء حسب الشدة
                cursor.execute('''
                    SELECT severity, COUNT(*) as count
                    FROM error_logs
                    WHERE timestamp >= ?
                    GROUP BY severity
                ''', (today,))
                
                severity_errors = dict(cursor.fetchall())
                
                return {
                    'total_errors': total_errors,
                    'today_errors': today_errors,
                    'component_errors': component_errors,
                    'severity_errors': severity_errors
                }
                
        except Exception as e:
            self.logger.error(f"Error getting error summary: {e}")
            return {}
    
    def generate_error_report(self) -> str:
        """إنشاء تقرير شامل للأخطاء"""
        try:
            summary = self.get_error_summary()
            recent_errors = self.get_recent_errors(24)
            api_status = self.get_api_status_report()
            
            report = f"""
📊 **تقرير الأخطاء - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}**

## ملخص الأخطاء:
- إجمالي الأخطاء: {summary.get('total_errors', 0)}
- أخطاء اليوم: {summary.get('today_errors', 0)}

## الأخطاء حسب المكون:
"""
            
            for component, count in summary.get('component_errors', {}).items():
                report += f"- {component}: {count} خطأ\n"
            
            report += "\n## الأخطاء حسب الشدة:\n"
            for severity, count in summary.get('severity_errors', {}).items():
                emoji = "🔴" if severity == "CRITICAL" else "🟠" if severity == "ERROR" else "🟡"
                report += f"- {emoji} {severity}: {count}\n"
            
            report += "\n## حالة APIs:\n"
            for api_name, status in api_status.items():
                status_emoji = "✅" if status['status'] == 'OK' else "❌"
                report += f"- {status_emoji} {api_name}: {status['status']} (أخطاء: {status['error_count']})\n"
            
            report += f"\n## آخر 10 أخطاء:\n"
            for error in recent_errors[:10]:
                timestamp = error['timestamp']
                severity_emoji = "🔴" if error['severity'] == "CRITICAL" else "🟠" if error['severity'] == "ERROR" else "🟡"
                report += f"- {severity_emoji} [{timestamp}] {error['component']}: {error['error_type']}\n"
            
            return report
            
        except Exception as e:
            return f"خطأ في إنشاء التقرير: {str(e)}"
    
    def test_apis(self) -> Dict:
        """اختبار حالة جميع APIs"""
        results = {}
        
        # اختبار NewsAPI
        try:
            import requests
            api_key = os.getenv('NEWSAPI_KEY')
            if api_key:
                response = requests.get(f"https://newsapi.org/v2/everything?q=test&apiKey={api_key}", timeout=10)
                if response.status_code == 200:
                    results['NewsAPI'] = 'OK'
                    self.log_api_status('NewsAPI', 'OK')
                else:
                    results['NewsAPI'] = f'ERROR: {response.status_code}'
                    self.log_api_status('NewsAPI', 'ERROR', f"HTTP {response.status_code}")
            else:
                results['NewsAPI'] = 'ERROR: No API key'
                self.log_api_status('NewsAPI', 'ERROR', 'No API key found')
        except Exception as e:
            results['NewsAPI'] = f'ERROR: {str(e)}'
            self.log_api_status('NewsAPI', 'ERROR', str(e))
        
        # اختبار Gemini API
        try:
            import requests
            api_key = os.getenv('GEMINI_API_KEY')
            if api_key:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
                payload = {
                    "contents": [{"parts": [{"text": "test"}]}]
                }
                response = requests.post(url, json=payload, timeout=10)
                if response.status_code == 200:
                    results['Gemini'] = 'OK'
                    self.log_api_status('Gemini', 'OK')
                else:
                    results['Gemini'] = f'ERROR: {response.status_code}'
                    self.log_api_status('Gemini', 'ERROR', f"HTTP {response.status_code}")
            else:
                results['Gemini'] = 'ERROR: No API key'
                self.log_api_status('Gemini', 'ERROR', 'No API key found')
        except Exception as e:
            results['Gemini'] = f'ERROR: {str(e)}'
            self.log_api_status('Gemini', 'ERROR', str(e))
        
        # اختبار Unsplash API
        try:
            import requests
            api_key = os.getenv('UNSPLASH_API_KEY')
            if api_key:
                headers = {'Authorization': f'Client-ID {api_key}'}
                response = requests.get("https://api.unsplash.com/photos/random", headers=headers, timeout=10)
                if response.status_code == 200:
                    results['Unsplash'] = 'OK'
                    self.log_api_status('Unsplash', 'OK')
                else:
                    results['Unsplash'] = f'ERROR: {response.status_code}'
                    self.log_api_status('Unsplash', 'ERROR', f"HTTP {response.status_code}")
            else:
                results['Unsplash'] = 'ERROR: No API key'
                self.log_api_status('Unsplash', 'ERROR', 'No API key found')
        except Exception as e:
            results['Unsplash'] = f'ERROR: {str(e)}'
            self.log_api_status('Unsplash', 'ERROR', str(e))
        
        # اختبار Facebook API
        try:
            import requests
            token = os.getenv('FACEBOOK_PAGE_TOKEN')
            if token:
                response = requests.get(f"https://graph.facebook.com/me?access_token={token}", timeout=10)
                if response.status_code == 200:
                    results['Facebook'] = 'OK'
                    self.log_api_status('Facebook', 'OK')
                else:
                    results['Facebook'] = f'ERROR: {response.status_code}'
                    self.log_api_status('Facebook', 'ERROR', f"HTTP {response.status_code}")
            else:
                results['Facebook'] = 'ERROR: No API token'
                self.log_api_status('Facebook', 'ERROR', 'No API token found')
        except Exception as e:
            results['Facebook'] = f'ERROR: {str(e)}'
            self.log_api_status('Facebook', 'ERROR', str(e))
        
        return results

# مثيل عام لاستخدامه في التطبيق
error_tracker = ErrorTracker()
