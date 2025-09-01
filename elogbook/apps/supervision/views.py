
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from elogbook.apps.assignments.models import AssignmentModal

from  elogbook.apps.assignments.forms import AssignmentCreateForm
from  elogbook.apps.accounts.models import SubmittedAssignment
@login_required
def dashboard(request):
    

    supervisor = request.user.supervisor_profile
    submission = SubmittedAssignment.objects.all()

    if request.method == "POST":
        form = AssignmentCreateForm(request.POST)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.supervisor = supervisor
            assignment.save()
            return redirect('supervision:dashboard')
        else:
            assignmentForm = form
    else:
        assignmentForm = AssignmentCreateForm()


    context = {
        'submission': submission,
        'assignmentForm': AssignmentCreateForm,
        'supervisor': supervisor,
        'total_interns': supervisor.interns.count(),
        'my_interns': supervisor.interns.all()[:10],
        'current_date': timezone.now().strftime("%B %d, %Y"),
    }
    return render(request, 'supervision/dashboard.html', context)



def view_submittedTasks(request, pk):
    submission = SubmittedAssignment.objects.get(id=pk)
    assignment = submission.assignment  # linked AssignmentModal

    if request.method == "POST":
        action = request.POST.get("status")

        if action == "approved":
            assignment.status = "completed"
            assignment.is_submitted = True
            submission.status = "approved"
        elif action == "rejected":
            assignment.status = "rejected"
            assignment.is_submitted = False
            submission.status = "rejected"
            messages.warning(request, "Assignment rejected.")

        assignment.save()
        submission.save()
        return redirect("supervision:dashboard")

    # return redirect(request.META.get('HTTP_REFERER', 'supervision:dashboard'))

    context = {
        'submission': submission
    }
    return render(request, 'supervision/view_submittedTask.html', context)