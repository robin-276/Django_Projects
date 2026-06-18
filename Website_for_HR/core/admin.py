
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import HRUser

class CustomHRAdmin(UserAdmin):
    # This controls what fields show up when you click a user inside the admin panel
    fieldsets = UserAdmin.fieldsets + (
        ('Custom HR Info', {'fields': ('hr_id',)}),
    )
    # This controls the columns displayed in the user list view
    list_display = ['hr_id', 'username', 'email', 'first_name', 'is_staff']

# Register the model so it appears on the dashboard interface
admin.site.register(HRUser, CustomHRAdmin)


"""
id : robin
pass : robin123 """