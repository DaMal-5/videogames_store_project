from urllib.parse import urlencode

from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from community.models import Review
from store.cart import get_cart_ids
from store.services import in_wishlist, owns_game

from .models import Game

GAMES_PER_PAGE = 12


def game_list(request):
    q = request.GET.get("q", "").strip()
    genre = request.GET.get("genre", "").strip()

    games = Game.objects.filter(is_active=True)
    if q:
        games = games.filter(Q(title__icontains=q) | Q(developer__icontains=q))
    if genre:
        games = games.filter(genre__iexact=genre)
    games = games.order_by("title", "id")

    # В шаблон передаётся одна страница игр
    page = Paginator(games, GAMES_PER_PAGE).get_page(request.GET.get("page"))

    genres = (
        Game.objects.filter(is_active=True)
        .order_by("genre")
        .values_list("genre", flat=True)
        .distinct()
    )

    params = {}
    if q:
        params["q"] = q
    if genre:
        params["genre"] = genre

    context = {
        "games": page,
        "genres": genres,
        "q": q,
        "genre": genre,
        "query_string": urlencode(params),
    }
    return render(request, "catalog/game_list.html", context)


def game_detail(request, game_id):
    game = get_object_or_404(Game, pk=game_id, is_active=True)
    reviews = list(Review.objects.filter(game=game).select_related("user"))
    own_review = next((item for item in reviews if item.user_id == request.user.id), None)
    context = {
        "game": game,
        "in_wishlist": in_wishlist(request.user, game),
        "in_cart": game.id in get_cart_ids(request.session),
        "is_owned": owns_game(request.user, game),
        "reviews": reviews,
        "own_review": own_review,
    }
    return render(request, "catalog/game_detail.html", context)
