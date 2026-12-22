from django.db import models


class OrderItem(models.Model):

    order = models.ForeignKey(
        'bitetime.Order',
        on_delete=models.CASCADE,
        related_name='items'
    )

    menu_item = models.ForeignKey(
        'bitetime.MenuItem',
        on_delete=models.PROTECT,
        related_name='order_items'
    )

    quantity = models.PositiveIntegerField()

    unit_price_at_time = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    special_instructions = models.TextField(
        blank=True
    )

    def __str__(self):
        return f"{self.quantity} x {self.menu_item.name}"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['order', 'menu_item'],
                name='unique_menu_item_per_order'
            )
        ]