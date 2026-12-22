
from django.db import transaction, models
from rest_framework.exceptions import ValidationError
from bitetime.models import Order, Table, OrderItem
from django.utils import timezone
from datetime import timedelta
from bitetime.logging.order_logger import OrderLogger
from bitetime.notifications.order_notifications import OrderNotificationService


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

        OrderLogger.log_order_created(order, customer)
                
        return order


    @staticmethod
    def transition_order_status(order_id, new_status, actor=None, only_if_due=False):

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
            
            old_status = order.status

            if only_if_due:
                if (
                    order.status != Order.Status.IN_PREP
                    or order.estimated_ready_at is None
                    or order.estimated_ready_at > timezone.now()
                ):
                    return None

            if new_status not in allowed_transitions.get(order.status, []):
                raise ValidationError(
                    f"Cannot transition order from {order.status} to {new_status}."
                )

            update_fields = ['status']

            if new_status == Order.Status.READY:
                order.ready_at = timezone.now()
                update_fields.append('ready_at')

            if new_status == Order.Status.SERVED:
                order.completed_at = timezone.now()
                update_fields.append('completed_at')

            order.status = new_status
            order.save(update_fields=update_fields)

            OrderLogger.log_order_status_changed(
                order=order,
                actor=actor,
                old_status=old_status
            )

            if new_status == Order.Status.READY:
                transaction.on_commit(
                    lambda: OrderNotificationService.send_ready_email(order)
                )

        return order


    @staticmethod
    def mark_order_ready(order_id, chef):

        order = Order.objects.get(pk=order_id)

        if order.assigned_chef != chef:
            raise ValidationError(
                "You are not assigned to this order."
            )

        return OrderComponent.transition_order_status(
            order_id=order_id,
            new_status=Order.Status.READY,
            actor=chef
        )


    @staticmethod
    def get_max_item_prep_time(order):

        return order.items.aggregate(
            max_prep=models.Max('menu_item__estimated_prep_minutes')
        )['max_prep']


    @staticmethod
    def get_chef_backlog(chef):

        active_orders = Order.objects.filter(
            assigned_chef=chef,
            status=Order.Status.IN_PREP,
            estimated_ready_at__isnull=False
        )

        now = timezone.now()

        remaining_times = [
            max((order.estimated_ready_at - now).total_seconds() / 60, 0)
            for order in active_orders
        ]

        return max(remaining_times, default=0)


    @staticmethod
    def start_preparation(order_id, chef):

        with transaction.atomic():

            order = Order.objects.select_for_update().get(
                pk=order_id
            )

            old_status = order.status

            if order.status != Order.Status.QUEUED:
                raise ValidationError(
                    f"Cannot start preparation for an order with status {order.status}."
                )

            chef = chef.__class__.objects.select_for_update().get(
                pk=chef.pk
            )

            now = timezone.now()
            prep_minutes = OrderComponent.get_max_item_prep_time(order)
            backlog_minutes = OrderComponent.get_chef_backlog(chef)
            total_minutes = prep_minutes + backlog_minutes

            order.status = Order.Status.IN_PREP
            order.assigned_chef = chef
            order.prep_started_at = now
            order.estimated_ready_at = now + timedelta(minutes=total_minutes)

            order.save(
                update_fields=[
                    'status',
                    'assigned_chef',
                    'prep_started_at',
                    'estimated_ready_at'
                ]
            )

        OrderLogger.log_order_status_changed(
            order=order,
            actor=chef,
            old_status=old_status
        )

        transaction.on_commit(
            lambda: OrderNotificationService.send_preparation_email(order)
        )

        return order
