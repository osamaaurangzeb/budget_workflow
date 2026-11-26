from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group
from apps.budget_requests.domain.policies import ROLES

class Command(BaseCommand):
    help = "Create the budget workflow role groups safely (idempotent)."
    def handle(self, *args, **kwargs):
        for name in ROLES:
            Group.objects.get_or_create(name=name)
            self.stdout.write(self.style.SUCCESS(f"Ensured group: {name}"))
