# coding: utf-8

from typing import Dict, List  # noqa: F401
import importlib
import pkgutil

from ordering_stub.apis.default_api_base import BaseDefaultApi
import ordering_stub.impl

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

from ordering_stub.models.extra_models import TokenModel  # noqa: F401
from pydantic import StrictStr
from typing import Any, Optional
from ordering_stub.models.create_order_request import CreateOrderRequest
from ordering_stub.models.error_response import ErrorResponse


router = APIRouter()

ns_pkg = ordering_stub.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)


@router.post(
    "/orders",
    responses={
        200: {"description": "Order created"},
        400: {"model": ErrorResponse, "description": "Invalid input"},
        404: {"model": ErrorResponse, "description": "Product not found"},
        409: {"model": ErrorResponse, "description": "Downstream stock conflict (propagated)"},
        503: {"model": ErrorResponse, "description": "Factory unavailable"},
    },
    tags=["default"],
    summary="Create order after stock validation",
    response_model_by_alias=True,
)
async def create_order(
    create_order_request: CreateOrderRequest = Body(None, description=""),
    x_trace_id: Optional[StrictStr] = Header(None, description=""),
) -> None:
    if not BaseDefaultApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseDefaultApi.subclasses[0]().create_order(create_order_request, x_trace_id)
