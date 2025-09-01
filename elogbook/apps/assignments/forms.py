# assignments/forms.py
from django import forms
from .models import AssignmentModal

class AssignmentSubmissionForm(forms.ModelForm):
    ... # Keep your existing form


class AssignmentCreateForm(forms.ModelForm):


    class Meta:
        model = AssignmentModal
        fields = ['title', 'description', 'intern', 'deadline']
        row_classes = {
            'description': 'row-1',
        }
        widgets = {
            'deadline': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 1, 'class': 'form-control'}),
        }
        widgets = {
            'deadline': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }
       

    def __init__(self, *args, **kwargs):
        supervisor = kwargs.pop('supervisor', None)
        super().__init__(*args, **kwargs)
        

        if supervisor:
            self.fields['intern'].queryset = supervisor.interns.all()

        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'