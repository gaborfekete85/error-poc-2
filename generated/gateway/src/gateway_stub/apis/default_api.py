# coding: utf-8

from typing import Dict, List  # noqa: F401
import importlib
import pkgutil

from gateway_stub.apis.default_api_base import BaseDefaultApi
import gateway_stub.impl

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

from gateway_stub.models.extra_models import TokenModel  # noqa: F401
from pydantic import StrictStr
from typing import Any, Optional
from gateway_stub.models.checkout_request import CheckoutRequest
from gateway_stub.models.error_response import ErrorResponse


router = APIRouter()

ns_pkg = gateway_stub.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)


@router.post(
    "/checkout",
    responses={
        200: {"description": "Checkout successful"},
        400: {"model": ErrorResponse, "description": "Input error (propagated/local)"},
        404: {"model": ErrorResponse, "description": "Product/stock not found (propagated)"},
        409: {"model": ErrorResponse, "description": "Conflict from downstream (propagated)"},
        502: {"model": ErrorResponse, "description": "Invalid downstream response"},
        503: {"model": ErrorResponse, "description": "Downstream service unavailable"},
    },
    tags=["default"],
    summary="Frontend entrypoint for ordering",
    response_model_by_alias=True,
)
async def checkout(
    checkout_request: CheckoutRequest = Body(None, description=""),
    x_trace_id: Optional[StrictStr] = Header(None, description=""),
) -> None:
    if not BaseDefaultApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseDefaultApi.subclasses[0]().checkout(checkout_request, x_trace_id)
