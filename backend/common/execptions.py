import logging
from typing import Any

from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import APIException, ValidationError as DRFValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger("common.execptions")


def _extract_error_code(exc: Exception, response: Response | None) -> str:
    if isinstance(exc, APIException):
        code = getattr(exc, "default_code", None)
        if isinstance(exc.detail, dict) and "code" in exc.detail:
            return str(exc.detail["code"])
        if code:
            return str(code).upper()
    if isinstance(exc, Http404):
        return "NOT_FOUND"
    if isinstance(exc, DjangoPermissionDenied):
        return "PERMISSION_DENIED"
    if isinstance(exc, DjangoValidationError):
        return "VALIDATION_ERROR"
    if response is not None:
        return f"HTTP_{response.status_code}"
    return "INTERNAL_SERVER_ERROR"


def _extract_message(exc: Exception, status_code: int) -> str:
    if status_code >= 500:
        return "An unexpected server error occurred. Please try again later."
    if isinstance(exc, Http404):
        return "The requested resource was not found."
    if isinstance(exc, DRFValidationError):
        return "Validation failed."
    if isinstance(exc, APIException):
        detail = exc.detail
        if isinstance(detail, str):
            return detail
        if isinstance(detail, list) and detail:
            return str(detail[0])
        if isinstance(detail, dict) and "detail" in detail:
            return str(detail["detail"])
    return str(exc) or "Request failed."


def _normalize_details(data: Any) -> dict[str, Any] | list[Any] | None:
    if data is None:
        return None
    if isinstance(data, dict):
        return {
            key: value
            for key, value in data.items()
            if key not in {"error_code", "message", "details", "status_code"}
        }
    return data


def custom_exception_handler(exc: Exception, context: dict[str, Any]) -> Response:
    """
    Return a uniform JSON error envelope for all DRF CBVs:
    {
        "error_code": "...",
        "message": "...",
        "details": {...} | [...] | null,
        "status_code": 400
    }
    """
    if isinstance(exc, DjangoValidationError):
        exc = DRFValidationError(
            detail=exc.message_dict if hasattr(exc, "message_dict") else exc.messages
        )

    response = drf_exception_handler(exc, context)
    view = context.get("view")
    request = context.get("request")

    if response is None:
        logger.exception(
            "Unhandled exception in %s (%s %s)",
            view.__class__.__name__ if view else "unknown_view",
            getattr(request, "method", ""),
            getattr(request, "path", ""),
            exc_info=exc,
        )
        payload = {
            "error_code": "INTERNAL_SERVER_ERROR",
            "message": _extract_message(exc, status.HTTP_500_INTERNAL_SERVER_ERROR),
            "details": None,
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
        }
        return Response(payload, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    status_code = response.status_code
    error_code = _extract_error_code(exc, response)
    message = _extract_message(exc, status_code)
    details = _normalize_details(response.data)

    if status_code >= 500:
        logger.error(
            "Server error %s in %s (%s %s)",
            status_code,
            view.__class__.__name__ if view else "unknown_view",
            getattr(request, "method", ""),
            getattr(request, "path", ""),
        )

    response.data = {
        "error_code": error_code,
        "message": message,
        "details": details,
        "status_code": status_code,
    }
    return response