from django import forms
from django.contrib.auth.models import User
from .models import Post, Response

class RegisterForm(forms.ModelForm):
    email = forms.EmailField(required=True, label='E-mail (на него придёт код)')
    password = forms.CharField(widget=forms.PasswordInput, label='Пароль')

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Пользователь с таким e-mail уже существует.')
        return email

class ConfirmCodeForm(forms.Form):
    code = forms.CharField(max_length=6, label='Код подтверждения из письма')

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'category', 'content']

class ResponseForm(forms.ModelForm):
    class Meta:
        model = Response
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Введите ваш отклик...'}),
        }
