from django.urls import path
from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.game_list, name="list"),
    path("games/<int:game_id>/", views.game_detail, name="detail"),
]