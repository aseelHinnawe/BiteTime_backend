
from rest_framework.views import exception_handler
from rest_framework.exceptions import ValidationError


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is None:
        return response

    if isinstance(exc, ValidationError):
        error_type = "validation_error"
    else:
        error_type = "request_error"

    response.data = {
        "success": False,
        "error": {
            "type": error_type,
            "details": response.data
        }
    }

    return response
