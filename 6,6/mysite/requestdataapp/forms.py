from django import forms


class UserBioForm(forms.Form):
    """Клас заменяющий форму для ввода инфо о пользователе"""
    name = forms.CharField(label="Your name", max_length=100)
    age = forms.IntegerField(label="Your age", min_value=1, max_value=120)
    bio = forms.CharField(label="Biography", widget=forms.Textarea)
