import os

import httpx
from fastapi import FastAPI, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from common.errors import DownstreamError, ServiceError
from common.logging_utils import configure_logging, log_error

SERVICE = "ordering-service"
FACTORY_URL = os.getenv("FACTORY_URL", "http://localhost:8002")

app = FastAPI(title="Ordering Service", version="1.0.0")
logger = configure_logging(SERVICE)

PRODUCT_DB = {
    "p1": {"name": "Keyboard"},
    "p2": {"name": "Mouse"},
    "p3": {"name": "Monitor"},
    "p4": {"name": "Laptop"},
    "p5": {"name": "Headset"},
    "p6": {"name": "Webcam"},
    "p7": {"name": "USB Hub"},
    "p8": {"name": "Microphone"},
    "p9": {"name": "Dock"},
    "p10": {"name": "Chair"},
}


class CreateOrderRequest(BaseModel):
    product_id: str
    quantity: int


@app.exception_handler(ServiceError)
async def service_error_handler(_: Request, exc: ServiceError):
    log_error(
        logger,
        error_code=exc.code,
        message=exc.message,
        context={"service": SERVICE, "trace_id": exc.trace_id, "details": exc.details},
    )
    return JSONResponse(status_code=exc.http_status, content=exc.to_payload())


@app.exception_handler(DownstreamError)
async def downstream_error_handler(_: Request, exc: DownstreamError):
    log_error(
        logger,
        error_code=exc.code,
        message=f"Propagated downstream error from {exc.service}: {exc.message}",
        context={"service": SERVICE, "trace_id": exc.trace_id, "downstream_service": exc.service},
    )
    return JSONResponse(status_code=exc.http_status, content=exc.to_payload())


@app.post("/orders")
async def create_order(payload: CreateOrderRequest, x_trace_id: str | None = Header(default=None)):
    trace_id = x_trace_id
    if payload.quantity <= 0:
        raise ServiceError("ORD_INVALID_QUANTITY", service=SERVICE, trace_id=trace_id)

    if payload.product_id not in PRODUCT_DB:
        raise ServiceError(
            "ORD_PRODUCT_NOT_FOUND", service=SERVICE, trace_id=trace_id, details={"product_id": payload.product_id}
        )

    async with httpx.AsyncClient(timeout=3.0) as client:
        try:
            resp = await client.post(
                f"{FACTORY_URL}/stock/check",
                json={"product_id": payload.product_id, "quantity": payload.quantity},
                headers={"x-trace-id": trace_id} if trace_id else {},
            )
        except httpx.HTTPError as e:
            raise ServiceError(
                "ORD_FACTORY_UNAVAILABLE",
                service=SERVICE,
                trace_id=trace_id,
                details={"service": "factory-service", "reason": str(e)},
            )

    if resp.status_code >= 400:
        body = resp.json()
        err = body.get("error", {})
        raise DownstreamError(
            code=err.get("code", "FAC_UNKNOWN"),
            message=err.get("message", "Unknown downstream error"),
            service=err.get("service", "factory-service"),
            http_status=resp.status_code,
            trace_id=err.get("trace_id", trace_id),
        )

    return {
        "status": "created",
        "order": {
            "product_id": payload.product_id,
            "product_name": PRODUCT_DB[payload.product_id]["name"],
            "quantity": payload.quantity,
        },
        "trace_id": trace_id,
    }
