import time
from fastapi import FastAPI, Query
from fastapi.responses import PlainTextResponse
import httpx
from prometheus_client import Counter, Gauge, Histogram, generate_latest, CONTENT_TYPE_LATEST

app = FastAPI(title="Uptime Monitor Service")

CHECK_TOTAL = Counter(
    "uptime_check_total",
    "Total health checks executed",
    ["target", "status"]
)
CHECK_LATENCY = Histogram(
    "uptime_check_latency_seconds",
    "HTTP probe latency in seconds",
    ["target"]
)
TARGET_UP = Gauge(
    "uptime_target_up",
    "1 if target returned HTTP 2xx/3xx, else 0",
    ["target"]
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/check")
async def check_url(url: str = Query(..., description="Target URL to probe")):
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=5.0, follow_redirects=True) as client:
            resp = await client.get(url)
        elapsed = time.perf_counter() - start
        status_code = resp.status_code
        is_up = 1 if 200 <= status_code < 400 else 0

        CHECK_TOTAL.labels(target=url, status=str(status_code)).inc()
        CHECK_LATENCY.labels(target=url).observe(elapsed)
        TARGET_UP.labels(target=url).set(is_up)

        return {
            "url": url,
            "status_code": status_code,
            "up": bool(is_up),
            "latency_ms": round(elapsed * 1000, 2),
        }
    except Exception as exc:
        elapsed = time.perf_counter() - start
        CHECK_TOTAL.labels(target=url, status="error").inc()
        CHECK_LATENCY.labels(target=url).observe(elapsed)
        TARGET_UP.labels(target=url).set(0)
        return {
            "url": url,
            "up": False,
            "error": str(exc),
            "latency_ms": round(elapsed * 1000, 2),
        }


@app.get("/metrics")
def metrics():
    return PlainTextResponse(generate_latest().decode("utf-8"), media_type=CONTENT_TYPE_LATEST)
