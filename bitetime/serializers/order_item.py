from rest_framework import serializers
from bitetime.models import OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    item_total = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'menu_item',
            'quantity',
            'unit_price_at_time',
            'item_total',
            'special_instructions',
        ]
        read_only_fields = ['id', 'unit_price_at_time','item_total']

    def get_item_total(self, obj):
        return obj.unit_price_at_time * obj.quantity

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Quantity must be greater than zero."
            )

        return value