from django.urls import path

from . import views

app_name = "store"

urlpatterns = [
    path("wishlist/", views.wishlist, name="wishlist"),
    path("wishlist/add/<int:game_id>/", views.wishlist_add, name="wishlist_add"),
    path("wishlist/remove/<int:game_id>/", views.wishlist_remove, name="wishlist_remove"),

    path("cart/", views.cart, name="cart"),
    path("cart/add/<int:game_id>/", views.cart_add, name="cart_add"),
    path("cart/remove/<int:game_id>/", views.cart_remove, name="cart_remove"),

    path("checkout/", views.checkout, name="checkout"),
]
