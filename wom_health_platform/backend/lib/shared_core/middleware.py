# backend/lib/shared_core/middleware.py
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
import uuid
from .audit import request_id_ctx

class AuditMiddleware(BaseHTTPMiddleware):
    """
    1. Extracts or generates X-Request-ID.
    2. Injects it into the Audit Context.
    3. Ensures the ID is returned in response headers for debugging.
    """
    async def dispatch(self, request: Request, call_next):
        # 1. Get ID from upstream (Load Balancer) or generate new
        req_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        
        # 2. Set Context for Logger
        token = request_id_ctx.set(req_id)
        
        try:
            response = await call_next(request)
            
            # 3. Return ID to client
            response.headers["X-Request-ID"] = req_id
            return response
        finally:
            # Clean up context
            request_id_ctx.reset(token)