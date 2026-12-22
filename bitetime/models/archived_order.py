
from django.db import models


class ArchivedOrder(models.Model):

    original_order_id = models.PositiveIntegerField(unique=True)

    customer_id = models.PositiveIntegerField()
    customer_username = models.CharField(max_length=150)
    customer_email = models.EmailField()

    assigned_chef_id = models.PositiveIntegerField(null=True, blank=True)
    chef_username = models.CharField(max_length=150, blank=True)

    table_id = models.PositiveIntegerField()
    table_number = models.PositiveIntegerField()

    status = models.CharField(max_length=10)

    placed_at = models.DateTimeField()
    prep_started_at = models.DateTimeField(null=True, blank=True)
    estimated_ready_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    archived_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Archived Order #{self.original_order_id}"


class ArchivedOrderItem(models.Model):

    original_item_id = models.PositiveIntegerField()

    archived_order = models.ForeignKey(
        ArchivedOrder,
        on_delete=models.CASCADE,
        related_name='items'
    )

    menu_item_id = models.PositiveIntegerField()
    menu_item_name = models.CharField(max_length=150)

    quantity = models.PositiveIntegerField()

    unit_price_at_time = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    special_instructions = models.TextField(blank=True)

    def __str__(self):
        return f"{self.quantity} x {self.menu_item_name}"
