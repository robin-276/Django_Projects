from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import StudentProfile, LeaveRequest
import random

def student_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('student_home')
        else:
            return render(request, 'login/student_login.html', {'error': 'Invalid email or password.'})

    return render(request, 'login/student_login.html')

def student_register(request):
    if request.method == 'POST':
        name = request.POST.get('full_name')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        password = request.POST.get('password')

        name_parts = name.split(' ', 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ""

        user = User.objects.create_user(
            username=email, 
            email=email, 
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        temp_id = f"STU-{random.randint(1000, 9999)}"

        StudentProfile.objects.create(
            user=user,
            student_id=temp_id,
            mobile_number=mobile,
            address="Please update profile",
            gender="O",
            date_of_birth="2000-01-01",
            course_name="Pending Assignment",
            admission_year=2026,
            pass_out_year=2027
        )

        return redirect('student_login')

    return render(request, 'login/student_registration.html')

@login_required(login_url='student_login')
def student_home(request):
    try:
        student_profile = StudentProfile.objects.get(user=request.user)
        context = {
            'profile': student_profile
        }
        return render(request, 'student_page.html', context)
        
    except StudentProfile.DoesNotExist:
        logout(request)
        return redirect('student_login')

def student_logout(request):
    logout(request)
    return redirect('main_gateway')

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import StudentProfile, LeaveRequest
import random

def student_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('student_home')
        else:
            return render(request, 'login/student_login.html', {'error': 'Invalid email or password.'})

    return render(request, 'login/student_login.html')

def student_register(request):
    if request.method == 'POST':
        name = request.POST.get('full_name')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        password = request.POST.get('password')

        name_parts = name.split(' ', 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ""

        user = User.objects.create_user(
            username=email, 
            email=email, 
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        temp_id = f"STU-{random.randint(1000, 9999)}"

        StudentProfile.objects.create(
            user=user,
            student_id=temp_id,
            mobile_number=mobile,
            address="Please update profile",
            gender="O",
            date_of_birth="2000-01-01",
            course_name="Pending Assignment",
            admission_year=2026,
            pass_out_year=2027
        )

        return redirect('student_login')

    return render(request, 'login/student_registration.html')

@login_required(login_url='student_login')
def student_home(request):
    try:
        student_profile = StudentProfile.objects.get(user=request.user)
        context = {
            'profile': student_profile
        }
        return render(request, 'student_page.html', context)
        
    except StudentProfile.DoesNotExist:
        logout(request)
        return redirect('student_login')

def student_logout(request):
    logout(request)
    return redirect('main_gateway')

@login_required(login_url='student_login')
def apply_leave(request):
    try:
        student_profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        return redirect('student_login')

    if request.method == 'POST':
        from_date = request.POST.get('from_date')
        to_date = request.POST.get('to_date')
        reason = request.POST.get('reason')

        LeaveRequest.objects.create(
            student=student_profile,
            from_date=from_date,
            to_date=to_date,
            reason=reason
        )
        
        return redirect('student_home')

    context = {'profile': student_profile}
    return render(request, 'student_leave.html', context)

@login_required(login_url='student_login')
def student_profile(request):
    try:
        student_profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        return redirect('student_login')

    if request.method == 'POST':
        # 1. Update the built-in Django User (Name)
        request.user.first_name = request.POST.get('first_name')
        request.user.last_name = request.POST.get('last_name')
        request.user.save()

        # 2. Update the custom StudentProfile (Details)
        student_profile.mobile_number = request.POST.get('mobile')
        student_profile.address = request.POST.get('address')
        student_profile.date_of_birth = request.POST.get('dob')
        student_profile.gender = request.POST.get('gender')

        # 3. Handle Profile Picture Upload
        if 'profile_pic' in request.FILES:
            student_profile.profile_pic = request.FILES['profile_pic']
        
        student_profile.save()
        
        # Reload the page to show the new updated info!
        return redirect('student_profile')

    context = {'profile': student_profile}
    return render(request, 'student_profile.html', context)

@login_required(login_url='student_login')
def student_profile(request):
    try:
        student_profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        return redirect('student_login')

    if request.method == 'POST':
        # 1. Update the built-in Django User (Name)
        request.user.first_name = request.POST.get('first_name')
        request.user.last_name = request.POST.get('last_name')
        request.user.save()

        # 2. Update the custom StudentProfile (Details)
        student_profile.mobile_number = request.POST.get('mobile')
        student_profile.address = request.POST.get('address')
        student_profile.date_of_birth = request.POST.get('dob')
        student_profile.gender = request.POST.get('gender')

        # 3. Handle Profile Picture Upload
        if 'profile_pic' in request.FILES:
            student_profile.profile_pic = request.FILES['profile_pic']
        
        student_profile.save()
        
        # Reload the page to show the new updated info!
        return redirect('student_profile')

    context = {'profile': student_profile}
    return render(request, 'student_profile.html', context)