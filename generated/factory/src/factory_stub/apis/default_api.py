# coding: utf-8

from typing import Dict, List  # noqa: F401
import importlib
import pkgutil

from factory_stub.apis.default_api_base import BaseDefaultApi
import factory_stub.impl

from fastapi import (  # noqa: F401
    APIRouter,
    Body,
    Cookie,
    Depends,
    Form,
    Header,
    HTTPException,
    Path,
    Query,
    Response,
    Security,
    status,
)

from factory_stub.models.extra_models import TokenModel  # noqa: F401
from pydantic import StrictStr
from typing import Any, Optional
from factory_stub.models.error_response import ErrorResponse
from factory_stub.models.stock_check_request import StockCheckRequest


router = APIRouter()

ns_pkg = factory_stub.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)


@router.post(
    "/stock/check",
    responses={
        200: {"description": "Stock is available"},
        400: {"model": ErrorResponse, "description": "Invalid quantity"},
        404: {"model": ErrorResponse, "description": "Product stock record not found"},
        409: {"model": ErrorResponse, "description": "Insufficient stock"},
    },
    tags=["default"],
    summary="Validate product stock availability",
    response_model_by_alias=True,
)
async def check_stock(
    stock_check_request: StockCheckRequest = Body(None, description=""),
    x_trace_id: Optional[StrictStr] = Header(None, description=""),
) -> None:
    if not BaseDefaultApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseDefaultApi.subclasses[0]().check_stock(stock_check_request, x_trace_id)
