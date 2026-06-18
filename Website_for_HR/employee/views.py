from django.shortcuts import render, redirect
# This allows us to count and group database items!
from django.db.models import Count
from datetime import date, timedelta
from django.contrib import messages
import json
from django.contrib.auth.decorators import login_required
from datetime import date
import calendar

# CRITICAL FIX: Imported all 5 models correctly here!
from .models import Employee, Department, Role, Attendance, Payroll

# 1. Shows the list of all employees
@login_required(login_url='login')
def employee_list(request):
    all_employees = Employee.objects.all()
    return render(request, 'employee/employee_list.html', {'employees': all_employees})

# 2. Handles the Add Employee form
@login_required(login_url='login')
def add_employee(request):
    # Fetch the data to populate your HTML dropdown menus
    departments = Department.objects.all()
    roles = Role.objects.all()

    if request.method == 'POST':
        emp_id = request.POST.get('emp_id')
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        gender = request.POST.get('gender')
        dob = request.POST.get('dob')
        joining_date = request.POST.get('joining_date')
        salary = request.POST.get('salary')
        address = request.POST.get('address')
        
        # Grab the ID numbers sent by the HTML dropdown menus
        dept_id = request.POST.get('department')
        role_id = request.POST.get('position')

        # Convert those ID numbers into real Database Objects
        try:
            dept_obj = Department.objects.get(id=dept_id) if dept_id else None
        except ValueError:
            dept_obj = None
            
        try:
            role_obj = Role.objects.get(id=role_id) if role_id else None
        except ValueError:
            role_obj = None

        # Save the employee using the actual objects (dept_obj and role_obj)
        Employee.objects.create(
            emp_id=emp_id, full_name=full_name, email=email, phone=phone,
            gender=gender, dob=dob, joining_date=joining_date, 
            department=dept_obj, position=role_obj, salary=salary, address=address
        )
        return redirect('employee_list')

    # Send the departments and roles to the HTML so the dropdowns aren't empty
    return render(request, 'employee/add_employee.html', {'departments': departments, 'roles': roles})

# ==========================================
#         DEPARTMENT MANAGEMENT 
# ==========================================

@login_required(login_url='login')
def department_list(request):
    # 1. Fetch BOTH tables from the database
    departments = Department.objects.all()
    roles = Role.objects.all() 
    
    # 2. Hand BOTH of them to the HTML template
    return render(request, 'employee/department_list.html', {
        'departments': departments, 
        'roles': roles
    })

@login_required(login_url='login')
def add_department(request):
    if request.method == 'POST':
        dept_name = request.POST.get('name')
        dept_desc = request.POST.get('description')
        
        # SMARTER SAVE: Will only create it if it doesn't already exist!
        Department.objects.get_or_create(
            name=dept_name, 
            defaults={'description': dept_desc}
        )
        return redirect('department_list')
        
    return render(request, 'employee/add_department.html')


@login_required(login_url='login')
def add_role(request):
    if request.method == 'POST':
        print("\n--- ADD POSITION SUBMITTED ---")
        print("Raw POST Data:", request.POST)
        
        role_name = request.POST.get('name')
        print("Extracted Role Name:", f"'{role_name}'")
        
        if role_name:
            role_obj, created = Role.objects.get_or_create(name=role_name)
            
            if created:
                print(f"--- SUCCESS: Created brand new role '{role_name}'! ---")
            else:
                print(f"--- BLOCKED: '{role_name}' already exists in the database! ---")
        else:
            print("--- ERROR: The form sent a blank name! ---")
            
        print("------------------------------\n")
        return redirect('department_list')
        
    return render(request, 'employee/add_role.html')


# ==========================================
#         LEAVE MANAGEMENT
# ==========================================

@login_required(login_url='login')
def leave_list(request):
    # No database logic yet, just loading the empty interface!
    return render(request, 'employee/leave_management.html')


# ==========================================
#         ATTENDANCE & PAYROLL
# ==========================================

@login_required(login_url='login')
def mark_attendance(request):
    departments = Department.objects.all()
    employees = Employee.objects.all()

    today = date.today()
    current_year = today.year
    current_month = today.month
    month_name = today.strftime("%B %Y")
    
    _, num_days = calendar.monthrange(current_year, current_month)
    days_in_month = range(1, num_days + 1)

    if request.method == 'POST':
        emp_id = request.POST.get('employee')
        paid_leaves = request.POST.get('paid_leaves', 0)
        
        if emp_id:
            employee = Employee.objects.get(id=emp_id)
            
            Payroll.objects.update_or_create(
                employee=employee, month_year=month_name,
                defaults={'basic_salary': employee.salary, 'paid_leaves': paid_leaves, 'net_pay': 0}
            )

            for day in days_in_month:
                is_present = request.POST.get(f'day_{day}') 
                status = 'Present' if is_present else 'Absent'
                record_date = date(current_year, current_month, day)
                
                Attendance.objects.update_or_create(
                    employee=employee, date=record_date, defaults={'status': status}
                )
                
            # THE NEW POPUP NOTIFICATION:
            messages.success(request, f"Successfully saved attendance for {employee.full_name}!")
            return redirect('mark_attendance') # Stay on the same page instead of the dashboard!

    # --- THE MEMORY FEATURE: Fetch current month data to send to JavaScript ---
    attendance_data = {}
    for emp in employees:
        emp_id_str = str(emp.id)
        attendance_data[emp_id_str] = {'paid_leaves': 0, 'present_days': []}
        
    # Get paid leaves for this month
    for pr in Payroll.objects.filter(month_year=month_name):
        attendance_data[str(pr.employee.id)]['paid_leaves'] = pr.paid_leaves
        
    # Get present days for this month
    for ar in Attendance.objects.filter(date__year=current_year, date__month=current_month, status='Present'):
        attendance_data[str(ar.employee.id)]['present_days'].append(ar.date.day)

    return render(request, 'employee/mark_attendance.html', {
        'departments': departments,
        'employees': employees,
        'days_in_month': days_in_month,
        'month_name': month_name,
        # Send it to the HTML as a JSON string!
        'attendance_json': json.dumps(attendance_data) 
    })

@login_required(login_url='login')
def payroll_list(request):
    # 1. Time Travel: Calculate exactly what the PREVIOUS month was
    today = date.today()
    first_day_this_month = today.replace(day=1)
    last_day_prev_month = first_day_this_month - timedelta(days=1)
    
    prev_month = last_day_prev_month.month
    prev_year = last_day_prev_month.year
    prev_month_name = last_day_prev_month.strftime("%B %Y") # e.g., "May 2026"
    
    # Get total days in that specific previous month (e.g., 28, 30, or 31)
    _, num_days_prev_month = calendar.monthrange(prev_year, prev_month)

    # 2. Handle the "Mark as Paid" button click
    if request.method == 'POST':
        payroll_id = request.POST.get('payroll_id')
        if payroll_id:
            pr = Payroll.objects.get(id=payroll_id)
            pr.is_paid = True
            pr.save()
            messages.success(request, f"Payment successfully processed for {pr.employee.full_name}!")
            return redirect('payroll_list')

    # 3. Process the Financial Math for every employee
    employees = Employee.objects.all()
    payroll_data = []
    
    # Variables for our stylish top summary cards
    total_cost = 0
    paid_count = 0
    pending_count = 0

    for emp in employees:
        # Check how many days they were actually present last month
        present_days = Attendance.objects.filter(
            employee=emp, date__year=prev_year, date__month=prev_month, status='Present'
        ).count()

        # Fetch their saved Payroll record (which holds their Paid Leaves)
        payroll_record, created = Payroll.objects.get_or_create(
            employee=emp, month_year=prev_month_name,
            defaults={'basic_salary': emp.salary, 'paid_leaves': 0, 'net_pay': 0, 'is_paid': False}
        )

        # THE MATH
        total_payable_days = present_days + payroll_record.paid_leaves
        total_working_hours = present_days * 8  # 8 hours per day present!
        
        # Calculate daily wage (Salary / Total days in the month)
        daily_wage = emp.salary / num_days_prev_month
        net_pay = daily_wage * total_payable_days
        
        # Save the updated math to the database
        payroll_record.days_worked = present_days
        payroll_record.net_pay = round(net_pay, 2)
        payroll_record.save()

        # Add to our summary totals
        total_cost += payroll_record.net_pay
        if payroll_record.is_paid: paid_count += 1
        else: pending_count += 1

        # Package the data for the HTML
        payroll_data.append({
            'record': payroll_record,
            'working_hours': total_working_hours,
            'payable_days': total_payable_days,
        })

    return render(request, 'employee/payroll_list.html', {
        'month_name': prev_month_name,
        'payroll_data': payroll_data,
        'total_cost': total_cost,
        'paid_count': paid_count,
        'pending_count': pending_count
    })


# ==========================================
#         ANALYTICS & REPORTS
# ==========================================

@login_required(login_url='login')
def reports(request):
    # 1. Quick Stats for the top cards
    total_employees = Employee.objects.count()
    total_departments = Department.objects.count()
    total_roles = Role.objects.count()

    # 2. Data for the Department Chart (Count employees per department)
    dept_data = Employee.objects.values('department__name').annotate(count=Count('id'))
    dept_labels = [d['department__name'] or 'Unassigned' for d in dept_data]
    dept_counts = [d['count'] for d in dept_data]

    # 3. Data for the Gender Diversity Chart
    gender_data = Employee.objects.values('gender').annotate(count=Count('id'))
    gender_map = {'M': 'Male', 'F': 'Female', 'O': 'Other'}
    gender_labels = [gender_map.get(g['gender'], 'Unknown') for g in gender_data]
    gender_counts = [g['count'] for g in gender_data]

    return render(request, 'employee/reports.html', {
        'total_employees': total_employees,
        'total_departments': total_departments,
        'total_roles': total_roles,
        'dept_labels': dept_labels, 
        'dept_counts': dept_counts,
        'gender_labels': gender_labels,
        'gender_counts': gender_counts,
    })