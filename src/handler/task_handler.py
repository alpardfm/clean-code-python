"""HTTP handler for task operations.

Single Responsibility: only deals with HTTP concerns (decode request, encode response).
Business logic is delegated to the service layer.
"""

import json
from http.server import BaseHTTPRequestHandler

from src.domain.task import (
    CreateTaskRequest,
    TaskNotFoundError,
    UpdateTaskRequest,
    ValidationError,
)
from src.service.task_service import TaskService
from src.shared.response import respond_with_error, respond_with_json


class TaskHandler:
    """Handles HTTP requests related to tasks.

    Single Responsibility: HTTP transport only.
    Dependency Inversion: receives service from outside.
    """

    def __init__(self, task_service: TaskService) -> None:
        self._task_service = task_service

    def handle_tasks(self, handler: BaseHTTPRequestHandler) -> None:
        """Route to the appropriate method handler.

        Avoids flags as parameters — uses separate methods per HTTP verb.
        """
        if handler.command == "GET":
            self._get_all_tasks(handler)
        elif handler.command == "POST":
            self._create_task(handler)
        else:
            respond_with_error(handler, 405, "Method not allowed")

    def handle_task_by_id(self, handler: BaseHTTPRequestHandler, task_id: str) -> None:
        """Route individual task operations by method."""
        if handler.command == "GET":
            self._get_task_by_id(handler, task_id)
        elif handler.command == "PUT":
            self._update_task(handler, task_id)
        elif handler.command == "DELETE":
            self._delete_task(handler, task_id)
        else:
            respond_with_error(handler, 405, "Method not allowed")

    # --- Each handler method does one thing only ---

    def _create_task(self, handler: BaseHTTPRequestHandler) -> None:
        """Handle POST /tasks."""
        body = _parse_json_body(handler)
        if body is None:
            respond_with_error(handler, 400, "Invalid request body")
            return

        try:
            request = CreateTaskRequest(
                title=body.get("title", ""),
                description=body.get("description", ""),
            )
            task = self._task_service.create_task(request)
            respond_with_json(handler, 201, task)
        except (ValidationError, TaskNotFoundError) as error:
            _handle_service_error(handler, error)

    def _get_all_tasks(self, handler: BaseHTTPRequestHandler) -> None:
        """Handle GET /tasks."""
        tasks = self._task_service.get_all_tasks()
        respond_with_json(handler, 200, tasks)

    def _get_task_by_id(self, handler: BaseHTTPRequestHandler, task_id: str) -> None:
        """Handle GET /tasks/{id}."""
        try:
            task = self._task_service.get_task_by_id(task_id)
            respond_with_json(handler, 200, task)
        except TaskNotFoundError as error:
            _handle_service_error(handler, error)

    def _update_task(self, handler: BaseHTTPRequestHandler, task_id: str) -> None:
        """Handle PUT /tasks/{id}."""
        body = _parse_json_body(handler)
        if body is None:
            respond_with_error(handler, 400, "Invalid request body")
            return

        try:
            request = UpdateTaskRequest(
                title=body.get("title", ""),
                description=body.get("description", ""),
                status=body.get("status", ""),
            )
            task = self._task_service.update_task(task_id, request)
            respond_with_json(handler, 200, task)
        except (ValidationError, TaskNotFoundError) as error:
            _handle_service_error(handler, error)

    def _delete_task(self, handler: BaseHTTPRequestHandler, task_id: str) -> None:
        """Handle DELETE /tasks/{id}."""
        try:
            self._task_service.delete_task(task_id)
            respond_with_json(handler, 204, None)
        except TaskNotFoundError as error:
            _handle_service_error(handler, error)


# --- Helper functions (kept close to their callers) ---


def _parse_json_body(handler: BaseHTTPRequestHandler) -> dict | None:
    """Parse JSON from request body. Single responsibility: body parsing only."""
    try:
        content_length = int(handler.headers.get("Content-Length", 0))
        body = handler.rfile.read(content_length)
        return json.loads(body)
    except (json.JSONDecodeError, ValueError):
        return None


def _handle_service_error(handler: BaseHTTPRequestHandler, error: Exception) -> None:
    """Map service errors to HTTP responses.

    Encapsulates conditional logic — caller doesn't need to know the mapping.
    """
    if isinstance(error, TaskNotFoundError):
        respond_with_error(handler, 404, str(error))
    elif isinstance(error, ValidationError):
        respond_with_error(handler, 400, str(error))
    else:
        respond_with_error(handler, 500, "Internal server error")
