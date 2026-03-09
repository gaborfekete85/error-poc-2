# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from pydantic import StrictStr
from typing import Any, Optional
from gateway_stub.models.checkout_request import CheckoutRequest
from gateway_stub.models.error_response import ErrorResponse


class BaseDefaultApi:
    subclasses: ClassVar[Tuple] = ()

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        BaseDefaultApi.subclasses = BaseDefaultApi.subclasses + (cls,)
    async def checkout(
        self,
        checkout_request: CheckoutRequest,
        x_trace_id: Optional[StrictStr],
    ) -> None:
        ...
