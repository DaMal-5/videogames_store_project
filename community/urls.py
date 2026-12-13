from django.urls import path

from . import views

app_name = "community"

urlpatterns = [
    path("games/<int:game_id>/review/", views.review_create, name="review_create"),
    path("reviews/<int:review_id>/edit/", views.review_edit, name="review_edit"),
    path("reviews/<int:review_id>/delete/", views.review_delete, name="review_delete"),
    path("people/", views.user_search, name="user_search"),
    path("users/<int:user_id>/", views.public_profile, name="public_profile"),
]
