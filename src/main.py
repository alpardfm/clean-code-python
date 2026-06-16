"""Application entry point.

Wires all dependencies together following the Dependency Inversion Principle.
High-level modules depend on abstractions (protocols), not concrete implementations.
"""

import logging

from src.config import load_config
from src.handler.task_handler import TaskHandler
from src.repository.task_repository import InMemoryTaskRepository
from src.service.task_service import TaskService
from src.server.server import create_server


def main() -> None:
    """Entry point: wire dependencies and start the server."""
    config = load_config()

    # Configure logging — centralized, not scattered across modules.
    logging.basicConfig(
        level=logging.INFO,
        format="[CLEAN-CODE-PYTHON] %(asctime)s %(levelname)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    logger = logging.getLogger(__name__)

    # Dependency Injection: high-level modules depend on abstractions,
    # not concrete implementations.
    task_repository = InMemoryTaskRepository()
    task_service = TaskService(repository=task_repository, logger=logger)
    task_handler = TaskHandler(task_service=task_service)

    server = create_server(port=config.port, task_handler=task_handler, logger=logger)

    logger.info("Server starting on port %s", config.port)
    server.serve_forever()


if __name__ == "__main__":
    main()
