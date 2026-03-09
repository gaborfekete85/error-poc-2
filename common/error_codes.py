from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class ErrorDefinition:
    code: str
    template: str
    http_status: int


ERRORS: Dict[str, ErrorDefinition] = {
    # Gateway
    "GW_DOWNSTREAM_UNAVAILABLE": ErrorDefinition(
        code="GW_001", template="Downstream service unavailable: {service}", http_status=503
    ),
    "GW_BAD_DOWNSTREAM_RESPONSE": ErrorDefinition(
        code="GW_002", template="Downstream service returned an invalid response", http_status=502
    ),
    # Ordering
    "ORD_PRODUCT_NOT_FOUND": ErrorDefinition(
        code="ORD_001", template="Product {product_id} does not exist", http_status=404
    ),
    "ORD_INVALID_QUANTITY": ErrorDefinition(
        code="ORD_002", template="Quantity must be greater than zero", http_status=400
    ),
    "ORD_FACTORY_UNAVAILABLE": ErrorDefinition(
        code="ORD_003", template="Factory service unavailable", http_status=503
    ),
    # Factory
    "FAC_PRODUCT_NOT_FOUND": ErrorDefinition(
        code="FAC_001", template="Stock record missing for product {product_id}", http_status=404
    ),
    "FAC_INSUFFICIENT_STOCK": ErrorDefinition(
        code="FAC_002", template="Insufficient stock for product {product_id}. requested={requested}, available={available}", http_status=409
    ),
    "FAC_INVALID_QUANTITY": ErrorDefinition(
        code="FAC_003", template="Requested quantity must be greater than zero", http_status=400
    ),
}


def resolve_error(name: str) -> ErrorDefinition:
    if name not in ERRORS:
        raise KeyError(f"Unknown error name: {name}")
    return ERRORS[name]
