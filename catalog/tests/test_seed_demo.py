from io import StringIO
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from catalog.models import Game

def run_seed():
    call_command("seed_demo", stdout=StringIO())

class SeedDemoTests(TestCase):
    def test_seed_creates_enough_games(self):
        run_seed()
        self.assertGreaterEqual(Game.objects.filter(is_active=True).count(), 25)

    def test_second_run_does_not_duplicate(self):
        run_seed()
        first_count = Game.objects.count()
        run_seed()
        self.assertEqual(Game.objects.count(), first_count)

    def test_seeded_games_are_valid(self):
        run_seed()
        for game in Game.objects.all():
            game.full_clean()

    def test_seed_has_free_and_inactive_games(self):
        run_seed()
        self.assertTrue(Game.objects.filter(price=0, is_active=True).exists())
        self.assertTrue(Game.objects.filter(is_active=False).exists())

    def test_catalog_has_several_pages_after_seed(self):
        run_seed()
        response = self.client.get(reverse("catalog:list"))
        self.assertEqual(len(response.context["games"]), 12)
        self.assertGreaterEqual(response.context["games"].paginator.num_pages, 3)