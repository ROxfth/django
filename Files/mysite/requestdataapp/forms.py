from django import forms
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import InMemoryUploadedFile


class UserBioForm(forms.Form):
    """Клас заменяющий форму для ввода инфо о пользователе"""
    name = forms.CharField(label="Your name", max_length=100)
    age = forms.IntegerField(label="Your age", min_value=1, max_value=120)
    bio = forms.CharField(label="Biography", widget=forms.Textarea)


def validate_file_name(file: InMemoryUploadedFile) -> None:
    if file.name and 'virus' in file.name:
        raise ValidationError("file name should not contain 'virus'")


class UploadFileForm(forms.Form):
    """Клас заменяющий форму для загрузки файла"""
    file = forms.FileField(validators=[validate_file_name])

