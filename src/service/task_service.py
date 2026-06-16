"""Task service containing business logic.

Single Responsibility: orchestrates business rules, delegates persistence to repository.
Dependency Inversion: accepts repository and logger from outside (not imported directly).
"""

import logging
from dataclasses import replace
from datetime import datetime, timezone

from src.domain.task import (
    CreateTaskRequest,
    Task,
    UpdateTaskRequest,
    create_task_entity,
    validate_create_request,
    validate_update_request,
)
from src.repository.task_repository import TaskRepository


class TaskService:
    """Business logic layer for tasks.

    Single Responsibility: only orchestrates business rules.
    Dependency Inversion: receives repository via constructor injection.
    """

    def __init__(self, repository: TaskRepository, logger: logging.Logger) -> None:
        """Accept dependencies from outside — Dependency Injection."""
        self._repository = repository
        self._logger = logger

    def create_task(self, request: CreateTaskRequest) -> Task:
        """Validate input and create a new task.

        Each function does one thing at one level of abstraction:
        1. Validate
        2. Create entity
        3. Persist
        4. Log
        """
        validate_create_request(request)

        task = create_task_entity(request)
        self._repository.create(task)

        self._logger.info("Task created: id=%s title=%s", task.id, task.title)
        return task

    def get_task_by_id(self, task_id: str) -> Task:
        """Retrieve a single task — does one thing."""
        return self._repository.find_by_id(task_id)

    def get_all_tasks(self) -> list[Task]:
        """Retrieve all tasks."""
        return self._repository.find_all()

    def update_task(self, task_id: str, request: UpdateTaskRequest) -> Task:
        """Validate input, then update the task.

        Separates validation from persistence — single responsibility at function level.
        Creates a new Task instead of mutating — avoids side effects.
        """
        validate_update_request(request)

        existing = self._repository.find_by_id(task_id)

        # Create updated task — no mutation of the original, avoids side effects.
        updated = replace(
            existing,
            title=request.title,
            description=request.description,
            status=request.status,
            updated_at=datetime.now(timezone.utc).isoformat(),
        )

        self._repository.update(updated)

        self._logger.info("Task updated: id=%s", task_id)
        return updated

    def delete_task(self, task_id: str) -> None:
        """Remove a task by ID."""
        self._repository.delete(task_id)
        self._logger.info("Task deleted: id=%s", task_id)
