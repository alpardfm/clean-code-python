"""Domain entities, constants, and validation logic.

Searchable constants, explicit error types, and pure validation functions.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4


# Searchable, meaningful constants — no magic strings.
class TaskStatus(str, Enum):
    """Task status enum. Avoids magic strings scattered across the codebase."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


# --- Domain Errors: explicit, typed, and testable ---


class TaskNotFoundError(Exception):
    """Raised when a task is not found."""

    def __init__(self, task_id: str) -> None:
        super().__init__(f"Task not found: {task_id}")
        self.task_id = task_id


class ValidationError(Exception):
    """Raised when input validation fails."""

    pass


# --- Domain Entity ---


@dataclass(frozen=True)
class Task:
    """Task entity. Immutable (frozen) to avoid side effects.

    Field names are clear — no redundant prefixes like task_title, task_status.
    """

    id: str
    title: str
    description: str
    status: str
    created_at: str
    updated_at: str


# --- Request DTOs: use dataclass instead of multiple parameters ---


@dataclass(frozen=True)
class CreateTaskRequest:
    """Data needed to create a task.

    Using a dedicated dataclass instead of multiple function parameters
    keeps function signatures clean (2 or fewer arguments).
    """

    title: str
    description: str = ""


@dataclass(frozen=True)
class UpdateTaskRequest:
    """Data needed to update a task."""

    title: str
    description: str
    status: str


# --- Validation: each function does one thing ---


def validate_create_request(request: CreateTaskRequest) -> None:
    """Validate a create request. Does one thing only: validation."""
    if not request.title or request.title.strip() == "":
        raise ValidationError("Task title cannot be empty")


def validate_update_request(request: UpdateTaskRequest) -> None:
    """Validate an update request. Does one thing only: validation."""
    if not request.title or request.title.strip() == "":
        raise ValidationError("Task title cannot be empty")
    if not _is_valid_status(request.status):
        raise ValidationError(f"Invalid task status: {request.status}")


def create_task_entity(request: CreateTaskRequest) -> Task:
    """Create a new Task entity. Pure function — no side effects, no mutation."""
    now = datetime.now(timezone.utc).isoformat()

    return Task(
        id=_generate_id(),
        title=request.title,
        description=request.description,
        status=TaskStatus.PENDING.value,
        created_at=now,
        updated_at=now,
    )


# --- Private helpers ---


def _is_valid_status(status: str) -> bool:
    """Encapsulate conditional logic for status validation.

    Avoids negative conditionals — we check 'is valid' not 'is not invalid'.
    """
    return status in [s.value for s in TaskStatus]


def _generate_id() -> str:
    """Generate a unique identifier.

    Extracted as a separate function — single responsibility, easy to replace.
    """
    return str(uuid4())
