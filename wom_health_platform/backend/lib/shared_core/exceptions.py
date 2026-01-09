from fastapi import Request
from fastapi.responses import JSONResponse
from typing import Any


class AppError(Exception):
    def __init__(self, message: str, code: str, http_status: int = 400, details: Any = None):
        self.message = message
        self.code = code
        self.http_status = http_status
        self.details = details
        super().__init__(self.message)

async def app_exception_handler(request: Request, exc: AppError):
    """
    Returns RFC 7807 Compliant Error Response
    """
    return JSONResponse(
        status_code=exc.http_status,
        content={
            "type": "about:blank", # In real app, link to error docs
            "title": exc.code,
            "status": exc.http_status,
            "detail": exc.message,
            "instance": str(request.url),
            "extensions": exc.details or {}
        }
    )

class AuthError(AppError):
    def __init__(self, message="Authentication failed"):
        super().__init__(message, "AUTH_ERROR", 401)

class PermissionError(AppError):
    def __init__(self, message="Access denied"):
        super().__init__(message, "PERMISSION_DENIED", 403)

class NotFoundError(AppError):
    def __init__(self, resource: str):
        super().__init__(f"{resource} not found", "NOT_FOUND", 404)