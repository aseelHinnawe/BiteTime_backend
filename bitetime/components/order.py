
from django.db import transaction
from rest_framework.exceptions import ValidationError
from bitetime.models import Order, Table, OrderItem
from django.utils import timezone


class OrderComponent:

    @staticmethod
    def create_order(customer, table_number, items_data):

        with transaction.atomic():

            table = Table.objects.select_for_update().get(
                table_number=table_number
            )

            if table.status != Table.Status.AVAILABLE:
                raise ValidationError("Table is not available.")

            order = Order.objects.create(
                customer=customer,
                table=table
            )

            for item_data in items_data:

                menu_item = item_data['menu_item']

                if not menu_item.is_available:
                    raise ValidationError(
                        f"{menu_item.name} is not available."
                    )

                OrderItem.objects.create(
                    order=order,
                    menu_item=menu_item,
                    quantity=item_data['quantity'],
                    unit_price_at_time=menu_item.price,
                    special_instructions=item_data.get(
                        'special_instructions', ''
                    )
                )

            table.status = Table.Status.OCCUPIED
            table.save(update_fields=['status'])

        return order


    @staticmethod
    def transition_order_status(order_id, new_status):

        allowed_transitions = {
            Order.Status.PLACED: [Order.Status.QUEUED],
            Order.Status.QUEUED: [Order.Status.IN_PREP],
            Order.Status.IN_PREP: [Order.Status.READY],
            Order.Status.READY: [Order.Status.SERVED],
        }

        with transaction.atomic():

            order = Order.objects.select_for_update().get(
                pk=order_id
            )

            if new_status not in allowed_transitions.get(order.status, []):
                raise ValidationError(
                    f"Cannot transition order from {order.status} to {new_status}."
                )

            order.status = new_status
            order.save(update_fields=['status'])

        return order


    @staticmethod
    def start_preparation(order_id, chef):

        with transaction.atomic():

            order = Order.objects.select_for_update().get(
                pk=order_id
            )

            if order.status != Order.Status.QUEUED:
                raise ValidationError(
                    f"Cannot start preparation for an order with status {order.status}."
                )

            order.status = Order.Status.IN_PREP
            order.assigned_chef = chef
            order.prep_started_at = timezone.now()

            order.save(
                update_fields=[
                    'status',
                    'assigned_chef',
                    'prep_started_at'
                ]
            )

        return order
