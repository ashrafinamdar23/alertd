import logging, traceback
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

log = logging.getLogger("ceventops")

class ExceptionLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        try:
            return await call_next(request)
        except Exception as e:
            log.error("Unhandled exception", exc_info=True)  # ← prints full stack
            return JSONResponse(
                {"ok": False, "error": "Internal Server Error"},
                status_code=500,
            )