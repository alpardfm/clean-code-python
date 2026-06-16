"""HTTP server with routing and graceful shutdown.

Single Responsibility: manages HTTP lifecycle only.
Dependency Injection: receives handler and logger from outside.
"""

import json
import logging
import re
import signal
import sys
from functools import partial
from http.server import BaseHTTPRequestHandler, HTTPServer

from src.handler.task_handler import TaskHandler


class RequestRouter(BaseHTTPRequestHandler):
    """Routes HTTP requests to appropriate handlers.

    Does one thing: routing. No business logic here.
    """

    # Injected via functools.partial in create_server
    task_handler: TaskHandler
    logger: logging.Logger

    def do_GET(self) -> None:
        self._route_request()

    def do_POST(self) -> None:
        self._route_request()

    def do_PUT(self) -> None:
        self._route_request()

    def do_DELETE(self) -> None:
        self._route_request()

    def _route_request(self) -> None:
        """Map URL paths to handlers. Function does one thing: routing."""
        if self.path == "/health":
            self._handle_health()
        elif self.path == "/tasks":
            self.task_handler.handle_tasks(self)
        elif match := re.match(r"^/tasks/(.+)$", self.path):
            task_id = match.group(1)
            self.task_handler.handle_task_by_id(self, task_id)
        else:
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Not found"}).encode())

    def _handle_health(self) -> None:
        """Simple health check — function does one thing."""
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"status": "healthy"}).encode())

    def log_message(self, format: str, *args) -> None:
        """Override default logging to use our logger."""
        self.logger.info("%s %s", self.command, self.path)


def create_server(
    port: int,
    task_handler: TaskHandler,
    logger: logging.Logger,
) -> HTTPServer:
    """Create a configured HTTP server.

    Dependency Injection: receives handler and logger from outside.
    """
    # Inject dependencies into the request handler class
    handler_class = partial(RequestRouter)
    handler_class.task_handler = task_handler
    handler_class.logger = logger

    server = HTTPServer(("", port), handler_class)

    # Graceful shutdown on SIGINT/SIGTERM
    def shutdown_gracefully(signum: int, frame) -> None:
        logger.info("Received signal %s, shutting down gracefully...", signum)
        server.shutdown()
        logger.info("Server stopped gracefully")
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown_gracefully)
    signal.signal(signal.SIGTERM, shutdown_gracefully)

    return server
