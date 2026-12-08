from django.contrib import messages
from django.db import transaction
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                user.get_profile()
            messages.success(request, "Регистрация прошла успешно. Теперь войдите.")
            return redirect("accounts:login")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})

@login_required
def profile(request):
    profile = request.user.get_profile()
    return render(request, "accounts/profile.html", {"profile": profile})