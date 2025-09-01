# assignments/views.py
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Assignment
from .forms import AssignmentSubmissionForm, AssignmentCreateForm


# @login_required
def intern_assignments(request):
    assignments = Assignment.objects.filter(intern=request.user)
    if request.method == 'POST':
        form = AssignmentCreateForm(request.POST)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.intern = request.user
            assignment.save()
            messages.success(request, 'Assignment created successfully.')
            return redirect('dashboard')
    else:
        form = AssignmentCreateForm()
    return render(request, 'assignments/intern_assignments.html', {
        'assignments': assignments,
        'form': form
    })

