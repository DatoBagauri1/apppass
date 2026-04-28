from django.core.management.base import BaseCommand
from shop.models import Item, Category, Tag, Department, Employee, Skill, Attachment

class Command(BaseCommand):
    help = 'Run new lines related to models'

    def handle(self, *args, **kwargs):
       
        expensive_items = Item.objects.expensive_items()
        for item in expensive_items:
            self.stdout.write(f'Expensive Item: {item.name} - ${item.price}')


        cheap_items = Item.objects.cheap_items()
        for item in cheap_items:
            self.stdout.write(f'Cheap Item: {item.name} - ${item.price}')