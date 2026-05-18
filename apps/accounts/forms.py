   

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Profile


class RegisterForm(UserCreationForm):
                                                      

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email


class ProfileForm(forms.ModelForm):
                               

    class Meta:
        model = Profile
        fields = ["bio", "avatar", "website", "location"]
        widgets = {
            "bio": forms.Textarea(attrs={
                "rows": 5,
                "placeholder": "Tell us about yourself... (Markdown supported)",
                "class": "form-control markdown-input",
            }),
            "website": forms.URLInput(attrs={
                "placeholder": "https://yoursite.com",
                "class": "form-control",
            }),
            "location": forms.TextInput(attrs={
                "placeholder": "City, Country",
                "class": "form-control",
            }),
        }
