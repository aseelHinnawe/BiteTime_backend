
from django.db import transaction

from bitetime.models import (
    Order,
    ArchivedOrder,
    ArchivedOrderItem,
)


class ArchiveOrderComponent:

    @staticmethod
    def archive_completed_orders(order_id=None):

        archived_count = 0

        with transaction.atomic():

            orders = Order.objects.filter(
                status=Order.Status.SERVED
            )

            if order_id is not None:
                orders = orders.filter(id=order_id)

            orders = (
                orders
                .select_related(
                    'customer',
                    'assigned_chef',
                    'table',
                )
                .prefetch_related('items__menu_item')
                .select_for_update(of=('self',))
            )

            for order in orders:

                archived_order = ArchivedOrder.objects.create(
                    original_order_id=order.id,

                    customer_id=order.customer_id,
                    customer_username=order.customer.username,
                    customer_email=order.customer.email,

                    assigned_chef_id=order.assigned_chef_id,
                    chef_username=(
                        order.assigned_chef.username
                        if order.assigned_chef else ''
                    ),

                    table_id=order.table_id,
                    table_number=order.table.table_number,

                    status=order.status,
                    placed_at=order.placed_at,
                    prep_started_at=order.prep_started_at,
                    estimated_ready_at=order.estimated_ready_at,
                    completed_at=order.completed_at,
                )

                archived_items = [
                    ArchivedOrderItem(
                        original_item_id=item.id,
                        archived_order=archived_order,
                        menu_item_id=item.menu_item_id,
                        menu_item_name=item.menu_item.name,
                        quantity=item.quantity,
                        unit_price_at_time=item.unit_price_at_time,
                        special_instructions=item.special_instructions,
                    )
                    for item in order.items.all()
                ]

                ArchivedOrderItem.objects.bulk_create(archived_items)

                order.delete()

                archived_count += 1

        return archived_count
