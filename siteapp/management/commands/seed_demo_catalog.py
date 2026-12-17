from django.core.management import call_command
from django.core.management.base import BaseCommand
from siteapp.models import Product

class Command(BaseCommand):
    help = "Load the sample catalog only when the catalog is empty."
    def handle(self, *args, **options):
        if Product.objects.exists():
            self.stdout.write("Catalog already has products; leaving it unchanged.")
            return
        call_command("loaddata", "demo_catalog.json", verbosity=0)
        self.stdout.write(self.style.SUCCESS("Loaded the 20 demonstration products."))
