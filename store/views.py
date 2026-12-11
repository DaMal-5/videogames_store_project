from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalog.models import Game

from .models import WishlistEntry
from .services import owns_game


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
