import json
import logging
from typing import Any, Dict


def configure_logging(service_name: str) -> logging.Logger:
    logger = logging.getLogger(service_name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    formatter = logging.Formatter("%(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger


def log_error(logger: logging.Logger, *, error_code: str, message: str, context: Dict[str, Any]):
    payload = {
        "level": "error",
        "error_code": error_code,
        "message": message,
        "context": context,
    }
    logger.error(json.dumps(payload))
