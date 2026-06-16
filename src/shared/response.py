"""HTTP response utilities.

Each function does one thing: write a specific type of response.
Separated into success and error — no flags, no conditionals.
"""

import json
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler
from typing import Any


def respond_with_json(handler: BaseHTTPRequestHandler, status_code: int, data: Any) -> None:
    """Write a JSON success response. Single responsibility: serialization and writing."""
    handler.send_response(status_code)
    handler.send_header("Content-Type", "application/json")
    handler.end_headers()

    if data is None:
        return

    response = {"success": True, "data": _serialize(data)}
    handler.wfile.write(json.dumps(response).encode())


def respond_with_error(handler: BaseHTTPRequestHandler, status_code: int, message: str) -> None:
    """Write an error JSON response. Separated from respond_with_json — each does one thing."""
    handler.send_response(status_code)
    handler.send_header("Content-Type", "application/json")
    handler.end_headers()

    response = {"success": False, "error": message}
    handler.wfile.write(json.dumps(response).encode())


def _serialize(data: Any) -> Any:
    """Convert dataclass or list of dataclasses to dict. Helper kept close to caller."""
    if isinstance(data, list):
        return [asdict(item) if hasattr(item, "__dataclass_fields__") else item for item in data]
    if hasattr(data, "__dataclass_fields__"):
        return asdict(data)
    return data
