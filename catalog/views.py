from django.shortcuts import get_object_or_404, render
from .models import Game

def game_list(request):
    games = Game.objects.filter(is_active=True).order_by("title", "id")
    return render(request, "catalog/game_list.html", {"games": games})

def game_detail(request, game_id):
    game = get_object_or_404(Game, pk=game_id, is_active=True)
    return render(request, "catalog/game_detail.html", {"game": game})