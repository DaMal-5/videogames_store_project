from django.urls import path

from . import views

app_name = "community"

urlpatterns = [
    path("games/<int:game_id>/review/", views.review_create, name="review_create"),
]
