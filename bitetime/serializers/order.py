from rest_framework import serializers
from bitetime.models import Order, Table
from bitetime.serializers.order_item import OrderItemSerializer
from bitetime.components.order import OrderComponent


class OrderSerializer(serializers.ModelSerializer):

    table_number = serializers.IntegerField(
        source='table.table_number',
        read_only=True
    )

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
            'table_number',
            'status',
            'placed_at',
            'prep_started_at',
            'estimated_ready_at',
            'completed_at',
        ]


class OrderCreateSerializer(serializers.Serializer):

    table_number = serializers.IntegerField()

    items = OrderItemSerializer(
        many=True,
        write_only=True
    )

    def validate_table_number(self, value):
        try:
            table = Table.objects.get(table_number=value)
        except Table.DoesNotExist:
            raise serializers.ValidationError(
                "Table does not exist."
            )

        if table.status != Table.Status.AVAILABLE:
            raise serializers.ValidationError(
                "Table is not available."
            )

        return value

    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError(
                "An order must contain at least one item."
            )

        menu_item_ids = [
            item['menu_item'].id for item in value
        ]

        if len(menu_item_ids) != len(set(menu_item_ids)):
            raise serializers.ValidationError(
                "Duplicate menu items are not allowed."
            )

        for item in value:
            if not item['menu_item'].is_available:
                raise serializers.ValidationError(
                    f"{item['menu_item'].name} is not available."
                )

        return value

    def create(self, validated_data):
        return OrderComponent.create_order(
            customer=self.context['request'].user,
            table_number=validated_data['table_number'],
            items_data=validated_data['items']
    ) 


class OrderStatusSerializer(serializers.ModelSerializer):

    class Meta:
        model = Order
        fields = ['id', 'status']