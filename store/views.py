from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalog.models import Game

from .cart import add_to_cart, build_cart_lines, cart_total, clear_cart, get_cart_ids, remove_from_cart
from .models import LibraryEntry, Order, WishlistEntry
from .services import create_order, owns_game


@login_required
def wishlist(request):
    entries = WishlistEntry.objects.filter(user=request.user).select_related("game")
    return render(request, "store/wishlist.html", {"entries": entries})


@require_POST
@login_required
def wishlist_add(request, game_id):
    game = get_object_or_404(Game, pk=game_id, is_active=True)
    if owns_game(request.user, game):
        messages.info(request, "Эта игра уже есть в вашей библиотеке.")
    else:
        _, created = WishlistEntry.objects.get_or_create(user=request.user, game=game)
        if created:
            messages.success(request, f"«{game.title}» добавлена в список желаемого.")
        else:
            messages.info(request, "Эта игра уже в списке желаемого.")
    return redirect("catalog:detail", game.id)


@require_POST
@login_required
def wishlist_remove(request, game_id):
    WishlistEntry.objects.filter(user=request.user, game_id=game_id).delete()
    messages.success(request, "Игра убрана из списка желаемого.")
    return redirect("store:wishlist")


def cart(request):
    ids = get_cart_ids(request.session)
    lines = build_cart_lines(request.user, ids)
    context = {
        "lines": lines,
        "total": cart_total(lines),
        "has_problems": any(line["problem"] for line in lines),
    }
    return render(request, "store/cart.html", context)


@require_POST
def cart_add(request, game_id):
    game = get_object_or_404(Game, pk=game_id, is_active=True)
    if owns_game(request.user, game):
        messages.info(request, "Эта игра уже есть в вашей библиотеке.")
        return redirect("catalog:detail", game.id)
    if add_to_cart(request.session, game.id):
        messages.success(request, f"«{game.title}» добавлена в корзину.")
    else:
        messages.info(request, "Эта игра уже в корзине.")
    return redirect("store:cart")


@require_POST
def cart_remove(request, game_id):
    remove_from_cart(request.session, game_id)
    messages.success(request, "Игра удалена из корзины.")
    return redirect("store:cart")


@login_required
def checkout(request):
    ids = get_cart_ids(request.session)
    lines = build_cart_lines(request.user, ids)
    if not lines:
        messages.info(request, "Корзина пуста.")
        return redirect("store:cart")
    if any(line["problem"] for line in lines):
        messages.error(request, "В корзине есть недоступные игры. Удалите их и повторите.")
        return redirect("store:cart")

    games = [line["game"] for line in lines]
    if request.method == "POST":
        try:
            order = create_order(request.user, games)
        except IntegrityError:
            # Сюда попадаем уже после выхода из transaction.atomic(): ничего не сохранилось
            messages.error(
                request, "Не удалось оформить заказ: возможно, игра уже куплена. Проверьте корзину."
            )
            return redirect("store:cart")
        clear_cart(request.session)
        messages.success(request, f"Покупка оформлена. Номер заказа: {order.id}.")
        return redirect("store:order_detail", order.id)
    return render(request, "store/checkout.html", {"games": games, "total": cart_total(lines)})


@login_required
def library(request):
    entries = LibraryEntry.objects.filter(user=request.user).select_related("game")
    return render(request, "store/library.html", {"entries": entries})


@login_required
def orders(request):
    user_orders = Order.objects.filter(user=request.user).prefetch_related("items")
    return render(request, "store/orders.html", {"orders": user_orders})


@login_required
def order_detail(request, order_id):
    # Ищем сразу по ID и по пользователю: чужой заказ даст 404
    order = get_object_or_404(
        Order.objects.prefetch_related("items__game"), pk=order_id, user=request.user
    )
    return render(request, "store/order_detail.html", {"order": order})
