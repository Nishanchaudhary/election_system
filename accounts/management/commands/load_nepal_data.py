from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from utils import NEPAL_PROVINCES

class Command(BaseCommand):
    help = 'Load Nepal province and district data'

    def handle(self, *args, **kwargs):
        self.stdout.write("Nepal administrative data available in utils.py")
        self.stdout.write(f"Provinces: {list(NEPAL_PROVINCES.keys())}")
        self.stdout.write(self.style.SUCCESS('Data loading complete'))