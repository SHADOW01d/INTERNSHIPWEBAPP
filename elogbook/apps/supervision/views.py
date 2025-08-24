# elogbook/apps/supervision/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
# supervision/views.py
@login_required
def dashboard(request):
    # Remove this redirect - login already handled it
    # if request.user.role != request.user.Role.SUPERVISOR or not hasattr(request.user, 'supervisor_profile'):
    #     return redirect('accounts:dashboard')

    supervisor = request.user.supervisor_profile
    context = {
        'supervisor': supervisor,
        'total_interns': supervisor.interns.count(),
        'my_interns': supervisor.interns.all()[:10],
        'current_date': timezone.now().strftime("%B %d, %Y"),
    }
    return render(request, 'supervision/dashboard.html', context)