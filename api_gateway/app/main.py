import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import logging
import httpx
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from middleware.cors import setup_cors
from middleware.logging_middleware import LoggingMiddleware
from middleware.rate_limiter import RateLimiterMiddleware

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("api_gateway")

SERVICE_MAP = {
    "/auth": os.getenv("AUTH_SERVICE_URL", "http://auth_service:8001"),
    "/users": os.getenv("AUTH_SERVICE_URL", "http://auth_service:8001"),
    "/events": os.getenv("EVENT_SERVICE_URL", "http://event_service:8002"),
    "/bookings": os.getenv("BOOKING_SERVICE_URL", "http://booking_service:8003"),
    "/payments": os.getenv("BOOKING_SERVICE_URL", "http://booking_service:8003"),
    "/admin": os.getenv("BOOKING_SERVICE_URL", "http://booking_service:8003"),
}

app = FastAPI(
    title="API Gateway",
    version="1.0.0",
    description="API Gateway for Ticket Booking Microservices",
)

setup_cors(app)
app.add_middleware(LoggingMiddleware)
app.add_middleware(RateLimiterMiddleware, max_requests=200, window_seconds=60)


@app.get("/", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "service": "api_gateway",
        "version": "1.0.0",
    }


@app.get("/health/services", tags=["Health"])
async def service_health():
    results = {}
    async with httpx.AsyncClient(timeout=5.0) as client:
        for name, url in [
            ("auth_service", os.getenv("AUTH_SERVICE_URL", "http://auth_service:8001")),
            ("event_service", os.getenv("EVENT_SERVICE_URL", "http://event_service:8002")),
            ("booking_service", os.getenv("BOOKING_SERVICE_URL", "http://booking_service:8003")),
        ]:
            try:
                resp = await client.get(f"{url}/")
                results[name] = {"status": "healthy", "code": resp.status_code}
            except Exception as e:
                results[name] = {"status": "unhealthy", "error": str(e)}
    return results


def get_target_service(path: str) -> str | None:
    for prefix, url in SERVICE_MAP.items():
        if path.startswith(prefix):
            return url
    return None


async def proxy_request(request: Request, target_url: str) -> Response:
    url = f"{target_url}{request.url.path}"
    if request.url.query:
        url = f"{url}?{request.url.query}"

    headers = dict(request.headers)
    headers.pop("host", None)

    body = await request.body()

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.request(
            method=request.method,
            url=url,
            headers=headers,
            content=body,
        )

    excluded_headers = {"content-encoding", "content-length", "transfer-encoding", "connection"}
    response_headers = {
        k: v for k, v in response.headers.items()
        if k.lower() not in excluded_headers
    }

    return Response(
        content=response.content,
        status_code=response.status_code,
        headers=response_headers,
        media_type=response.headers.get("content-type"),
    )


@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
async def gateway(request: Request, path: str):
    target_url = get_target_service(f"/{path}")

    if not target_url:
        return JSONResponse(
            status_code=404,
            content={
                "success": False,
                "error": {
                    "code": 404,
                    "message": f"No service found for path: /{path}",
                },
            },
        )

    try:
        return await proxy_request(request, target_url)
    except httpx.ConnectError:
        return JSONResponse(
            status_code=503,
            content={
                "success": False,
                "error": {
                    "code": 503,
                    "message": "Service unavailable",
                },
            },
        )
    except httpx.TimeoutException:
        return JSONResponse(
            status_code=504,
            content={
                "success": False,
                "error": {
                    "code": 504,
                    "message": "Service timeout",
                },
            },
        )
    except Exception as e:
        logger.error(f"Gateway error: {e}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": {
                    "code": 500,
                    "message": "Internal gateway error",
                },
            },
        )
