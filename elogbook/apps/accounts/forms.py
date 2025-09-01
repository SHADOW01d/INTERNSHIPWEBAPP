from django import forms
from .models import SubmittedAssignment

class AssignmentSubmissionForm(forms.ModelForm):
    class Meta:
        model = SubmittedAssignment
        fields = ['submission_file', 'comments']  # must match model fields
