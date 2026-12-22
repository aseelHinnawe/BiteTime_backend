
from celery import shared_task

from bitetime.models import Order
from bitetime.components.order import OrderComponent
from bitetime.components.archive_order import ArchiveOrderComponent
from bitetime.components.media import MediaComponent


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


@shared_task
def archive_completed_orders():
    return ArchiveOrderComponent.archive_completed_orders()


@shared_task
def cleanup_expired_uploads():
    return MediaComponent.cleanup_expired_uploads()