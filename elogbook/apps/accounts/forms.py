from django import forms
from django.core.exceptions import ValidationError
from .models import User, SubmittedAssignment
from PIL import Image


def validate_image(file):
    max_size = 2 * 1024 * 1024  # 2 MB
    if file.size > max_size:
        raise ValidationError('Image file too large (max 2MB).')


class UserSettingsForm(forms.ModelForm):
    # Keep profile_picture optional (we won't move upload UI to profile per user request)
    profile_picture = forms.ImageField(required=False, validators=[validate_image])

    class Meta:
        model = User
        # Keep fields to previous state (exclude notification toggles)
        fields = ['profile_picture', 'phone_number', 'theme']

    def save(self, commit=True):
        user = super().save(commit=False)

        # If a profile picture was uploaded, optionally resize it
        pic = self.cleaned_data.get('profile_picture')
        if pic:
            try:
                image = Image.open(pic)
                image.thumbnail((512, 512))
                # Save back to the InMemoryUploadedFile
                from io import BytesIO
                from django.core.files.uploadedfile import InMemoryUploadedFile
                buffer = BytesIO()
                image_format = image.format if image.format else 'PNG'
                image.save(buffer, format=image_format)
                buffer.seek(0)
                file_obj = InMemoryUploadedFile(buffer, 'ImageField', pic.name, pic.content_type, buffer.getbuffer().nbytes, None)
                user.profile_picture = file_obj
            except Exception:
                # If Pillow fails for some reason, keep the original file
                user.profile_picture = pic

        if commit:
            user.save()

        return user

class AssignmentSubmissionForm(forms.ModelForm):
    class Meta:
        model = SubmittedAssignment
        fields = ['submission_file', 'comments']
