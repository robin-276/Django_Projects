from django.contrib import admin
from .models import Employee

class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('emp_id', 'full_name', 'department', 'position', 'joining_date')
    search_fields = ('emp_id', 'full_name', 'email')
    list_filter = ('department', 'gender')

admin.site.register(Employee, EmployeeAdmin)