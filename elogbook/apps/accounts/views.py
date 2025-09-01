
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib.auth import authenticate, login
from django.db.models import Count, Q
from django.urls import reverse
from datetime import timedelta
from django.http import HttpResponse
from .forms import UserSettingsForm
from elogbook.apps.assignments.models import AssignmentModal
import logging
from django.contrib.auth import logout
from django.http import HttpResponseForbidden

# FIXED: Import from the correct app
from elogbook.apps.logbook.models import LogbookTemplate, StudentLogbook
from  elogbook.apps.assignments.forms import AssignmentCreateForm
from .forms import AssignmentSubmissionForm

logger = logging.getLogger(__name__)

def custom_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            
        
            role = str(getattr(user, "role", "")).upper()
            print(f"LOGIN: {user.username}, Role: {role}, Has supervisor: {hasattr(user, 'supervisor_profile')}")
            
            
            if role == "SUPERVISOR" and hasattr(user, "supervisor_profile"):
                print("→ Redirecting to SUPERVISION dashboard")
                return redirect('supervision:dashboard')
            elif user.is_staff or user.is_superuser:
                print("→ Redirecting to ADMIN panel")
                return redirect('admin:index')  
            else:
                print("→ Redirecting to ACCOUNTS dashboard")
                return redirect('accounts:dashboard') 
            
        else:
            return render(request, 'accounts/login.html', {'error': 'Invalid credentials'})
    
    return render(request, 'accounts/login.html')

def home(request):
    return render(request, 'accounts/home.html')


@login_required
def dashboard(request):

    intern_obj = getattr(request.user, "intern_profile", None)
    internLoged = AssignmentModal.objects.filter(intern=intern_obj) if intern_obj else AssignmentModal.objects.none()
    # user = request.user
    # role = str(getattr(user, "role", "")).upper()

    # if role == "SUPERVISOR" and hasattr(user, "supervisor_profile"):
    #     return redirect("supervision:dashboard")

    # if role == "ADMIN" or user.is_staff or user.is_superuser:
    #     return redirect("admin:index")

    intern_obj = getattr(user, "intern_profile", None)
    
    # Add logbook data
    recent_logbooks = StudentLogbook.objects.filter(
        student=user
    ).select_related('template').order_by('-updated_at')[:5]
    
    # Calculate logbook statistics
    total_weeks = 12  # Example: 12-week internship
    completed_logbooks = StudentLogbook.objects.filter(
        student=user,
        status='approved'
    ).count()
    in_progress_logbooks = StudentLogbook.objects.filter(
        student=user,
        status='draft'
    ).count()
    pending_logbooks = StudentLogbook.objects.filter(
        student=user,
        status='submitted'
    ).count()
    
    # Calculate logbook progress percentage
    logbook_progress = min(100, int((completed_logbooks / total_weeks) * 100)) if total_weeks > 0 else 0

    context = {
        "internloged":internLoged,
        'assignmentsSubmitForm': AssignmentCreateForm,
        # "user": user,
        # "current_date": timezone.now().strftime("%B %d, %Y"),
        # "role_name": role,
        # "days_remaining": 0,
        # "supervisor": getattr(intern_obj, "supervisor", None) if intern_obj else None,
        # "assignment_progress": 0,
        # "log_progress": 0,
        # "pending_approval": 0,
        "recent_assignments": [],
        "recent_activities": [],
        "pending_reviews_count": 0,
        
        # New logbook context variables
        "recent_logbooks": recent_logbooks,
        "logbook_progress": logbook_progress,
        "total_weeks": total_weeks,
        "completed_logbooks": completed_logbooks,
        "in_progress_logbooks": in_progress_logbooks,
        "pending_logbooks": pending_logbooks,
    }

    if intern_obj:
        today = timezone.now().date()
        
        if intern_obj.end_date:
            days_remaining = (intern_obj.end_date - today).days
            context["days_remaining"] = max(0, days_remaining)  

        try:
            from assignments.models import Assignment  
            total_assignments = Assignment.objects.filter(intern=intern_obj).count()
            completed_assignments = Assignment.objects.filter(
                intern=intern_obj, 
                status='approved'
            ).count()
            
            if total_assignments > 0:
                context["assignment_progress"] = int((completed_assignments / total_assignments) * 100)
            else:
                context["assignment_progress"] = 0
                
            
            context["recent_assignments"] = Assignment.objects.filter(
                intern=intern_obj
            ).order_by('-created_at')[:5]
            
        except Exception as e:
            logger.error(f"Error loading assignments: {e}")
            context["assignment_progress"] = 0

        
        try:
            from logs.models import LogEntry  
            total_logs = LogEntry.objects.filter(intern=intern_obj).count()
            approved_logs = LogEntry.objects.filter(
                intern=intern_obj, 
                status='approved'
            ).count()
            
            if total_logs > 0:
                context["log_progress"] = int((approved_logs / total_logs) * 100)
            else:
                context["log_progress"] = 0
                
        except Exception as e:
            logger.error(f"Error loading logs: {e}")
            context["log_progress"] = 0

    #     context["pending_approval"] = max(0, 100 - context["assignment_progress"])

        try:
            seven_days_ago = today - timedelta(days=7)
            
            recent_logs = LogEntry.objects.filter(
                intern=intern_obj,
                created_at__gte=seven_days_ago
            ).order_by('-created_at')[:5]
            
            for log in recent_logs:
                context["recent_activities"].append({
                    'description': f"Submitted weekly log for week {log.week_number}",
                    'timestamp': log.created_at,
                    'icon': 'bi-journal-text'
                })
            
            # Assignment activities
            recent_assign_activities = Assignment.objects.filter(
                intern=intern_obj,
                created_at__gte=seven_days_ago
            ).order_by('-created_at')[:5]
            
            for assignment in recent_assign_activities:
                action = "submitted" if assignment.status == 'submitted' else "completed"
                context["recent_activities"].append({
                    'description': f"{action} assignment: {assignment.title}",
                    'timestamp': assignment.created_at,
                    'icon': 'bi-list-task'
                })
            
            context["recent_activities"].sort(key=lambda x: x['timestamp'], reverse=True)
            context["recent_activities"] = context["recent_activities"][:5]  
            
        except Exception as e:
            logger.error(f"Error loading recent activities: {e}")

        try:
            pending_assignments = Assignment.objects.filter(
                intern=intern_obj,
                status='submitted'
            ).count()
            
            pending_logs = LogEntry.objects.filter(
                intern=intern_obj,
                status='submitted'
            ).count()
            
            context["pending_reviews_count"] = pending_assignments + pending_logs
            
        except Exception as e:
            logger.error(f"Error counting pending reviews: {e}")

        try:
            seven_days_ago = today - timedelta(days=7)
            
            recent_logs = LogEntry.objects.filter(
                intern=intern_obj,
                created_at__gte=seven_days_ago
            ).order_by('-created_at')[:5]
            
            for log in recent_logs:
                context["recent_activities"].append({
                    'description': f"Submitted weekly log for week {log.week_number}",
                    'timestamp': log.created_at,
                    'icon': 'bi-journal-text'
                })
            
            # Assignment activities
            recent_assign_activities = Assignment.objects.filter(
                intern=intern_obj,
                created_at__gte=seven_days_ago
            ).order_by('-created_at')[:5]
            
            for assignment in recent_assign_activities:
                action = "submitted" if assignment.status == 'submitted' else "completed"
                context["recent_activities"].append({
                    'description': f"{action} assignment: {assignment.title}",
                    'timestamp': assignment.created_at,
                    'icon': 'bi-list-task'
                })
            
            context["recent_activities"].sort(key=lambda x: x['timestamp'], reverse=True)
            context["recent_activities"] = context["recent_activities"][:5]  
            
        except Exception as e:
            logger.error(f"Error loading recent activities: {e}")

        try:
            pending_assignments = Assignment.objects.filter(
                intern=intern_obj,
                status='submitted'
            ).count()
            
            pending_logs = LogEntry.objects.filter(
                intern=intern_obj,
                status='submitted'
            ).count()
            
            context["pending_reviews_count"] = pending_assignments + pending_logs
            
        except Exception as e:
            logger.error(f"Error counting pending reviews: {e}")

    return render(request, "accounts/dashboard.html", context)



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


@login_required
def settings(request):
    user = request.user

    if request.method == 'POST':
        form = UserSettingsForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Settings saved successfully.')
            response = redirect('accounts:settings')
            # Persist theme choice to a cookie so non-auth pages (login) can also pick it up.
            try:
                response.set_cookie('site_theme', user.theme or 'light', max_age=30*24*3600)
            except Exception:
                pass
            return response
    else:
        form = UserSettingsForm(instance=user)

    return render(request, 'accounts/settings.html', {"user": user, 'form': form})


@login_required
def delete_account(request):
    user = request.user
    if request.method == 'POST':
        # Soft-delete: mark inactive and logout
        user.is_active = False
        user.save()
        logout(request)
        messages.success(request, 'Your account has been deactivated.')
        return redirect('accounts:home')

    return render(request, 'accounts/confirm_delete.html', {"user": user})


@login_required
def remove_profile_picture(request):
    user = request.user
    if request.method != 'POST':
        return HttpResponseForbidden()

    if user.profile_picture:
        user.profile_picture.delete(save=False)
        user.profile_picture = None
        user.save()
        messages.success(request, 'Profile picture removed.')

    return redirect('accounts:settings')


@login_required
def settings(request):
    user = request.user

    if request.method == 'POST':
        form = UserSettingsForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Settings saved successfully.')
            response = redirect('accounts:settings')
            # Persist theme choice to a cookie so non-auth pages (login) can also pick it up.
            try:
                response.set_cookie('site_theme', user.theme or 'light', max_age=30*24*3600)
            except Exception:
                pass
            return response
    else:
        form = UserSettingsForm(instance=user)

    return render(request, 'accounts/settings.html', {"user": user, 'form': form})


@login_required
def delete_account(request):
    user = request.user
    if request.method == 'POST':
        # Soft-delete: mark inactive and logout
        user.is_active = False
        user.save()
        logout(request)
        messages.success(request, 'Your account has been deactivated.')
        return redirect('accounts:home')

    return render(request, 'accounts/confirm_delete.html', {"user": user})


@login_required
def remove_profile_picture(request):
    user = request.user
    if request.method != 'POST':
        return HttpResponseForbidden()

    if user.profile_picture:
        user.profile_picture.delete(save=False)
        user.profile_picture = None
        user.save()
        messages.success(request, 'Profile picture removed.')

    return redirect('accounts:settings')


# def viewAsignments(request):
#     return render(request, 'accounts/viewAssignments.html')




def submitassignment(request, pk):
    # Get the assignment instance
    assignment = AssignmentModal.objects.get(id=pk)
    form=AssignmentSubmissionForm()

    if request.method == "POST":
        form = AssignmentSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            submission = form.save(commit=False)
            submission.intern = request.user           # save logged-in user
            submission.assignment = assignment   
            assignment.is_submitted =True      # save the assignment
            submission.save()

            messages.success(request, "Assignment submitted successfully.")
            return redirect('accounts:dashboard')
        else:
            messages.error(request, "Error submitting your assignment.")
    else:
        form = AssignmentSubmissionForm()

    context = {
        "form": form,
    }
    return render(request, "accounts/submit_assignment.html", context)