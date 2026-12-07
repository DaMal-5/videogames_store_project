from django.contrib import admin

from .models import Game


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ("title", "developer", "genre", "price", "is_active")
    list_filter = ("genre", "is_active")
    search_fields = ("title", "developer")