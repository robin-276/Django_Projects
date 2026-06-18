from django.db import models
from django.contrib.auth.models import User
# We import the StudentProfile so teachers can link attendance and fees to specific students
from student.models import StudentProfile

class TeacherProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    employee_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100, default="Computer Science")
    mobile = models.CharField(max_length=15)
    
    def __str__(self):
        return f"Prof. {self.user.first_name} {self.user.last_name}"

class Notice(models.Model):
    NOTICE_TYPES = (
        ('Fee', 'Fee Reminder'),
        ('Holiday', 'Holiday Alert'),
        ('General', 'General Announcement'),
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    notice_type = models.CharField(max_length=20, choices=NOTICE_TYPES, default='General')
    date_posted = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Attendance(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    date = models.DateField()
    # 👉 FIXED: Replaced boolean with a text choice for the 4 statuses
    status = models.CharField(max_length=15, default='Present')

    def __str__(self):
        return f"{self.student.user.first_name} - {self.date} - {self.status}"

# class Payment(models.Model):
#     student = models.OneToOneField(StudentProfile, on_delete=models.CASCADE)
#     total_fee = models.IntegerField(default=45000)
#     amount_paid = models.IntegerField(default=0)
#     last_update = models.DateTimeField(auto_now=True)

    def balance_due(self):
        return self.total_fee - self.amount_paid

    def __str__(self):
        return f"{self.student.user.first_name} - Balance: ₹{self.balance_due()}"