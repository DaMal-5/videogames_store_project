from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Profile, User

class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False

@admin.register(User)
class MyUserAdmin(UserAdmin):
    inlines = [ProfileInline]
    list_display = ("username", "email", "is_staff")
    add_fieldsets = UserAdmin.add_fieldsets + ((None, {"fields": ("email",)}),)