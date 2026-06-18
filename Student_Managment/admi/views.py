# 1. THE MISSING IMPORTS
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
# Import the Teacher database
from teacher.models import TeacherProfile

# Import the Admin database
from .models import AdminProfile
# Import the Student database
from student.models import StudentProfile
# Add Payment to your existing import:
from student.models import StudentProfile, Payment

# Add this new import for calculating totals:
from django.db.models import Sum


# 2. SECURE LOGIN & REGISTRATION
def admin_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            # Check if this user actually has an AdminProfile
            if hasattr(user, 'adminprofile'):
                login(request, user)
                return redirect('admin_home')
            else:
                return render(request, 'login/admin_login.html', {'error': 'Access Denied: Not an admin account.'})
        else:
            return render(request, 'login/admin_login.html', {'error': 'Invalid email or password.'})

    return render(request, 'login/admin_login.html')

def admin_register(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        password = request.POST.get('password')

        # Removed the Security Key check entirely
        if User.objects.filter(username=email).exists():
            return render(request, 'login/admin_registration.html', {'error': 'Email already registered.'})

        # Create the User
        user = User.objects.create_user(
            username=email, 
            email=email, 
            password=password,
            first_name=first_name,
            last_name=last_name,
            is_staff=True,
            is_superuser=True 
        )

        # Link to Admin Profile
        AdminProfile.objects.create(user=user)

        return redirect('admin_login')

    return render(request, 'login/admin_registration.html')

def admin_logout(request):
    logout(request)
    return redirect('admin_login')

def main_gateway(request):
    return render(request, 'index.html')


# 3. DASHBOARD & DIRECTORY VIEWS
@login_required(login_url='admin_login')
def admin_home(request):
    try:
        admin_profile = AdminProfile.objects.get(user=request.user)
    except AdminProfile.DoesNotExist:
        logout(request)
        return redirect('admin_login')

    context = {
        'profile': admin_profile
    }
    return render(request, 'admin_page.html', context)

@login_required(login_url='admin_login')
def admin_students(request):
    try:
        admin_profile = AdminProfile.objects.get(user=request.user)
    except AdminProfile.DoesNotExist:
        return redirect('admin_login')

    # Fetch ALL students in the system
    all_students = StudentProfile.objects.all().order_by('-admission_year')

    context = {
        'profile': admin_profile,
        'students': all_students
    }
    return render(request, 'admin_students.html', context)


# 4. EDIT/DELETE SPECIFIC STUDENT
@login_required(login_url='admin_login')
def admin_student_detail(request, student_id):
    try:
        admin_profile = AdminProfile.objects.get(user=request.user)
    except AdminProfile.DoesNotExist:
        return redirect('admin_login')

    # Fetch the specific student using the ID from the URL
    student = get_object_or_404(StudentProfile, id=student_id)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'delete':
            # Deleting the User automatically deletes the StudentProfile because of CASCADE
            student.user.delete()
            return redirect('admin_students')

        elif action == 'update':
            # Update User database
            student.user.first_name = request.POST.get('first_name')
            student.user.last_name = request.POST.get('last_name')
            student.user.email = request.POST.get('email')
            student.user.save()

            # Update StudentProfile database
            student.student_id = request.POST.get('student_id')
            student.course_name = request.POST.get('course_name')
            student.mobile_number = request.POST.get('mobile_number')
            student.save()
            
            # Reload the page to show new data
            return redirect('admin_student_detail', student_id=student.id)

    context = {
        'profile': admin_profile,
        'student': student
    }
    return render(request, 'admin_student_detail.html', context)


@login_required(login_url='admin_login')
def admin_payments(request):
    try:
        admin_profile = AdminProfile.objects.get(user=request.user)
    except AdminProfile.DoesNotExist:
        return redirect('admin_login')

    # Fetch all payments, newest due dates first
    all_payments = Payment.objects.all().order_by('-due_date')
    
    # Calculate totals for the dashboard metrics
    total_collected = Payment.objects.filter(status='Paid').aggregate(Sum('amount'))['amount__sum'] or 0
    total_pending = Payment.objects.filter(status='Pending').aggregate(Sum('amount'))['amount__sum'] or 0
    total_overdue = Payment.objects.filter(status='Overdue').aggregate(Sum('amount'))['amount__sum'] or 0

    context = {
        'profile': admin_profile,
        'payments': all_payments,
        'total_collected': total_collected,
        'total_pending': total_pending,
        'total_overdue': total_overdue
    }
    return render(request, 'admin_payments.html', context)


@login_required(login_url='admin_login')
def admin_teachers(request):
    try:
        admin_profile = AdminProfile.objects.get(user=request.user)
    except AdminProfile.DoesNotExist:
        return redirect('admin_login')

    # Fetch ALL teachers in the system
    all_teachers = TeacherProfile.objects.all()

    context = {
        'profile': admin_profile,
        'teachers': all_teachers
    }
    return render(request, 'admin_teachers.html', context)