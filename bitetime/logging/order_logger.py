import logging


class OrderLogger:

    logger = logging.getLogger('bitetime')

    @staticmethod
    def log_order_created(order, customer):
        OrderLogger.logger.info(
            "Order created successfully",
            extra={
                "event": "order_created",
                "order_id": order.id,
                "user_id": customer.id,
            }
        )

    @staticmethod
    def log_order_status_changed(order, actor, old_status):
        OrderLogger.logger.info(
            "Order status changed successfully",
            extra={
                "event": "order_status_changed",
                "order_id": order.id,
                "user_id": actor.id if actor else None,
                "actor_type": "user" if actor else "system",
                "old_status": old_status,
                "new_status": order.status,
            }
        )