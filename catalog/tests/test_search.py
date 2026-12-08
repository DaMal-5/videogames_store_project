from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from catalog.models import Game

def make_game(title, genre="Puzzle", developer="Valve", is_active=True):
    return Game.objects.create(
        title=title,
        developer=developer,
        description="demo",
        genre=genre,
        release_year=2020,
        price=Decimal("10"),
        is_active=is_active,
    )

class SearchTests(TestCase):
    def setUp(self):
        self.url = reverse("catalog:list")

    def test_search_is_case_insensitive(self):
        make_game("Portal")
        response = self.client.get(self.url, {"q": "pORt"})
        self.assertContains(response, "Portal")

    def test_search_by_developer(self):
        make_game("Portal", developer="Valve")
        make_game("Doom", developer="id Software")
        response = self.client.get(self.url, {"q": "valve"})
        self.assertContains(response, "Portal")
        self.assertNotContains(response, "Doom")

    def test_inactive_game_is_not_found(self):
        make_game("Hidden Game", is_active=False)
        response = self.client.get(self.url, {"q": "hidden"})
        self.assertNotContains(response, "Hidden Game")

    def test_genre_filter(self):
        make_game("Portal", genre="Puzzle")
        make_game("Doom", genre="Shooter")
        response = self.client.get(self.url, {"genre": "Shooter"})
        self.assertContains(response, "Doom")
        self.assertNotContains(response, "Portal")

    def test_search_and_genre_work_together(self):
        make_game("Space Chess", genre="Puzzle")
        make_game("Space Raid", genre="Shooter")
        make_game("Doom", genre="Shooter")
        response = self.client.get(self.url, {"q": "space", "genre": "Shooter"})
        self.assertContains(response, "Space Raid")
        self.assertNotContains(response, "Space Chess")
        self.assertNotContains(response, "Doom")

    def test_empty_result_shows_message(self):
        make_game("Portal")
        response = self.client.get(self.url, {"q": "zzzzz"})
        self.assertContains(response, "По вашему запросу ничего не найдено.")

class PaginationTests(TestCase):
    def setUp(self):
        self.url = reverse("catalog:list")
        for i in range(1, 14):
            make_game(f"Space {i:02d}")

    def test_first_page_has_12_games(self):
        response = self.client.get(self.url)
        self.assertEqual(len(response.context["games"]), 12)
        self.assertContains(response, "Space 01")
        self.assertNotContains(response, "Space 13")

    def test_second_page_has_the_rest(self):
        response = self.client.get(self.url, {"page": 2})
        self.assertContains(response, "Space 13")
        self.assertNotContains(response, "Space 01")

    def test_page_links_keep_search_and_genre(self):
        response = self.client.get(self.url, {"q": "space", "genre": "Puzzle"})
        self.assertContains(response, "q=space&amp;genre=Puzzle&amp;page=2")

    def test_bad_page_number_does_not_crash(self):
        self.assertEqual(self.client.get(self.url, {"page": "abc"}).status_code, 200)
        self.assertEqual(self.client.get(self.url, {"page": 999}).status_code, 200)