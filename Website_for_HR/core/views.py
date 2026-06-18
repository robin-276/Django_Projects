from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from core.models import HRUser

# 1. Displays the welcome landing page
def home(request):
    return render(request, 'pages/home.html')

# 2. Handles HR registration form submissions
def hr_register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        hr_id = request.POST.get('hr_id')
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        # Prevent app crash if an ID is taken
        if HRUser.objects.filter(hr_id=hr_id).exists():
            return render(request, 'pages/register.html', {'error': 'This HR ID is already registered.'})
        
        # Save user to database
        user = HRUser.objects.create_user(
            username=hr_id,  # Django requires a unique username fallback
            hr_id=hr_id,
            email=email,
            password=password,
            first_name=name
        )
        user.save()
        return redirect('login') # Bounces user directly to login screen

    return render(request, 'pages/register.html')

# 3. Handles HR login authentication
def hr_login(request):
    if request.method == 'POST':
        user_id = request.POST.get('hr_id')
        user_pass = request.POST.get('password')
        
        # Authenticate against database records
        user = authenticate(request, username=user_id, password=user_pass)
        
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'pages/login.html', {'error': 'Invalid HR Employee ID or Password'})
            
    return render(request, 'pages/login.html')

# 4. Displays the workspace dashboard
def dashboard(request):
    return render(request, 'pages/dashboard.html')

# 5. Clears the session and returns home
def hr_logout(request):
    logout(request)
    return redirect('home')