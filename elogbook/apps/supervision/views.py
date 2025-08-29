from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
import logging
@login_required
def dashboard(request):
    user = request.user
    
    print(f"DEBUG: User: {user}")
    print(f"DEBUG: User role: {user.role}")
    print(f"DEBUG: Has supervisor_profile: {hasattr(user, 'supervisor_profile')}")
    

    if not hasattr(user, 'supervisor_profile'):
        messages.error(request, "No supervisor profile found.")
        context = {
            'supervisor': None,
            'total_interns': 0,
            'current_date': timezone.now().strftime("%B %d, %Y"),
            'pending_reviews': 0,
            'completed_tasks': 0,
            'active_assignments': 0,
            'recent_interns': [],
            'recent_activities': [],
        }
        return render(request, 'supervision/dashboard.html', context)
    
    
    if user.role != 'SUPERVISOR':
        messages.error(request, f"Wrong role. Your role: '{user.role}', needed: 'SUPERVISOR'")
        context = {
            'supervisor': None,
            'total_interns': 0,
            'current_date': timezone.now().strftime("%B %d, %Y"),
            'pending_reviews': 0,
            'completed_tasks': 0,
            'active_assignments': 0,
            'recent_interns': [],
            'recent_activities': [],
        }
        return render(request, 'supervision/dashboard.html', context)
    
    try:
        supervisor = user.supervisor_profile
        print(f"DEBUG: Supervisor: {supervisor}")
        
        interns = supervisor.interns.all().select_related('user', 'university')
        print(f"DEBUG: Interns queryset: {interns}")
        print(f"DEBUG: Interns count: {interns.count()}")
        
        total_interns = interns.count()
        
        context = {
            'supervisor': supervisor,
            'total_interns': total_interns,
            'current_date': timezone.now().strftime("%B %d, %Y"),
            'pending_reviews': 0,
            'completed_tasks': 0,
            'active_assignments': 0,
            'recent_interns': interns[:5],
            'recent_activities': [],
        }
        
        print(f"DEBUG: Context total_interns: {context['total_interns']}")
        
        return render(request, 'supervision/dashboard.html', context)
        
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Error in supervisor dashboard: {e}")
        print(f"DEBUG ERROR: {e}")
        
        messages.error(request, f"Error loading dashboard: {e}")
        context = {
            'supervisor': None,
            'total_interns': 0,
            'current_date': timezone.now().strftime("%B %d, %Y"),
            'pending_reviews': 0,
            'completed_tasks': 0,
            'active_assignments': 0,
            'recent_interns': [],
            'recent_activities': [],
        }
        return render(request, 'supervision/dashboard.html', context)
    
@login_required
def intern_list(request):
    """Display all interns assigned to the supervisor"""
    user = request.user
    
    if not hasattr(user, 'supervisor_profile') or user.role != user.Role.SUPERVISOR:
        messages.error(request, "Access denied. Supervisor privileges required.")
        return redirect('accounts:dashboard')
    
    try:
        supervisor = user.supervisor_profile
        interns = supervisor.interns.all().select_related('user', 'university')
        
        context = {
            'supervisor': supervisor,
            'interns': interns,
            'total_interns': interns.count(),
        }
        
        return render(request, 'supervision/intern_list.html', context)
        
    except Exception as e:
        logger.error(f"Error loading intern list: {e}")
        messages.error(request, "An error occurred while loading intern list.")
        return redirect('supervision:dashboard')