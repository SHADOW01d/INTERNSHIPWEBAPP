from django.db import models
from django.conf import settings
from django.core.files.storage import FileSystemStorage
import os

def logbook_template_path(instance, filename):
    return f'logbooks/templates/{filename}'

def student_logbook_path(instance, filename):
    return f'logbooks/students/{instance.student.id}/{filename}'

class LogbookTemplate(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    word_file = models.FileField(
        upload_to=logbook_template_path,
        storage=FileSystemStorage(),
        help_text="Upload a Word document (.docx) template for the logbook"
    )
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-created_at']

class StudentLogbook(models.Model):
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('submitted', 'Submitted for Review'),
        ('under_review', 'Under Review'),
        ('approved', 'Approved'),
        ('changes_requested', 'Changes Requested'),
    )

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='student_logbooks'
    )
    supervisor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='supervisor_logbooks',
        null=True,
        blank=True
    )
    template = models.ForeignKey(LogbookTemplate, on_delete=models.CASCADE)
    word_file = models.FileField(
        upload_to=student_logbook_path,
        storage=FileSystemStorage(),
        null=True,
        blank=True
    )
    pdf_file = models.FileField(
        upload_to=student_logbook_path,
        storage=FileSystemStorage(),
        null=True,
        blank=True
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    supervisor_feedback = models.TextField(blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.template.name}"

    class Meta:
        ordering = ['-submitted_at']
        unique_together = ['student', 'template']