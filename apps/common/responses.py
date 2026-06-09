from rest_framework.response import Response


def api_response(
    *,
    success: bool,
    message: str,
    data=None,
    errors=None,
    status_code: int | None = None,
) -> Response:
    payload = {
        "success": success,
        "message": message,
        "data": data,
        "errors": errors,
    }
    return Response(payload, status=status_code)
