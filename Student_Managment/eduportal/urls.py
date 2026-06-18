from django.contrib import admin as django_admin 
from django.urls import path

# Images Configuration
from django.conf import settings
from django.conf.urls.static import static

# Import all views
# 👉 FIXED: Added admin_logout to the very end of this import line
from admi.views import main_gateway, admin_login, admin_register, admin_home, admin_students, admin_student_detail, admin_payments, admin_logout, admin_teachers
from student.views import student_login, student_register, student_home, student_logout, apply_leave, student_profile
from teacher.views import teacher_login, teacher_register, teacher_home, teacher_students, stud_attendance, manage_student_leaves

# 👉 FIXED: Added admin_teachers to this list
urlpatterns = [
    # Gateway
    path('', main_gateway, name='main_gateway'),

    # Django Backstage Database -> Access at http://127.0.0.1:8000/django-admin/
    path('django-admin/', django_admin.site.urls), 
    
    # Admin (Principal) Routes
    path('admin-login/', admin_login, name='admin_login'),
    path('admin-register/', admin_register, name='admin_register'),
    path('admin-portal/', admin_home, name='admin_home'),
    path('admin-portal/students/', admin_students, name='admin_students'),
    path('admin-portal/student/<int:student_id>/', admin_student_detail, name='admin_student_detail'),
    path('admin-portal/payments/', admin_payments, name='admin_payments'),
    path('admin-portal/teachers/', admin_teachers, name='admin_teachers'),
    # 👉 FIXED: Added the actual route for logging out
    path('admin-logout/', admin_logout, name='admin_logout'),
    
    # Student Routes
    path('student-login/', student_login, name='student_login'),
    path('student-register/', student_register, name='student_register'),
    path('student/', student_home, name='student_home'),
    path('profile/', student_profile, name='student_profile'),
    path('apply-leave/', apply_leave, name='apply_leave'),
    path('student-logout/', student_logout, name='student_logout'),

    # Teacher Routes
    path('teacher-login/', teacher_login, name='teacher_login'),
    path('teacher-register/', teacher_register, name='teacher_register'),
    path('teacher/', teacher_home, name='teacher_home'),
    path('teacher/students/', teacher_students, name='teacher_students'),
    path('teacher/attendance/', stud_attendance, name='stud_attendance'),
    path('teacher/manage-leaves/', manage_student_leaves, name='manage_student_leaves'),
]

# Image Serving
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)