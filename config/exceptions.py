from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        detail = response.data
        if isinstance(detail, dict) and "detail" in detail and len(detail) == 1:
            response.data = {"detail": detail["detail"]}
        elif isinstance(detail, list):
            response.data = {"detail": detail}
    return response
