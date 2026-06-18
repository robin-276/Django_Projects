from django.contrib import admin
from django.urls import path
from core import views
from employee import views as employee_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('login/', views.hr_login, name='login'),
    path('register/', views.hr_register, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.hr_logout, name='logout'),
    # Employee Management Routes
    path('employees/', employee_views.employee_list, name='employee_list'),
    path('employees/add/', employee_views.add_employee, name='add_employee'),
    # Department Management Routes
    path('departments/', employee_views.department_list, name='department_list'),
    path('departments/add/', employee_views.add_department, name='add_department'),
    path('positions/add/', employee_views.add_role, name='add_role'),
    # Add this line right below your positions/add/ route:
    path('leaves/', employee_views.leave_list, name='leave_list'),
    path('attendance/mark/', employee_views.mark_attendance, name='mark_attendance'),
    path('payroll/', employee_views.payroll_list, name='payroll_list'),
    path('reports/', employee_views.reports, name='reports'),

]