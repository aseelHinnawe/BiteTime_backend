
import logging
import time

logger = logging.getLogger('bitetime')


class LoggingMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        start_time = time.perf_counter()

        response = self.get_response(request)

        duration = (time.perf_counter() - start_time) * 1000

        user_id = None

        if request.user.is_authenticated:
            user_id = request.user.id

        logger.info(
            "HTTP request processed",
            extra={
                "event": "http_request",
                "method": request.method,
                "path": request.path,
                "user_id": user_id,
                "status_code": response.status_code,
                "duration_ms": round(duration, 2),
            }
        )

        return response
