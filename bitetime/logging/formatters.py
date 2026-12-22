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