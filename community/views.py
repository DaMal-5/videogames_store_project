from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from catalog.models import Game
from store.services import owns_game

from .forms import ReviewForm
from .models import Review


def back_to_game(game):
    """Куда вернуться после действия с обзором."""
    if game.is_active:
        return redirect("catalog:detail", game.id)
    return redirect("catalog:list")


@login_required
def review_create(request, game_id):
    game = get_object_or_404(Game, pk=game_id, is_active=True)
    if not owns_game(request.user, game):
        messages.error(request, "Писать обзоры могут только владельцы игры.")
        return redirect("catalog:detail", game.id)

    if Review.objects.filter(user=request.user, game=game).exists():
        messages.info(request, "Вы уже написали обзор на эту игру.")
        return redirect("catalog:detail", game.id)

    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.game = game
            try:
                with transaction.atomic():
                    review.save()
            except IntegrityError:
                messages.error(
                    request, "Не удалось сохранить обзор: он уже существует."
                )
                return redirect("catalog:detail", game.id)

            messages.success(request, "Обзор опубликован.")
            return redirect("catalog:detail", game.id)
    else:
        form = ReviewForm()

    context = {
        "form": form,
        "game": game,
        "is_edit": False,
        "back_url": reverse("catalog:detail", args=[game.id]),
    }
    return render(request, "community/review_form.html", context)
