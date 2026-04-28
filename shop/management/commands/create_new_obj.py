from django.core.management.base import BaseCommand
from shop.models import Category, Item

class Command(BaseCommand):
    help = "Create new Item objects only"

    def handle(self, *args, **options):
        # Ensure a category exists
        category, _ = Category.objects.get_or_create(
            name="Electronics",
            defaults={"description": "Electronic gadgets and devices"}
        )

        # Create Items
        item1, _ = Item.objects.get_or_create(
            name="Smartphone",
            category=category,
            defaults={"price": 999.99, "description": "Latest model smartphone"}
        )
        item2, _ = Item.objects.get_or_create(
            name="Headphones",
            category=category,
            defaults={"price": 49.99, "description": "Noise-cancelling headphones"}
        )
        item3, _ = Item.objects.get_or_create(
            name="USB Cable",
            category=category,
            defaults={"price": 5.99, "description": "Durable USB-C cable"}
        )

        self.stdout.write(self.style.SUCCESS(
            f"Created items: {item1.name}, {item2.name}, {item3.name}"
        ))