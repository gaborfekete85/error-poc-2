from fastapi import FastAPI, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from common.errors import ServiceError
from common.logging_utils import configure_logging, log_error

SERVICE = "factory-service"
app = FastAPI(title="Factory Service", version="1.0.0")
logger = configure_logging(SERVICE)

STOCK_DB = {
    "p1": 20,
    "p2": 3,
    "p3": 0,
    "p4": 50,
    "p5": 14,
    "p6": 1,
    "p7": 8,
    "p8": 6,
    "p9": 100
}


class StockCheckRequest(BaseModel):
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


@app.post("/stock/check")
async def check_stock(payload: StockCheckRequest, x_trace_id: str | None = Header(default=None)):
    trace_id = x_trace_id

    if payload.quantity <= 0:
        raise ServiceError("FAC_INVALID_QUANTITY", service=SERVICE, trace_id=trace_id)

    if payload.product_id not in STOCK_DB:
        raise ServiceError(
            "FAC_PRODUCT_NOT_FOUND", service=SERVICE, trace_id=trace_id, details={"product_id": payload.product_id}
        )

    available = STOCK_DB[payload.product_id]
    if available < payload.quantity:
        raise ServiceError(
            "FAC_INSUFFICIENT_STOCK",
            service=SERVICE,
            trace_id=trace_id,
            details={"product_id": payload.product_id, "requested": payload.quantity, "available": available},
        )

    return {"status": "ok", "product_id": payload.product_id, "reserved": payload.quantity, "trace_id": trace_id}
