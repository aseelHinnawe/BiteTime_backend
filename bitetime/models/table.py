from django.db import models


class Table(models.Model):

    class Status(models.TextChoices):
        AVAILABLE = 'AVAILABLE', 'Available'
        OCCUPIED = 'OCCUPIED', 'Occupied'

    table_number = models.PositiveIntegerField(unique=True)

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.AVAILABLE
    )

    def __str__(self):
        return f"Table {self.table_number}"