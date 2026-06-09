from rest_framework.views import exception_handler

from apps.common.responses import api_response


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    message = getattr(exc, "default_detail", "Request failed.")
    response.data = api_response(
        success=False,
        message=str(message),
        errors=response.data,
    ).data
    return response
