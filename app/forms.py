from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django_recaptcha.fields import ReCaptchaField
from .models import UserProfile


class UserForm(UserCreationForm):

    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'password1',
            'password2'
        ]

    def save(self, commit=True):
        user = super().save(commit=False)

        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']

        if commit:
            user.save()

        return user


class ProfileForm(forms.ModelForm):
    captcha = ReCaptchaField(label='Security verification')

    class Meta:
        model = UserProfile

        fields = [
            'profile_picture',
            'age',
            'gender',
            'phone_number',
            'address',
            'bio'
        ]

        widgets = {
            'profile_picture': forms.ClearableFileInput(
                attrs={'class': 'form-control'}
            ),

            'age': forms.NumberInput(
                attrs={'class': 'form-control'}
            ),

            'gender': forms.TextInput(
                attrs={'class': 'form-control'}
            ),

            'phone_number': forms.TextInput(
                attrs={'class': 'form-control'}
            ),

            'address': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 3
                }
            ),

            'bio': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 3
                }
            )
        }


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
        ]


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = [
            'profile_picture',
            'age',
            'gender',
            'phone_number',
            'address',
            'bio',
        ]