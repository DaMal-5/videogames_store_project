from django.urls import path

from . import views

app_name = "community"

urlpatterns = [
    path("games/<int:game_id>/review/", views.review_create, name="review_create"),
    path("reviews/<int:review_id>/edit/", views.review_edit, name="review_edit"),
    path("reviews/<int:review_id>/delete/", views.review_delete, name="review_delete"),
    path("people/", views.user_search, name="user_search"),
    path("users/<int:user_id>/", views.public_profile, name="public_profile"),
    path("friends/", views.friends, name="friends"),
    path("friends/request/<int:user_id>/", views.friend_request, name="friend_request"),
    path("friends/<int:friendship_id>/accept/", views.friend_accept, name="friend_accept"),
    path("friends/<int:friendship_id>/decline/", views.friend_decline, name="friend_decline"),
    path("friends/<int:friendship_id>/remove/", views.friend_remove, name="friend_remove"),
]
