from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from catalog.models import Game
from accounts.models import Profile
from store.services import owns_game

from .forms import ReviewForm
from .models import Review

User = get_user_model()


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


@login_required
def review_edit(request, review_id):
    # Ищем сразу по ID и по автору: чужой обзор даст 404
    review = get_object_or_404(
        Review.objects.select_related("game"), pk=review_id, user=request.user
    )
    game = review.game
    if request.method == "POST":
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, "Обзор изменён.")
            return back_to_game(game)
    else:
        form = ReviewForm(instance=review)

    back_url = (
        reverse("catalog:detail", args=[game.id])
        if game.is_active
        else reverse("catalog:list")
    )
    context = {"form": form, "game": game, "is_edit": True, "back_url": back_url}
    return render(request, "community/review_form.html", context)


@login_required
def review_delete(request, review_id):
    review = get_object_or_404(
        Review.objects.select_related("game"), pk=review_id, user=request.user
    )
    game = review.game
    if request.method == "POST":
        review.delete()
        messages.success(request, "Обзор удалён.")
        return back_to_game(game)

    # GET: только экран подтверждения, ничего не удаляется
    return render(
        request,
        "community/review_confirm_delete.html",
        {"review": review, "game": game},
    )


@login_required
def user_search(request):
    q = request.GET.get("q", "").strip()
    users = []
    if q:
        users = list(
            User.objects.filter(username__icontains=q, is_active=True)
            .exclude(pk=request.user.pk)
            .order_by("username")[:20]
        )
    return render(request, "community/user_search.html", {"q": q, "users": users})


def public_profile(request, user_id):
    profile_user = get_object_or_404(User, pk=user_id, is_active=True)
    profile = Profile.objects.filter(user=profile_user).first()
    context = {
        "profile_user": profile_user,
        "bio": profile.bio if profile else "",
    }
    return render(request, "community/public_profile.html", context)
