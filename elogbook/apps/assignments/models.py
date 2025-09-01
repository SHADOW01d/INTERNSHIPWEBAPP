from django.db import models
# from django.contrib.auth.models import User 
# Create your models here.

# internList =[
#     ('Alice Johnson', 'Alice Johnson'),
#     ('Bob Smith', 'Bob Smith'),
#     ('Charlie Brown', 'Charlie Brown'),
#     ('Diana Prince', 'Diana Prince'),
#     ('Ethan Hunt', 'Ethan Hunt'),
# ]


class AssignmentModal(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    # intern = models.CharField(max_length=255, choices=internList)
    def get_intern_model():
        from elogbook.apps.accounts.models import Intern
        return Intern

    intern = models.ForeignKey(
        'accounts.Intern',
        on_delete=models.CASCADE,
        related_name="assignments"
    )
    deadline = models.DateTimeField(auto_now_add=False, auto_now=False)
    status = models.CharField(max_length=50, default='pending')
    assigment_file = models.FileField(upload_to='assignments/', blank=True, null=True)
    is_submitted = models.BooleanField(default=False)

    def __str__(self):
        return self.title

