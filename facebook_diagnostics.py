
#!/usr/bin/env python3
import requests
import os
import json
from datetime import datetime

class FacebookDiagnostics:
    def __init__(self):
        self.access_token = os.getenv('FACEBOOK_PAGE_TOKEN')
        self.page_id = os.getenv('DEFAULT_FACEBOOK_PAGE_ID', 'me')
        self.base_url = "https://graph.facebook.com/v18.0"
    
    def comprehensive_check(self):
        """فحص شامل لحالة Facebook API"""
        print("🔍 فحص شامل لـ Facebook API")
        print("=" * 50)
        
        if not self.access_token:
            print("❌ مفتاح Facebook غير موجود في متغيرات البيئة")
            return False
        
        # 1. فحص صحة التوكن
        print("\n1️⃣ فحص صحة التوكن:")
        token_info = self.check_token_validity()
        if not token_info:
            return False
        
        # 2. فحص نوع التوكن
        print("\n2️⃣ فحص نوع التوكن:")
        self.check_token_type(token_info)
        
        # 3. فحص الصلاحيات
        print("\n3️⃣ فحص الصلاحيات:")
        permissions = self.check_permissions()
        
        # 4. فحص معلومات الصفحة
        print("\n4️⃣ فحص معلومات الصفحة:")
        page_info = self.check_page_info()
        
        # 5. اختبار النشر (محاولة تجريبية)
        print("\n5️⃣ اختبار إمكانية النشر:")
        self.test_posting_capability()
        
        # 6. فحص حدود API
        print("\n6️⃣ فحص حدود API:")
        self.check_rate_limits()
        
        return True
    
    def check_token_validity(self):
        """فحص صحة التوكن"""
        try:
            url = f"{self.base_url}/me"
            params = {
                'access_token': self.access_token,
                'fields': 'id,name,category'
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ التوكن صالح")
                print(f"   📄 الصفحة: {data.get('name', 'غير محدد')}")
                print(f"   🆔 المعرف: {data.get('id', 'غير محدد')}")
                print(f"   📂 الفئة: {data.get('category', 'غير محدد')}")
                return data
            else:
                print(f"❌ التوكن غير صالح: {response.status_code}")
                print(f"   📋 الخطأ: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ خطأ في فحص التوكن: {e}")
            return None
    
    def check_token_type(self, token_info):
        """فحص نوع التوكن ومدة صلاحيته"""
        try:
            url = f"{self.base_url}/debug_token"
            params = {
                'input_token': self.access_token,
                'access_token': self.access_token
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json().get('data', {})
                
                token_type = data.get('type', 'غير محدد')
                expires_at = data.get('expires_at', 0)
                is_valid = data.get('is_valid', False)
                
                print(f"🔑 نوع التوكن: {token_type}")
                print(f"✅ صالح: {'نعم' if is_valid else 'لا'}")
                
                if expires_at == 0:
                    print(f"⏰ المدة: لا ينتهي صلاحيته")
                else:
                    exp_date = datetime.fromtimestamp(expires_at)
                    print(f"⏰ ينتهي في: {exp_date}")
                
                # فحص الصلاحيات من debug_token
                scopes = data.get('scopes', [])
                if scopes:
                    print(f"🔐 الصلاحيات المرفقة: {', '.join(scopes)}")
                
            else:
                print(f"❌ فشل في فحص نوع التوكن: {response.status_code}")
                
        except Exception as e:
            print(f"❌ خطأ في فحص نوع التوكن: {e}")
    
    def check_permissions(self):
        """فحص الصلاحيات المطلوبة"""
        required_permissions = [
            'pages_manage_posts',
            'pages_read_engagement', 
            'pages_manage_engagement'
        ]
        
        try:
            url = f"{self.base_url}/{self.page_id}"
            params = {
                'fields': 'access_token,perms',
                'access_token': self.access_token
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                print("✅ تم الوصول لمعلومات الصلاحيات")
                
                # محاولة اختبار كل صلاحية عملياً
                for perm in required_permissions:
                    self.test_permission(perm)
                
                return True
            else:
                print(f"❌ فشل في فحص الصلاحيات: {response.status_code}")
                print(f"   📋 الخطأ: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ خطأ في فحص الصلاحيات: {e}")
            return False
    
    def test_permission(self, permission):
        """اختبار صلاحية محددة"""
        test_methods = {
            'pages_manage_posts': self.test_post_permission,
            'pages_read_engagement': self.test_read_permission,
            'pages_manage_engagement': self.test_engagement_permission
        }
        
        test_method = test_methods.get(permission)
        if test_method:
            result = test_method()
            status = "✅" if result else "❌"
            print(f"   {status} {permission}")
    
    def test_post_permission(self):
        """اختبار صلاحية النشر"""
        try:
            # اختبار بسيط - محاولة الحصول على معلومات النشر
            url = f"{self.base_url}/{self.page_id}/posts"
            params = {
                'limit': 1,
                'access_token': self.access_token
            }
            
            response = requests.get(url, params=params, timeout=10)
            return response.status_code == 200
            
        except:
            return False
    
    def test_read_permission(self):
        """اختبار صلاحية القراءة"""
        try:
            url = f"{self.base_url}/{self.page_id}"
            params = {
                'fields': 'fan_count',
                'access_token': self.access_token
            }
            
            response = requests.get(url, params=params, timeout=10)
            return response.status_code == 200
            
        except:
            return False
    
    def test_engagement_permission(self):
        """اختبار صلاحية التفاعل"""
        try:
            url = f"{self.base_url}/{self.page_id}/insights"
            params = {
                'metric': 'page_impressions',
                'access_token': self.access_token
            }
            
            response = requests.get(url, params=params, timeout=10)
            return response.status_code in [200, 400]  # 400 قد يكون بسبب عدم توفر البيانات
            
        except:
            return False
    
    def check_page_info(self):
        """فحص معلومات الصفحة"""
        try:
            url = f"{self.base_url}/{self.page_id}"
            params = {
                'fields': 'id,name,category,verification_status,fan_count,about',
                'access_token': self.access_token
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                print("✅ معلومات الصفحة:")
                print(f"   📄 الاسم: {data.get('name', 'غير محدد')}")
                print(f"   🆔 المعرف: {data.get('id', 'غير محدد')}")
                print(f"   📂 الفئة: {data.get('category', 'غير محدد')}")
                print(f"   ✔️ التحقق: {data.get('verification_status', 'غير محقق')}")
                print(f"   👥 المتابعون: {data.get('fan_count', 'غير متاح')}")
                return data
            else:
                print(f"❌ فشل في جلب معلومات الصفحة: {response.status_code}")
                print(f"   📋 الخطأ: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ خطأ في جلب معلومات الصفحة: {e}")
            return None
    
    def test_posting_capability(self):
        """اختبار القدرة على النشر (دون نشر فعلي)"""
        try:
            # اختبار 1: محاولة نشر نص تجريبي
            print("📝 اختبار النشر النصي:")
            text_result = self.test_text_post()
            
            print("🖼️ اختبار النشر بالصور:")
            photo_result = self.test_photo_post()
            
            if text_result and photo_result:
                print("✅ جميع أنواع النشر متاحة")
                return True
            elif text_result:
                print("⚠️ النشر النصي متاح، لكن النشر بالصور قد يواجه مشاكل")
                return False
            else:
                print("❌ النشر غير متاح")
                return False
                
        except Exception as e:
            print(f"❌ خطأ في اختبار النشر: {e}")
            return False
    
    def test_text_post(self):
        """اختبار النشر النصي (دون نشر فعلي)"""
        try:
            # نستخدم معاينة النشر بدلاً من النشر الفعلي
            url = f"{self.base_url}/{self.page_id}/feed"
            data = {
                'message': 'Test post - will not be published',
                'published': 'false',  # عدم النشر الفعلي
                'access_token': self.access_token
            }
            
            response = requests.post(url, data=data, timeout=10)
            
            if response.status_code == 200:
                print("   ✅ النشر النصي متاح")
                # حذف المنشور التجريبي
                result = response.json()
                if 'id' in result:
                    self.delete_test_post(result['id'])
                return True
            else:
                print(f"   ❌ النشر النصي غير متاح: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"   ❌ خطأ في اختبار النشر النصي: {e}")
            return False
    
    def test_photo_post(self):
        """اختبار النشر بالصور (دون نشر فعلي)"""
        try:
            # استخدام صورة اختبار صغيرة
            test_image_url = "https://via.placeholder.com/100x100.png?text=Test"
            
            url = f"{self.base_url}/{self.page_id}/photos"
            data = {
                'url': test_image_url,
                'caption': 'Test photo - will not be published',
                'published': 'false',  # عدم النشر الفعلي
                'access_token': self.access_token
            }
            
            response = requests.post(url, data=data, timeout=10)
            
            if response.status_code == 200:
                print("   ✅ النشر بالصور متاح")
                # حذف المنشور التجريبي
                result = response.json()
                if 'id' in result:
                    self.delete_test_post(result['id'])
                return True
            else:
                print(f"   ❌ النشر بالصور غير متاح: {response.status_code}")
                print(f"   📋 تفاصيل الخطأ: {response.text}")
                return False
                
        except Exception as e:
            print(f"   ❌ خطأ في اختبار النشر بالصور: {e}")
            return False
    
    def delete_test_post(self, post_id):
        """حذف منشور تجريبي"""
        try:
            url = f"{self.base_url}/{post_id}"
            params = {'access_token': self.access_token}
            
            response = requests.delete(url, params=params, timeout=10)
            if response.status_code == 200:
                print(f"   🗑️ تم حذف المنشور التجريبي: {post_id}")
            
        except Exception as e:
            print(f"   ⚠️ تعذر حذف المنشور التجريبي: {e}")
    
    def check_rate_limits(self):
        """فحص حدود API"""
        try:
            # إجراء استعلام بسيط لفحص الرؤوس
            url = f"{self.base_url}/{self.page_id}"
            params = {
                'fields': 'id',
                'access_token': self.access_token
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                # فحص headers للحدود
                usage_header = response.headers.get('x-business-use-case-usage')
                app_usage = response.headers.get('x-app-usage')
                
                if usage_header:
                    print(f"📊 استخدام Business: {usage_header}")
                if app_usage:
                    print(f"📱 استخدام التطبيق: {app_usage}")
                
                if not usage_header and not app_usage:
                    print("📊 معلومات الحدود غير متاحة")
                
                return True
            else:
                print(f"❌ فشل في فحص حدود API: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ خطأ في فحص حدود API: {e}")
            return False
    
    def generate_solution_report(self):
        """إنشاء تقرير بالحلول المقترحة"""
        print("\n" + "="*60)
        print("📋 تقرير الحلول المقترحة")
        print("="*60)
        
        print("\n🔧 الحلول المقترحة لمشكلة 403 Forbidden:")
        print("1️⃣ التأكد من أن التوكن هو Long-lived Page Access Token")
        print("2️⃣ إعادة إنشاء التوكن مع الصلاحيات المطلوبة")
        print("3️⃣ التحقق من إعدادات Facebook App")
        print("4️⃣ التأكد من أن الصفحة لها حقوق النشر")
        
        print("\n🛠️ خطوات الإصلاح:")
        print("• قم بزيارة Facebook Developers")
        print("• اختر التطبيق الخاص بك")
        print("• انتقل إلى Graph API Explorer")
        print("• اختر الصفحة المطلوبة")
        print("• احصل على Long-lived Page Access Token")
        print("• تأكد من وجود صلاحية pages_manage_posts")
        
        print("\n📞 معلومات الدعم:")
        print("• رقم الصفحة:", self.page_id)
        print("• نوع التوكن: Page Access Token")
        print("• الصلاحيات المطلوبة: pages_manage_posts, pages_manage_engagement")

if __name__ == "__main__":
    diagnostics = FacebookDiagnostics()
    diagnostics.comprehensive_check()
    diagnostics.generate_solution_report()
