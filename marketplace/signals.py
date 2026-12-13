from django.db.models.signals import post_migrate
from django.dispatch import receiver
from .models import Category

@receiver(post_migrate)
def create_default_categories(sender, **kwargs):
    if sender.name == "marketplace":
        for name in ["Tops", "Bottoms", "Dresses", "Outerwear", "Shoes", "Bags", "Accessories"]:
            Category.objects.get_or_create(name=name)
