from django.db import models
from django.conf import settings


class Order(models.Model):

    class Status(models.TextChoices):
        PLACED = 'PLACED', 'Placed'
        QUEUED = 'QUEUED', 'Queued'
        IN_PREP = 'IN_PREP', 'In Preparation'
        READY = 'READY', 'Ready'
        SERVED = 'SERVED', 'Served'

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='orders'
    )

    assigned_chef = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_orders',
        limit_choices_to={'role': 'CHEF'}
    )

    table = models.ForeignKey(
        'bitetime.Table',
        on_delete=models.PROTECT,
        related_name='orders',
    )

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PLACED
    )

    placed_at = models.DateTimeField(auto_now_add=True)

    prep_started_at = models.DateTimeField(
        null=True,
        blank=True
    )

    estimated_ready_at = models.DateTimeField(
        null=True,
        blank=True
    )

    ready_at = models.DateTimeField(null=True, blank=True)

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f"Order #{self.id}"