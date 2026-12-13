import json
import logging


class JsonFormatter(logging.Formatter):

    def format(self, record):
        log_data = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        extra_fields = [
            "event",
            "method",
            "path",
            "user_id",
            "status_code",
            "duration_ms",
            "order_id",
            "old_status",
            "new_status",
        ]

        for field in extra_fields:
            if hasattr(record, field):
                log_data[field] = getattr(record, field)

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data, default=str)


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
                "user_id": actor.id,
                "old_status": old_status,
                "new_status": order.status,
            }
        )