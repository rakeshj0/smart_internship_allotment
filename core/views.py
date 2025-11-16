from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages

from .models import (
    Student,
    Internship,
    Preference,
    Allocation,
    Organization,
    Grievance
)

from .forms import (
    UserRegistrationForm,
    StudentProfileForm,
    OrganizationProfileForm,
    PreferenceForm,
    GrievanceForm
)

from .allocation import run_allocation


# -------------------------------
# HOME PAGE
# -------------------------------
def home(request):
    if request.user.is_authenticated:
        if hasattr(request.user, 'student'):
            return redirect('student_dashboard')
        elif hasattr(request.user, 'organization'):
            return redirect('org_dashboard')

    internships = Internship.objects.filter(is_active=True)
    return render(request, 'core/home.html', {'internships': internships})


# -------------------------------
# LOGIN / LOGOUT
# -------------------------------
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')

        messages.error(request, 'Invalid credentials')

    return render(request, 'core/login.html')


def user_logout(request):
    logout(request)
    return redirect('home')


# -------------------------------
# STUDENT REGISTRATION
# -------------------------------
def register_student(request):
    if request.method == 'POST':
        uform = UserRegistrationForm(request.POST)
        sform = StudentProfileForm(request.POST)

        if uform.is_valid() and sform.is_valid():
            user = uform.save(commit=False)
            user.set_password(uform.cleaned_data['password'])
            user.save()

            student = sform.save(commit=False)
            student.user = user
            student.save()

            messages.success(request, 'Student registered successfully. Please login.')
            return redirect('login')

    else:
        uform = UserRegistrationForm()
        sform = StudentProfileForm()

    return render(request, 'core/register_student.html', {
        'uform': uform,
        'sform': sform
    })


# -------------------------------
# ORGANIZATION REGISTRATION
# -------------------------------
def register_org(request):
    if request.method == 'POST':
        uform = UserRegistrationForm(request.POST)
        oform = OrganizationProfileForm(request.POST)

        if uform.is_valid() and oform.is_valid():
            user = uform.save(commit=False)
            user.set_password(uform.cleaned_data['password'])
            user.save()

            org = oform.save(commit=False)
            org.user = user
            org.save()

            messages.success(request, 'Organization registered successfully. Please login.')
            return redirect('login')

    else:
        uform = UserRegistrationForm()
        oform = OrganizationProfileForm()

    return render(request, 'core/register_org.html', {
        'uform': uform,
        'oform': oform
    })


# -------------------------------
# STUDENT DASHBOARD
# -------------------------------
@login_required
def student_dashboard(request):
    if not hasattr(request.user, 'student'):
        return redirect('home')

    student = request.user.student
    allocation = Allocation.objects.filter(student=student).first()

    return render(request, 'core/student_dashboard.html', {
        'student': student,
        'allocation': allocation
    })


# -------------------------------
# ORGANIZATION DASHBOARD
# -------------------------------
@login_required
def org_dashboard(request):
    if not hasattr(request.user, 'organization'):
        return redirect('home')

    org = request.user.organization
    internships = Internship.objects.filter(organization=org)

    return render(request, 'core/org_dashboard.html', {
        'org': org,
        'internships': internships
    })


# -------------------------------
# STUDENT PREFERENCES
# -------------------------------
@login_required
def student_preferences(request):
    if not hasattr(request.user, 'student'):
        return redirect('home')

    student = request.user.student
    internships = Internship.objects.filter(is_active=True)

    if request.method == 'POST':
        form = PreferenceForm(request.POST, internships=internships)

        if form.is_valid():
            Preference.objects.filter(student=student).delete()

            for internship in internships:
                rank = form.cleaned_data.get(f'rank_{internship.id}')
                if rank:
                    Preference.objects.create(student=student, internship=internship, rank=rank)

            messages.success(request, 'Preferences saved successfully.')
            return redirect('student_dashboard')

    else:
        initial = {}
        prefs = Preference.objects.filter(student=student)

        for p in prefs:
            initial[f'rank_{p.internship.id}'] = p.rank

        form = PreferenceForm(initial=initial, internships=internships)

    return render(request, 'core/student_preferences.html', {
        'form': form
    })


# -------------------------------
# VIEW ALLOCATION
# -------------------------------
@login_required
def view_allocation(request):
    if not hasattr(request.user, 'student'):
        return redirect('home')

    student = request.user.student
    allocation = Allocation.objects.filter(student=student).first()

    return render(request, 'core/view_allocation.html', {
        'allocation': allocation
    })


# -------------------------------
# RAISE GRIEVANCE
# -------------------------------
@login_required
def raise_grievance(request):
    if not hasattr(request.user, 'student'):
        return redirect('home')

    student = request.user.student
    allocation = Allocation.objects.filter(student=student).first()

    if not allocation:
        messages.error(request, 'You have no allocation yet.')
        return redirect('student_dashboard')

    if request.method == 'POST':
        form = GrievanceForm(request.POST)

        if form.is_valid():
            grievance = form.save(commit=False)
            grievance.student = student
            grievance.allocation = allocation
            grievance.save()

            messages.success(request, 'Grievance submitted successfully.')
            return redirect('student_dashboard')

    else:
        form = GrievanceForm()

    return render(request, 'core/raise_grievance.html', {
        'form': form,
        'allocation': allocation
    })


# -------------------------------
# STUDENT — VIEW THEIR GRIEVANCES
# -------------------------------
@login_required
def student_grievances(request):
    if not hasattr(request.user, 'student'):
        return redirect('home')

    student = request.user.student
    grievances = Grievance.objects.filter(student=student).order_by('-created_at')

    return render(request, 'core/student_grievances.html', {
        'grievances': grievances
    })


# -------------------------------
# ADMIN — RUN ALLOCATION
# -------------------------------
def is_staff(user):
    return user.is_staff or user.is_superuser


@user_passes_test(is_staff)
def run_allocation_view(request):
    if request.method == 'POST':
        run_allocation()
        messages.success(request, 'Allocation executed successfully.')
        return redirect('run_allocation')

    allocations = Allocation.objects.select_related('student', 'internship')

    return render(request, 'core/run_allocation.html', {
        'allocations': allocations
    })
