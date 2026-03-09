# coding: utf-8

from fastapi.testclient import TestClient


from pydantic import StrictStr  # noqa: F401
from typing import Any, Optional  # noqa: F401
from ordering_stub.models.create_order_request import CreateOrderRequest  # noqa: F401
from ordering_stub.models.error_response import ErrorResponse  # noqa: F401


def test_create_order(client: TestClient):
    """Test case for create_order

    Create order after stock validation
    """
    create_order_request = {"quantity":1,"product_id":"product_id"}

    headers = {
        "x_trace_id": 'x_trace_id_example',
    }
    # uncomment below to make a request
    #response = client.request(
    #    "POST",
    #    "/orders",
    #    headers=headers,
    #    json=create_order_request,
    #)

    # uncomment below to assert the status code of the HTTP response
    #assert response.status_code == 200

