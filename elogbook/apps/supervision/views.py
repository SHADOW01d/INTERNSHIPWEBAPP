import logging
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone

logger = logging.getLogger('supervision')

@login_required
def dashboard(request):
    user = request.user
    logger.debug(f"User: {user}")
    logger.debug(f"User role: {user.role}")
    logger.debug(f"Has supervisor_profile: {hasattr(user, 'supervisor_profile')}")

    if not hasattr(user, 'supervisor_profile'):
        messages.error(request, "No supervisor profile found.")
        logger.warning(f"User {user} tried to access dashboard without supervisor profile.")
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
        logger.warning(f"User {user} with role {user.role} tried to access supervisor dashboard.")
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
        interns = supervisor.interns.all().select_related('user', 'university')
        total_interns = interns.count()

        logger.info(f"Supervisor {supervisor} dashboard loaded. Total interns: {total_interns}")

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
        return render(request, 'supervision/dashboard.html', context)

    except Exception as e:
        logger.error(f"Error loading supervisor dashboard for user {user}: {e}", exc_info=True)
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
    user = request.user
    if not hasattr(user, 'supervisor_profile') or user.role != user.Role.SUPERVISOR:
        messages.error(request, "Access denied. Supervisor privileges required.")
        logger.warning(f"User {user} tried to access intern list without supervisor privileges.")
        return redirect('accounts:dashboard')

    try:
        supervisor = user.supervisor_profile
        interns = supervisor.interns.all().select_related('user', 'university')
        logger.info(f"Supervisor {supervisor} loaded intern list. Total interns: {interns.count()}")

        context = {
            'supervisor': supervisor,
            'interns': interns,
            'total_interns': interns.count(),
        }
        return render(request, 'supervision/intern_list.html', context)

    except Exception as e:
        logger.error(f"Error loading intern list for supervisor {user}: {e}", exc_info=True)
        messages.error(request, "An error occurred while loading intern list.")
        return redirect('supervision:dashboard')
