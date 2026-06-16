"""Task repository interface and in-memory implementation.

Interface Segregation: consumers depend only on the protocol they use.
Dependency Inversion: service layer depends on this abstraction, not a concrete class.
Open/Closed: new implementations can be added without modifying existing code.
"""

from typing import Protocol

from src.domain.task import Task, TaskNotFoundError


class TaskRepository(Protocol):
    """Task persistence contract.

    Using Protocol (structural subtyping) — Python's equivalent of interfaces.
    Consumers only depend on methods they actually use.
    """

    def create(self, task: Task) -> None: ...
    def find_by_id(self, task_id: str) -> Task: ...
    def find_all(self) -> list[Task]: ...
    def update(self, task: Task) -> None: ...
    def delete(self, task_id: str) -> None: ...


class InMemoryTaskRepository:
    """Concrete in-memory implementation of TaskRepository.

    Open/Closed Principle: we can add PostgresTaskRepository, MongoTaskRepository etc.
    without modifying existing code — just implement the same protocol.
    """

    def __init__(self) -> None:
        # Private state — encapsulated, not accessible from outside.
        self._tasks: dict[str, Task] = {}

    def create(self, task: Task) -> None:
        """Store a new task. Does not mutate the input — avoids side effects."""
        self._tasks[task.id] = task

    def find_by_id(self, task_id: str) -> Task:
        """Retrieve a task by ID.

        Returns a domain error when not found — explicit error handling, never ignored.
        """
        task = self._tasks.get(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)
        return task

    def find_all(self) -> list[Task]:
        """Return all tasks as a new list — no shared mutable state exposed."""
        return list(self._tasks.values())

    def update(self, task: Task) -> None:
        """Replace an existing task. Raises if the task does not exist."""
        if task.id not in self._tasks:
            raise TaskNotFoundError(task.id)
        self._tasks[task.id] = task

    def delete(self, task_id: str) -> None:
        """Remove a task by ID. Raises if not found."""
        if task_id not in self._tasks:
            raise TaskNotFoundError(task_id)
        del self._tasks[task_id]
