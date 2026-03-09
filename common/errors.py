from dataclasses import dataclass, field
from typing import Any, Dict, Optional

from .error_codes import resolve_error


@dataclass
class ServiceError(Exception):
    name: str
    details: Dict[str, Any] = field(default_factory=dict)
    service: str = "unknown"
    trace_id: Optional[str] = None

    def definition(self):
        return resolve_error(self.name)

    @property
    def code(self) -> str:
        return self.definition().code

    @property
    def http_status(self) -> int:
        return self.definition().http_status

    @property
    def message(self) -> str:
        return self.definition().template.format(**self.details)

    def to_payload(self) -> Dict[str, Any]:
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "service": self.service,
                "trace_id": self.trace_id,
            }
        }


@dataclass
class DownstreamError(Exception):
    code: str
    message: str
    service: str
    http_status: int
    trace_id: Optional[str] = None

    def to_payload(self):
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "service": self.service,
                "trace_id": self.trace_id,
            }
        }
