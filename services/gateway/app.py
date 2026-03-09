import os
import uuid

import httpx
from fastapi import FastAPI, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from common.errors import DownstreamError, ServiceError
from common.logging_utils import configure_logging, log_error

SERVICE = "api-gateway"
ORDERING_URL = os.getenv("ORDERING_URL", "http://localhost:8001")

app = FastAPI(title="API Gateway", version="1.0.0")
logger = configure_logging(SERVICE)


class CheckoutRequest(BaseModel):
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


@app.post("/checkout")
async def checkout(payload: CheckoutRequest, x_trace_id: str | None = Header(default=None)):
    trace_id = x_trace_id or str(uuid.uuid4())

    async with httpx.AsyncClient(timeout=3.0) as client:
        try:
            resp = await client.post(
                f"{ORDERING_URL}/orders",
                json={"product_id": payload.product_id, "quantity": payload.quantity},
                headers={"x-trace-id": trace_id},
            )
        except httpx.HTTPError as e:
            raise ServiceError(
                "GW_DOWNSTREAM_UNAVAILABLE",
                service=SERVICE,
                trace_id=trace_id,
                details={"service": "ordering-service", "reason": str(e)},
            )

    if resp.status_code >= 400:
        try:
            body = resp.json()
            err = body.get("error", {})
            raise DownstreamError(
                code=err.get("code", "ORD_UNKNOWN"),
                message=err.get("message", "Unknown downstream error"),
                service=err.get("service", "ordering-service"),
                http_status=resp.status_code,
                trace_id=err.get("trace_id", trace_id),
            )
        except ValueError:
            raise ServiceError("GW_BAD_DOWNSTREAM_RESPONSE", service=SERVICE, trace_id=trace_id)

    return {"status": "ok", "result": resp.json(), "trace_id": trace_id}
