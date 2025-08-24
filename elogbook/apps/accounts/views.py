# elogbook/apps/accounts/views.py
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib.auth import authenticate, login
from django.urls import reverse
import logging

logger = logging.getLogger(__name__)

def custom_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            
            # ADD ROLE-BASED REDIRECTION HERE:
            if hasattr(user, 'supervisor_profile'):
                return redirect('supervision:dashboard')  # ← Supervisors go to supervision
            elif user.is_staff or user.is_superuser:
                return redirect('admin:index')  # ← Admins go to admin
            else:
                return redirect('accounts:dashboard')  # ← Everyone else to accounts
            
        else:
            return render(request, 'accounts/login.html', {'error': 'Invalid credentials'})
    
    return render(request, 'accounts/login.html')

def home(request):
    return render(request, 'accounts/home.html')


@login_required
def dashboard(request):
    user = request.user
    role = str(getattr(user, "role", "")).upper()

    # Supervisor → redirect to supervision dashboard
    if role == "SUPERVISOR" and hasattr(user, "supervisor_profile"):
        return redirect("supervision:dashboard")

    # Admin → Django admin
    if role == "ADMIN" or user.is_staff or user.is_superuser:
        return redirect("admin:index")

    # Intern UI
    intern_obj = getattr(user, "intern_profile", None)
    context = {
        "user": user,
        "current_date": timezone.now().strftime("%B %d, %Y"),
        "role_name": role,
        "days_remaining": None,
        "supervisor": getattr(intern_obj, "supervisor", None) if intern_obj else None,
        "assignment_progress": 0,
        "log_progress": 0,
        "pending_approval": 0,
    }

    if intern_obj:
        # Internship days remaining
        if intern_obj.end_date:
            context["days_remaining"] = (intern_obj.end_date - timezone.now().date()).days

        # Assignment progress
        if hasattr(intern_obj, "assignments"):
            total = intern_obj.assignments.count()
            done = intern_obj.assignments.filter(status="completed").count()
            context["assignment_progress"] = int((done / total) * 100) if total > 0 else 0

        # Log progress
        if hasattr(intern_obj, "logs"):
            total = intern_obj.logs.count()
            done = intern_obj.logs.filter(status="completed").count()
            context["log_progress"] = int((done / total) * 100) if total > 0 else 0

        context["pending_approval"] = max(0, 100 - context["assignment_progress"])

    return render(request, "accounts/dashboard.html", context)


@login_required
def profile(request):
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.save()
        messages.success(request, 'Your profile has been updated successfully!')
        return redirect('accounts:profile')

    return render(request, 'accounts/profile.html', {"user": request.user})
