from rest_framework import serializers
from bitetime.models import OrderItem


class OrderItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'menu_item',
            'quantity',
            'unit_price_at_time',
            'special_instructions',
        ]
        read_only_fields = ['id', 'unit_price_at_time']

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Quantity must be greater than zero."
            )

        return value