from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from accounts.models import Voter

User = get_user_model()

class Command(BaseCommand):
    help = 'Create admin user with Voter profile'

    def handle(self, *args, **kwargs):
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser(
                username='admin',
                email='admin@nec.gov.np',
                password='admin123',
                role='ADMIN',
                is_verified=True
            )
            self.stdout.write(self.style.SUCCESS('Admin user created successfully'))
        else:
            self.stdout.write(self.style.WARNING('Admin user already exists'))