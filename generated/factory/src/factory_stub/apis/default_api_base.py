# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from pydantic import StrictStr
from typing import Any, Optional
from factory_stub.models.error_response import ErrorResponse
from factory_stub.models.stock_check_request import StockCheckRequest


class BaseDefaultApi:
    subclasses: ClassVar[Tuple] = ()

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        BaseDefaultApi.subclasses = BaseDefaultApi.subclasses + (cls,)
    async def check_stock(
        self,
        stock_check_request: StockCheckRequest,
        x_trace_id: Optional[StrictStr],
    ) -> None:
        ...
