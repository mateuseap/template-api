from time import perf_counter

from fastapi import Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Histogram, generate_latest

seconds = Histogram(
    "http_request_duration_seconds",
    "How long each answer took",
    ["method", "route", "status"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10),
)


async def measure(request: Request, call_next):
    """One time series for each route, never for each address."""
    if request.url.path in ("/healthz", "/metrics"):
        return await call_next(request)
    start, status = perf_counter(), 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        route = request.scope.get("route")
        seconds.labels(request.method, getattr(route, "path", "none"), status).observe(perf_counter() - start)


def page():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
