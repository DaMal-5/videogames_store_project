from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from catalog.models import Game
from accounts.models import Profile
from store.services import owns_game
from django.core.paginator import Paginator

from .forms import ReviewForm
from .models import Review
from .services import (
    accept_request,
    decline_request,
    friends_of,
    incoming_requests,
    outgoing_requests,
    relation_state,
    remove_friend,
    send_friend_request,
)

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
@login_required
def user_search(request):
    q = request.GET.get("q", "").strip()
    users = []

    if q:
        users = Paginator(
            User.objects.filter(
                username__icontains=q,
                is_active=True
            )
            .exclude(pk=request.user.pk)
            .order_by("username", "pk"),
            20,
        ).get_page(request.GET.get("page"))

    return render(
        request,
        "community/user_search.html",
        {"q": q, "users": users}
    )

def public_profile(request, user_id):
    profile_user = get_object_or_404(User, pk=user_id, is_active=True)
    profile = Profile.objects.filter(user=profile_user).first()
    context = {
        "profile_user": profile_user,
        "bio": profile.bio if profile else "",
        "relation": relation_state(request.user, profile_user),
    }
    return render(request, "community/public_profile.html", context)


SEND_RESULTS = {
    "created": ("success", "Заявка отправлена."),
    "self": ("error", "Нельзя отправить заявку самому себе."),
    "friends": ("info", "Вы уже друзья."),
    "already_sent": ("info", "Заявка уже отправлена."),
    "incoming": (
        "info",
        "Этот пользователь уже отправил вам заявку. Ответьте на неё на странице друзей.",
    ),
}


@login_required
def friends(request):
    context = {
        "incoming": incoming_requests(request.user),
        "outgoing": outgoing_requests(request.user),
        "friends_list": friends_of(request.user),
    }
    return render(request, "community/friends.html", context)


@require_POST
@login_required
def friend_request(request, user_id):
    target = get_object_or_404(User, pk=user_id, is_active=True)
    result = send_friend_request(request.user, target)
    level, text = SEND_RESULTS[result]
    getattr(messages, level)(request, text)
    return redirect("community:public_profile", target.id)

@require_POST
@login_required
def friend_accept(request, friendship_id):
    if accept_request(friendship_id, request.user):
        messages.success(request, "Заявка принята.")
    else:
        messages.error(request, "Не удалось принять заявку.")
    return redirect("community:friends")


@require_POST
@login_required
def friend_decline(request, friendship_id):
    if decline_request(friendship_id, request.user):
        messages.success(request, "Заявка отклонена.")
    else:
        messages.error(request, "Не удалось отклонить заявку.")
    return redirect("community:friends")


@require_POST
@login_required
def friend_remove(request, friendship_id):
    if remove_friend(friendship_id, request.user):
        messages.success(request, "Пользователь удалён из друзей.")
    else:
        messages.error(request, "Не удалось удалить из друзей.")
    return redirect("community:friends")