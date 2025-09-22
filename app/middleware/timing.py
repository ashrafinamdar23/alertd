import time
from starlette.middleware.base import BaseHTTPMiddleware

class RequestTimingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = (time.time() - start_time) * 1000  # ms
        # You can use your app's logger or print
        request.app.state.logger.info(
            f"{request.method} {request.url.path} took {process_time:.2f}ms"
        )
        # Optionally, add the timing to the response header:
        response.headers["X-Process-Time"] = f"{process_time:.2f}ms"
        return response
