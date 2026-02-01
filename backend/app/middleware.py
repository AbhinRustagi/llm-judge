import time
from collections import defaultdict

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

# Per-IP request tracking: {ip: [(timestamp, ...),]}
_request_log: dict[str, list[float]] = defaultdict(list)

# Limits
RATE_LIMIT = 30  # requests per window
RATE_WINDOW = 60  # seconds
EVALUATE_LIMIT = 5  # stricter limit for /api/evaluate
EVALUATE_WINDOW = 60


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()

        # Pick limit based on path
        if request.url.path == "/api/evaluate":
            limit, window = EVALUATE_LIMIT, EVALUATE_WINDOW
            key = f"{client_ip}:evaluate"
        else:
            limit, window = RATE_LIMIT, RATE_WINDOW
            key = client_ip

        # Prune old entries
        _request_log[key] = [t for t in _request_log[key] if now - t < window]

        if len(_request_log[key]) >= limit:
            retry_after = int(window - (now - _request_log[key][0]))
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Try again later."},
                headers={"Retry-After": str(max(1, retry_after))},
            )

        _request_log[key].append(now)
        return await call_next(request)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response
