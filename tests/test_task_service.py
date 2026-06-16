"""Unit tests for TaskService.

Single concept per test — each test tests ONE scenario only.
Tests are isolated — each gets a fresh service instance, no shared mutable state.
"""

import logging
import unittest

from src.domain.task import (
    CreateTaskRequest,
    TaskNotFoundError,
    TaskStatus,
    UpdateTaskRequest,
    ValidationError,
)
from src.repository.task_repository import InMemoryTaskRepository
from src.service.task_service import TaskService


def _setup_task_service() -> TaskService:
    """Create a fresh service for each test. No shared state — avoids side effects."""
    repository = InMemoryTaskRepository()
    logger = logging.getLogger("test")
    logger.setLevel(logging.CRITICAL)  # Suppress logs during tests
    return TaskService(repository=repository, logger=logger)


class TestCreateTask(unittest.TestCase):
    """Tests for task creation — grouped by feature."""

    def test_creates_task_with_valid_input(self) -> None:
        """Single concept: only tests the happy path of creation."""
        service = _setup_task_service()

        request = CreateTaskRequest(title="Write unit tests", description="Cover all methods")
        task = service.create_task(request)

        self.assertEqual(task.title, "Write unit tests")
        self.assertEqual(task.description, "Cover all methods")
        self.assertEqual(task.status, TaskStatus.PENDING.value)
        self.assertTrue(task.id)
        self.assertTrue(task.created_at)

    def test_raises_validation_error_for_empty_title(self) -> None:
        """Single concept: only tests validation error."""
        service = _setup_task_service()

        request = CreateTaskRequest(title="", description="Should fail")

        with self.assertRaises(ValidationError):
            service.create_task(request)

    def test_raises_validation_error_for_whitespace_title(self) -> None:
        """Single concept: whitespace-only title."""
        service = _setup_task_service()

        request = CreateTaskRequest(title="   ", description="Should fail")

        with self.assertRaises(ValidationError):
            service.create_task(request)


class TestGetTaskById(unittest.TestCase):
    """Tests for retrieving a task by ID."""

    def test_returns_task_when_exists(self) -> None:
        service = _setup_task_service()
        created = service.create_task(CreateTaskRequest(title="Find me"))

        found = service.get_task_by_id(created.id)

        self.assertEqual(found.id, created.id)
        self.assertEqual(found.title, "Find me")

    def test_raises_not_found_when_task_does_not_exist(self) -> None:
        service = _setup_task_service()

        with self.assertRaises(TaskNotFoundError):
            service.get_task_by_id("nonexistent-id")


class TestGetAllTasks(unittest.TestCase):
    """Tests for listing all tasks."""

    def test_returns_empty_list_when_no_tasks(self) -> None:
        service = _setup_task_service()

        tasks = service.get_all_tasks()

        self.assertEqual(tasks, [])

    def test_returns_all_created_tasks(self) -> None:
        service = _setup_task_service()
        service.create_task(CreateTaskRequest(title="Task 1"))
        service.create_task(CreateTaskRequest(title="Task 2"))

        tasks = service.get_all_tasks()

        self.assertEqual(len(tasks), 2)


class TestUpdateTask(unittest.TestCase):
    """Tests for updating a task."""

    def test_updates_task_with_valid_input(self) -> None:
        service = _setup_task_service()
        created = service.create_task(CreateTaskRequest(title="Original"))

        update_request = UpdateTaskRequest(
            title="Updated",
            description="New description",
            status=TaskStatus.IN_PROGRESS.value,
        )
        updated = service.update_task(created.id, update_request)

        self.assertEqual(updated.title, "Updated")
        self.assertEqual(updated.description, "New description")
        self.assertEqual(updated.status, TaskStatus.IN_PROGRESS.value)
        self.assertEqual(updated.id, created.id)

    def test_raises_validation_error_for_invalid_status(self) -> None:
        service = _setup_task_service()
        created = service.create_task(CreateTaskRequest(title="Task"))

        update_request = UpdateTaskRequest(
            title="Updated", description="Desc", status="invalid_status"
        )

        with self.assertRaises(ValidationError):
            service.update_task(created.id, update_request)

    def test_raises_not_found_when_task_does_not_exist(self) -> None:
        service = _setup_task_service()

        update_request = UpdateTaskRequest(
            title="Updated", description="Desc", status=TaskStatus.PENDING.value
        )

        with self.assertRaises(TaskNotFoundError):
            service.update_task("nonexistent", update_request)


class TestDeleteTask(unittest.TestCase):
    """Tests for deleting a task."""

    def test_deletes_existing_task(self) -> None:
        service = _setup_task_service()
        created = service.create_task(CreateTaskRequest(title="Delete me"))

        service.delete_task(created.id)

        with self.assertRaises(TaskNotFoundError):
            service.get_task_by_id(created.id)

    def test_raises_not_found_when_task_does_not_exist(self) -> None:
        service = _setup_task_service()

        with self.assertRaises(TaskNotFoundError):
            service.delete_task("nonexistent")


if __name__ == "__main__":
    unittest.main()
