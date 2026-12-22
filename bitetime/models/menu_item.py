from django.db import models
from django.contrib.postgres.fields import ArrayField


class MenuItem(models.Model):

    name = models.CharField(max_length=150)

    price = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    estimated_prep_minutes = models.PositiveIntegerField()

    is_available = models.BooleanField(default=True)

    allergen_tags = ArrayField(
        models.CharField(max_length=50),
        default=list,
        blank=True
    )

    thumbnail = models.ImageField(
    upload_to='menu_items/thumbnails/',
    blank=True,
    null=True
)

    def __str__(self):
        return self.name