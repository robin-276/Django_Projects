from django.db import models
from django.contrib.auth.models import User

# 1. THE STUDENT PROFILE
class StudentProfile(models.Model):
    # Dropdown Options
    GENDER_CHOICES = [('M', 'Male'), ('F', 'Female'), ('O', 'Other')]
    STATUS_CHOICES = [('Active', 'Active'), ('Inactive', 'Inactive'), ('Completed', 'Completed')]

    # Link this profile to Django's built-in User (for login/passwords)
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    # Personal Details
    student_id = models.CharField(max_length=20, unique=True)
    mobile_number = models.CharField(max_length=15)
    profile_pic = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    address = models.TextField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    date_of_birth = models.DateField()

    # Academic Details
    course_name = models.CharField(max_length=100) 
    admission_year = models.IntegerField()
    pass_out_year = models.IntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')

    def __str__(self):
        return f"{self.student_id} - {self.user.first_name} {self.user.last_name}"


# 2. LEAVE REQUESTS
class LeaveRequest(models.Model):
    STATUS_CHOICES = [('Pending', 'Pending'), ('Approved', 'Approved'), ('Rejected', 'Rejected')]

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    from_date = models.DateField()
    to_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    applied_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Leave: {self.student.user.first_name} ({self.from_date} to {self.to_date})"


# 3. HELPDESK & COMPLAINTS
class HelpdeskTicket(models.Model):
    CATEGORY_CHOICES = [
        ('Academic', 'Academic Issue'),
        ('Attendance', 'Attendance Issue'),
        ('Payment', 'Payment Issue'),
        ('Technical', 'Technical Issue'),
        ('General', 'General Help')
    ]
    STATUS_CHOICES = [('Open', 'Open'), ('In Progress', 'In Progress'), ('Resolved', 'Resolved'), ('Closed', 'Closed')]

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    admin_reply = models.TextField(blank=True, null=True) # Where the admin responds
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Open')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Ticket #{self.id} - {self.category} ({self.status})"


# 4. PAYMENTS
class Payment(models.Model):
    STATUS_CHOICES = (
        ('Paid', 'Paid'),
        ('Pending', 'Pending'),
        ('Overdue', 'Overdue'),
    )
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateField(null=True, blank=True)
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    transaction_id = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.student.user.first_name} - ₹{self.amount} - {self.status}"