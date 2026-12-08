from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm,
    PasswordResetForm,
    SetPasswordForm,
    UserCreationForm,
)

User = get_user_model()

class BootstrapFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

class RegisterForm(BootstrapFormMixin, UserCreationForm):
    email = forms.EmailField(label="Email", max_length=254)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Пользователь с таким email уже есть.")
        return email

class LoginForm(BootstrapFormMixin, AuthenticationForm):
    pass

class ChangePasswordForm(BootstrapFormMixin, PasswordChangeForm):
    pass

class ResetRequestForm(BootstrapFormMixin, PasswordResetForm):
    pass

class ResetConfirmForm(BootstrapFormMixin, SetPasswordForm):
    pass