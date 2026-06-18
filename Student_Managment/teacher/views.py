from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Attendance 
from django.shortcuts import get_object_or_404
import calendar
from datetime import datetime
import json


# Import Teacher databases
from .models import TeacherProfile
# Import Student databases (so the teacher can see them!)
from student.models import StudentProfile, LeaveRequest
import random

def teacher_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('teacher_home')
        else:
            return render(request, 'login/teacher_login.html', {'error': 'Invalid email or password.'})

    return render(request, 'login/teacher_login.html')

def teacher_register(request):
    if request.method == 'POST':
        name = request.POST.get('full_name')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        department = request.POST.get('department')
        password = request.POST.get('password')

        name_parts = name.split(' ', 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ""

        # Create the base User
        user = User.objects.create_user(
            username=email, 
            email=email, 
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        # Generate a random Employee ID
        emp_id = f"EMP-{random.randint(100, 999)}"

        # Create the Teacher Profile
        TeacherProfile.objects.create(
            user=user,
            employee_id=emp_id,
            mobile=mobile,
            department=department
        )

        return redirect('teacher_login')

    return render(request, 'login/teacher_registration.html')

@login_required(login_url='teacher_login')
def teacher_home(request):
    try:
        teacher_profile = TeacherProfile.objects.get(user=request.user)
        context = {
            'profile': teacher_profile
        }
        return render(request, 'teacher_page.html', context)
        
    except TeacherProfile.DoesNotExist:
        logout(request)
        return redirect('teacher_login')

@login_required(login_url='teacher_login')
def teacher_students(request):
    try:
        teacher_profile = TeacherProfile.objects.get(user=request.user)
    except TeacherProfile.DoesNotExist:
        return redirect('teacher_login')

    all_students = StudentProfile.objects.all().order_by('-admission_year')
    
    context = {
        'profile': teacher_profile,
        'students': all_students
    }
    # CHANGE THIS LINE
    return render(request, 'my_students.html', context)




@login_required(login_url='teacher_login')
def stud_attendance(request):
    try:
        teacher_profile = TeacherProfile.objects.get(user=request.user)
    except TeacherProfile.DoesNotExist:
        return redirect('teacher_login')

    students = StudentProfile.objects.all().order_by('-admission_year')

    # --- MONTHLY CALENDAR SETUP ---
    now = datetime.now()
    year = now.year
    month = now.month
    month_name = now.strftime('%B %Y')
    _, num_days = calendar.monthrange(year, month)
    days_in_month = list(range(1, num_days + 1))

    # Build the database memory for the Javascript to read
    attendance_data = {}
    for student in students:
        records = Attendance.objects.filter(student=student, date__year=year, date__month=month)
        attendance_data[student.id] = {record.date.day: record.status for record in records}

    # --- HANDLING SAVES ---
    if request.method == 'POST':
        action = request.POST.get('form_action') # This tells us WHICH form was submitted

        if action == 'daily':
            date = request.POST.get('date')
            for student in students:
                attendance_status = request.POST.get(f'status_{student.id}', 'Present')
                Attendance.objects.update_or_create(
                    student=student, date=date, defaults={'status': attendance_status}
                )
            return redirect('stud_attendance') # Refreshes the page safely

        elif action == 'monthly':
            student_id = request.POST.get('student_id')
            if student_id:
                student = get_object_or_404(StudentProfile, id=student_id)
                for day in days_in_month:
                    status = request.POST.get(f'day_{day}')
                    if status: # Only save if a status was actually selected
                        record_date = datetime(year, month, day).date()
                        Attendance.objects.update_or_create(
                            student=student, date=record_date, defaults={'status': status}
                        )
            return redirect('stud_attendance')

    context = {
        'profile': teacher_profile,
        'students': students,
        'days_in_month': days_in_month,
        'month_name': month_name,
        'attendance_json': json.dumps(attendance_data),
    }
    return render(request, 'stud_attendence.html', context)


# 👉 RENAMED to manage_student_leaves for clarity
@login_required(login_url='teacher_login')
def manage_student_leaves(request):
    try:
        teacher_profile = TeacherProfile.objects.get(user=request.user)
    except TeacherProfile.DoesNotExist:
        return redirect('teacher_login')

    # Handle the Approve/Reject button clicks
    if request.method == 'POST':
        leave_id = request.POST.get('leave_id')
        action = request.POST.get('action') 
        
        if leave_id and action:
            leave_record = get_object_or_404(LeaveRequest, id=leave_id)
            if action == 'Approve':
                leave_record.status = 'Approved'
            elif action == 'Reject':
                leave_record.status = 'Rejected'
            leave_record.save()
            
            # 👉 RENAMED redirect
            return redirect('manage_student_leaves')

    # Fetch all student leave requests
    all_leaves = LeaveRequest.objects.all().order_by('-id')

    context = {
        'profile': teacher_profile,
        'leaves': all_leaves
    }
    return render(request, 'leave_requests.html', context)