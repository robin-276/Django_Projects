from django.contrib import admin
# 👉 Added 'Payment' to your imports
from .models import StudentProfile, LeaveRequest, HelpdeskTicket, Payment

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'user', 'mobile_number', 'course_name', 'status')

@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ('student', 'from_date', 'to_date', 'status')

@admin.register(HelpdeskTicket)
class HelpdeskTicketAdmin(admin.ModelAdmin):
    list_display = ('student', 'category', 'status', 'created_at')

# 👉 NEW: Tell Django to display the Payments table with clean columns
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('student', 'amount', 'due_date', 'status')
    list_filter = ('status',) # Adds a handy filter sidebar!