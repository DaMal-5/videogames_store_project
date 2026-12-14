from django.contrib import admin

from .models import Friendship, Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("game", "user", "recommended", "created_at")
    list_filter = ("recommended",)


@admin.register(Friendship)
class FriendshipAdmin(admin.ModelAdmin):
    list_display = ("user_low", "user_high", "requested_by", "status", "created_at")
    list_filter = ("status",)
