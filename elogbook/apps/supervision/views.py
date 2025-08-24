
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
@login_required
def dashboard(request):
    
    supervisor = request.user.supervisor_profile
    context = {
        'supervisor': supervisor,
        'total_interns': supervisor.interns.count(),
        'my_interns': supervisor.interns.all()[:10],
        'current_date': timezone.now().strftime("%B %d, %Y"),
    }
    return render(request, 'supervision/dashboard.html', context)