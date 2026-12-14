
from celery import shared_task

from bitetime.models import Order
from bitetime.components.order import OrderComponent


@shared_task
def check_orders_readiness():

    orders = Order.objects.filter(
        status=Order.Status.IN_PREP,
        estimated_ready_at__isnull=False
    )

    for order in orders:
        OrderComponent.transition_order_status(
            order_id=order.id,
            new_status=Order.Status.READY,
            actor=None,
            only_if_due=True
        )
