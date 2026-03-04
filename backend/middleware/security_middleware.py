# backend/middleware/security_middleware.py
# Detects suspicious requests and writes audit log entries

import re
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger("kakumbi.security")

# Paths where we actively watch for suspicious probes
SENSITIVE_PATHS = [
    "/api/guest/login",
    "/api/guest/register",
    "/api/admin/auth/login",
    "/api/admin/auth/",
    "/api/admin/",
    "/api/auth/google",
]

SUSPICIOUS_UA_PATTERNS = [
    r"curl/",
    r"python-requests",
    r"PostmanRuntime",
    r"insomnia",
    r"wget/",
    r"httpie/",
    r"Go-http-client",
    r"okhttp",
]


def _is_suspicious(request: Request) -> bool:
    ua = request.headers.get("user-agent", "")
    return any(re.search(p, ua, re.IGNORECASE) for p in SUSPICIOUS_UA_PATTERNS)


def _is_sensitive(path: str) -> bool:
    return any(path.startswith(p) for p in SENSITIVE_PATHS)


class SecurityAuditMiddleware(BaseHTTPMiddleware):
    """
    Lightweight middleware that:
    1. Detects suspicious user-agents on sensitive endpoints
    2. Adds X-Suspicious header to the response for observability
    3. Writes a non-blocking audit log entry via background thread
    """

    async def dispatch(self, request: Request, call_next) -> Response:
        suspicious = False

        if _is_sensitive(request.url.path) and _is_suspicious(request):
            suspicious = True
            ua = request.headers.get("user-agent", "")
            ip = request.headers.get("x-forwarded-for", "").split(",")[0].strip() or (
                request.client.host if request.client else "unknown"
            )
            logger.warning(
                "🚨 Suspicious request | IP: %s | UA: %s | Path: %s",
                ip, ua[:100], request.url.path
            )
            # Write to DB asynchronously so we don't block the request
            import asyncio
            asyncio.create_task(self._log_to_db(request))

        response: Response = await call_next(request)

        if suspicious:
            response.headers["X-Suspicious"] = "true"

        return response

    @staticmethod
    async def _log_to_db(request: Request):
        """Non-blocking DB write for suspicious event."""
        try:
            from backend.database import SessionLocal
            from backend.auth.security import log_security_event
            db = SessionLocal()
            try:
                log_security_event(
                    db=db,
                    action="suspicious_request",
                    event_type="suspicious",
                    user_type="guest",
                    details=f"Method: {request.method} | Path: {request.url.path}",
                    request=request,
                    is_suspicious=True,
                )
            finally:
                db.close()
        except Exception as exc:
            logger.error("SecurityAuditMiddleware DB write failed: %s", exc)

