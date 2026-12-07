from rest_framework import serializers
from bitetime.models import Order
from bitetime.serializers.order_item import OrderItemSerializer


class OrderSerializer(serializers.ModelSerializer):

    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'customer',
            'table_number',
            'status',
            'placed_at',
            'prep_started_at',
            'estimated_ready_at',
            'completed_at',
            'items',
        ]
        read_only_fields = [
            'id',
            'customer',
            'status',
            'placed_at',
            'prep_started_at',
            'estimated_ready_at',
            'completed_at',
        ]