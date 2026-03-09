# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from pydantic import StrictStr
from typing import Any, Optional
from ordering_stub.models.create_order_request import CreateOrderRequest
from ordering_stub.models.error_response import ErrorResponse


class BaseDefaultApi:
    subclasses: ClassVar[Tuple] = ()

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        BaseDefaultApi.subclasses = BaseDefaultApi.subclasses + (cls,)
    async def create_order(
        self,
        create_order_request: CreateOrderRequest,
        x_trace_id: Optional[StrictStr],
    ) -> None:
        ...
