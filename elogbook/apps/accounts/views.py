# elogbook/apps/accounts/views.py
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
            # redirect to accounts dashboard (interns/users)
            return redirect('accounts:dashboard')
        else:
            return render(request, 'accounts/login.html', {'error': 'Invalid credentials'})

    return render(request, 'accounts/login.html')


def home(request):
    return render(request, 'accounts/home.html')


@login_required
def dashboard(request):
    """
    Accounts dashboard: ONLY render the intern/user dashboard here.
    Supervisors and Admins will be redirected to their respective apps.
    """
    user = request.user

    # Normalize role to safe uppercase string (works for str, enum, choices)
    raw_role = getattr(user, 'role', '')
    if hasattr(raw_role, 'name'):
        role_str = raw_role.name
    else:
        role_str = str(raw_role)
    role_name = (role_str or '').upper()

    # Debug prints for local testing
    logger.debug("ACCOUNTS.DASHBOARD: user=%s raw_role=%r role_name=%s", user.username, raw_role, role_name)
    print("ACCOUNTS.DASHBOARD:", user.username, "raw_role=", raw_role, "role_name=", role_name)

    # Redirect supervisors to supervision app
    if role_name == "SUPERVISOR":
        try:
            return redirect(reverse('supervision:dashboard'))
        except Exception:
            return redirect('/supervision/')

    # Redirect admins/staff to Django admin
    if role_name == "ADMIN" or user.is_staff or user.is_superuser:
        try:
            return redirect(reverse('admin:index'))
        except Exception:
            return redirect('/admin/')

    # Otherwise render the accounts (intern/user) dashboard
    context = {
        'user': user,
        'current_date': timezone.now().strftime("%B %d, %Y"),
        'role_name': role_name,
    }

    # Attempt to find an intern related object (common reverse names)
    intern_obj = None
    for attr in ('intern_profile', 'intern', 'intern_set'):
        if hasattr(user, attr):
            val = getattr(user, attr)
            if attr.endswith('_set'):
                try:
                    intern_obj = val.first()
                except Exception:
                    intern_obj = None
            else:
                intern_obj = val
            if intern_obj:
                break

    # Populate intern-specific context (safe / guarded)
    if intern_obj:
        # days_remaining
        days_remaining = None
        end_date = getattr(intern_obj, 'end_date', None)
        try:
            if end_date:
                days_remaining = (end_date - timezone.now().date()).days
        except Exception:
            days_remaining = None

        # assignment progress (safe)
        try:
            if hasattr(intern_obj, 'assignments'):
                total_assignments = intern_obj.assignments.count()
                completed_assignments = intern_obj.assignments.filter(status='completed').count()
            else:
                total_assignments = 0
                completed_assignments = 0
            assignment_progress = int((completed_assignments / total_assignments) * 100) if total_assignments > 0 else 0
        except Exception:
            assignment_progress = 0

        # log progress (safe)
        try:
            if hasattr(intern_obj, 'logs'):
                total_logs = intern_obj.logs.count()
                completed_logs = intern_obj.logs.filter(status='completed').count()
            else:
                total_logs = 0
                completed_logs = 0
            log_progress = int((completed_logs / total_logs) * 100) if total_logs > 0 else 0
        except Exception:
            log_progress = 0

        pending_approval = max(0, 100 - assignment_progress)

        context.update({
            'days_remaining': days_remaining,
            'supervisor': getattr(intern_obj, 'supervisor', None),
            'assignment_progress': assignment_progress,
            'log_progress': log_progress,
            'pending_approval': pending_approval,
        })

    else:
        # No intern object found — safe defaults so template won't crash
        context.update({
            'days_remaining': None,
            'supervisor': None,
            'assignment_progress': 0,
            'log_progress': 0,
            'pending_approval': 0,
        })

    return render(request, 'accounts/dashboard.html', context)
