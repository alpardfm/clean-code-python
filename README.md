# 🧹 Clean Code Python

A simple REST API (Task Manager) built in Python that adopts **all principles** from [clean-code-javascript](https://github.com/ryanmcdermott/clean-code-javascript) by Robert C. Martin, adapted to Python idioms.

Zero external dependencies. Pure Python standard library. This project serves as a practical reference for writing clean, readable, and maintainable Python code.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Project Structure](#project-structure)
3. [API Endpoints](#api-endpoints)
4. [Clean Code Principles Applied](#clean-code-principles-applied)
   - [Variables](#1-variables)
   - [Functions](#2-functions)
   - [Objects and Data Structures](#3-objects-and-data-structures)
   - [Classes](#4-classes)
   - [SOLID](#5-solid)
   - [Testing](#6-testing)
   - [Concurrency](#7-concurrency)
   - [Error Handling](#8-error-handling)
   - [Formatting](#9-formatting)
   - [Comments](#10-comments)

---

## Quick Start

```bash
# Run the server
make run

# Run tests
make test

# Test with curl
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Learn Clean Code","description":"Read and practice"}'

curl http://localhost:8000/tasks
```

---

## Project Structure

```
clean-code-python/
├── src/
│   ├── main.py                    # Entry point — wires dependencies
│   ├── config.py                  # Configuration loading
│   ├── domain/
│   │   └── task.py                # Domain entities, validation, constants
│   ├── handler/
│   │   └── task_handler.py        # HTTP handlers (transport layer)
│   ├── repository/
│   │   └── task_repository.py     # Repository protocol + in-memory implementation
│   ├── server/
│   │   └── server.py              # HTTP server with routing & graceful shutdown
│   └── shared/
│       └── response.py            # Response writing helpers
├── tests/
│   └── test_task_service.py       # Unit tests
├── .gitignore
├── Makefile
├── pyproject.toml
└── README.md
```

---

## API Endpoints

| Method | Path         | Description      |
|--------|--------------|------------------|
| GET    | /health      | Health check     |
| GET    | /tasks       | List all tasks   |
| POST   | /tasks       | Create a task    |
| GET    | /tasks/{id}  | Get task by ID   |
| PUT    | /tasks/{id}  | Update a task    |
| DELETE | /tasks/{id}  | Delete a task    |

---

## Clean Code Principles Applied

### 1. Variables

> **Reference**: [clean-code-javascript#variables](https://github.com/ryanmcdermott/clean-code-javascript#variables)

#### ✅ Meaningful and pronounceable names

```python
# ❌ Bad
class T:
    s: str
    d: str
    st: str

# ✅ Good — as used in domain/task.py
@dataclass(frozen=True)
class Task:
    id: str
    title: str
    description: str
    status: str
    created_at: str
    updated_at: str
```

#### ✅ Same vocabulary for the same type

All task operations consistently use `task` in naming: `create_task`, `get_task_by_id`, `update_task`, `delete_task` — not a mix of `get_task_info`, `fetch_task_data`, `retrieve_task_record`.

#### ✅ Searchable names (no magic strings/numbers)

```python
# ❌ Bad
task.status = "p"
server = HTTPServer(("", 8000))  # What's 8000?

# ✅ Good — as used in domain/task.py & config.py
class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"

DEFAULT_PORT = 8000
```

#### ✅ Explanatory variables

```python
# ❌ Bad
if re.match(r"^/tasks/(.+)$", self.path):
    do_something(re.match(r"^/tasks/(.+)$", self.path).group(1))

# ✅ Good — as used in server/server.py
match = re.match(r"^/tasks/(.+)$", self.path)
if match:
    task_id = match.group(1)
    self.task_handler.handle_task_by_id(self, task_id)
```

#### ✅ No redundant context

```python
# ❌ Bad
@dataclass
class Task:
    task_id: str
    task_title: str
    task_status: str

# ✅ Good — class name already provides context
@dataclass
class Task:
    id: str
    title: str
    status: str
```

#### ✅ Default parameters instead of conditionals

```python
# ❌ Bad
def create_task(title, description):
    desc = description if description else ""

# ✅ Good — as used in domain/task.py
@dataclass(frozen=True)
class CreateTaskRequest:
    title: str
    description: str = ""  # Default value, clean and explicit
```

---

### 2. Functions

> **Reference**: [clean-code-javascript#functions](https://github.com/ryanmcdermott/clean-code-javascript#functions)

#### ✅ Minimal function arguments (use dataclasses for multiple params)

```python
# ❌ Bad
def create_task(title, description, status, priority, assignee): ...

# ✅ Good — as used in service/task_service.py
def create_task(self, request: CreateTaskRequest) -> Task: ...
```

#### ✅ Functions do one thing

Each function in this project has a single responsibility:
- `validate_create_request` → only validates
- `create_task_entity` → only builds entity
- `respond_with_json` → only writes JSON response
- `respond_with_error` → only writes error response
- `_parse_json_body` → only parses body
- `_handle_service_error` → only maps errors to HTTP status

#### ✅ Function names say what they do

```python
# ❌ Bad
def process(data): ...

# ✅ Good — names clearly express intent
def create_task(self, request: CreateTaskRequest) -> Task: ...
def get_task_by_id(self, task_id: str) -> Task: ...
def validate_update_request(request: UpdateTaskRequest) -> None: ...
```

#### ✅ One level of abstraction per function

```python
# ✅ Good — service/task_service.py: create_task stays at one level
def create_task(self, request: CreateTaskRequest) -> Task:
    validate_create_request(request)          # Delegate validation
    task = create_task_entity(request)        # Delegate entity creation
    self._repository.create(task)             # Delegate persistence
    self._logger.info("Task created: ...")    # Delegate logging
    return task
```

#### ✅ Remove duplicate code (DRY)

Response writing is centralized in `respond_with_json` and `respond_with_error`. Error mapping is in `_handle_service_error`. Not repeated per handler.

#### ✅ Don't use flags as function parameters

```python
# ❌ Bad
def handle_request(handler, is_create: bool): ...

# ✅ Good — separate methods per action
def _create_task(self, handler): ...
def _get_all_tasks(self, handler): ...
def _get_task_by_id(self, handler, task_id): ...
```

#### ✅ Avoid side effects

```python
# ❌ Bad — mutates input
def update_task(task, new_title):
    task.title = new_title  # Mutation!

# ✅ Good — as used in service/task_service.py: creates NEW object
updated = replace(
    existing,
    title=request.title,
    description=request.description,
    status=request.status,
    updated_at=datetime.now(timezone.utc).isoformat(),
)
```

Using `dataclasses.replace()` creates a new immutable instance — no mutation of the original.

#### ✅ Don't write to globals

No global mutable state. All state is encapsulated in class instances and injected via constructors.

#### ✅ Encapsulate conditionals

```python
# ❌ Bad
if status in ["pending", "in_progress", "completed"]: ...

# ✅ Good — domain/task.py
def _is_valid_status(status: str) -> bool:
    return status in [s.value for s in TaskStatus]
```

#### ✅ Avoid negative conditionals

```python
# ❌ Bad
if not _is_invalid_status(status): ...

# ✅ Good — positive naming
if _is_valid_status(status): ...
```

#### ✅ Remove dead code

Zero commented-out code, zero unused functions.

---

### 3. Objects and Data Structures

> **Reference**: [clean-code-javascript#objects-and-data-structures](https://github.com/ryanmcdermott/clean-code-javascript#objects-and-data-structures)

#### ✅ Encapsulation via private attributes

```python
# ✅ Good — repository/task_repository.py
class InMemoryTaskRepository:
    def __init__(self) -> None:
        self._tasks: dict[str, Task] = {}  # Private — prefixed with underscore
```

#### ✅ Immutable data with frozen dataclasses

```python
# ✅ Good — domain/task.py
@dataclass(frozen=True)
class Task:
    id: str
    title: str
    ...
# task.title = "new"  → FrozenInstanceError!
```

#### ✅ Private members

```python
# ✅ Good — service uses underscore-prefixed attributes
class TaskService:
    def __init__(self, repository, logger):
        self._repository = repository  # Private
        self._logger = logger          # Private
```

---

### 4. Classes

> **Reference**: [clean-code-javascript#classes](https://github.com/ryanmcdermott/clean-code-javascript#classes)

#### ✅ Proper class inheritance for domain errors

```python
# ✅ Good — extends Exception properly (valid "is-a" relationship)
class TaskNotFoundError(Exception):
    def __init__(self, task_id: str) -> None:
        super().__init__(f"Task not found: {task_id}")
        self.task_id = task_id

class ValidationError(Exception):
    pass
```

#### ✅ Prefer composition over inheritance

```python
# ✅ Good — composition via dependency injection
class TaskService:
    def __init__(self, repository: TaskRepository, logger: logging.Logger):
        self._repository = repository  # HAS-A repository (not IS-A)
        self._logger = logger          # HAS-A logger (not IS-A)
```

No deep class hierarchies. Classes use composition and dependency injection.

---

### 5. SOLID

> **Reference**: [clean-code-javascript#solid](https://github.com/ryanmcdermott/clean-code-javascript#solid)

#### ✅ Single Responsibility Principle (SRP)

| Module       | Responsibility                          |
|--------------|-----------------------------------------|
| `handler`    | HTTP concerns (decode/encode, routing)  |
| `service`    | Business logic & orchestration          |
| `repository` | Data persistence                        |
| `domain`     | Entity definitions & validation rules   |
| `server`     | HTTP lifecycle & graceful shutdown       |
| `config`     | Configuration loading                   |
| `shared`     | Reusable utilities (response helpers)   |

Each module has exactly one reason to change.

#### ✅ Open/Closed Principle (OCP)

```python
# The system is OPEN for extension:
# → Create a PostgresTaskRepository implementing the same Protocol
# → No existing code needs modification

class PostgresTaskRepository:
    def __init__(self, connection_pool):
        self._pool = connection_pool

    def create(self, task: Task) -> None: ...
    def find_by_id(self, task_id: str) -> Task: ...
    def find_all(self) -> list[Task]: ...
    def update(self, task: Task) -> None: ...
    def delete(self, task_id: str) -> None: ...

# Swap it in main.py — service layer remains unchanged.
```

#### ✅ Liskov Substitution Principle (LSP)

Any class implementing the `TaskRepository` Protocol can replace `InMemoryTaskRepository` without breaking the service layer. The service only knows about the protocol contract.

#### ✅ Interface Segregation Principle (ISP)

Using Python's `Protocol` for structural subtyping — lean interfaces:

```python
class TaskRepository(Protocol):
    def create(self, task: Task) -> None: ...
    def find_by_id(self, task_id: str) -> Task: ...
    def find_all(self) -> list[Task]: ...
    def update(self, task: Task) -> None: ...
    def delete(self, task_id: str) -> None: ...
```

If a consumer only needs to read:
```python
class TaskReader(Protocol):
    def find_by_id(self, task_id: str) -> Task: ...
    def find_all(self) -> list[Task]: ...
```

#### ✅ Dependency Inversion Principle (DIP)

```python
# main.py — high-level module wires abstractions
task_repository = InMemoryTaskRepository()              # concrete
task_service = TaskService(repository=task_repository, logger=logger)  # receives protocol
task_handler = TaskHandler(task_service=task_service)    # receives abstraction
```

High-level modules (`TaskService`, `TaskHandler`) depend on protocols/abstractions, not concrete implementations.

---

### 6. Testing

> **Reference**: [clean-code-javascript#testing](https://github.com/ryanmcdermott/clean-code-javascript#testing)

#### ✅ Single concept per test

```python
# Each test tests ONE scenario:
def test_creates_task_with_valid_input(self): ...
def test_raises_validation_error_for_empty_title(self): ...
def test_returns_task_when_exists(self): ...
def test_raises_not_found_when_task_does_not_exist(self): ...
```

#### ✅ Tests are isolated — no shared mutable state

```python
# Each test creates its own fresh service instance
def _setup_task_service() -> TaskService:
    repository = InMemoryTaskRepository()  # Fresh per test
    logger = logging.getLogger("test")
    return TaskService(repository=repository, logger=logger)
```

#### ✅ Descriptive test names

Test names read like documentation: `test_raises_validation_error_for_invalid_status`.

#### ✅ No external testing dependencies

Uses Python's built-in `unittest` — zero pip packages required.

---

### 7. Concurrency

> **Reference**: [clean-code-javascript#concurrency](https://github.com/ryanmcdermott/clean-code-javascript#concurrency)

#### ✅ Graceful shutdown with signal handling

```python
# ✅ Good — server/server.py: proper signal-based shutdown
def shutdown_gracefully(signum: int, frame) -> None:
    logger.info("Received signal %s, shutting down gracefully...", signum)
    server.shutdown()
    logger.info("Server stopped gracefully")
    sys.exit(0)

signal.signal(signal.SIGINT, shutdown_gracefully)
signal.signal(signal.SIGTERM, shutdown_gracefully)
```

#### ✅ No callback-style patterns

Python code uses straightforward synchronous patterns — clean and readable, no nested callbacks or complex async chains for this simple use case.

---

### 8. Error Handling

> **Reference**: [clean-code-javascript#error-handling](https://github.com/ryanmcdermott/clean-code-javascript#error-handling)

#### ✅ Don't ignore caught errors

```python
# ❌ Bad
try:
    risky_operation()
except Exception:
    pass  # Silently swallowed!

# ✅ Good — as used in handler/task_handler.py
try:
    task = self._task_service.create_task(request)
    respond_with_json(handler, 201, task)
except (ValidationError, TaskNotFoundError) as error:
    _handle_service_error(handler, error)  # Properly handled
```

#### ✅ Custom exception classes for domain errors

```python
# ✅ Good — typed errors enable isinstance checks
if isinstance(error, TaskNotFoundError):
    respond_with_error(handler, 404, str(error))
elif isinstance(error, ValidationError):
    respond_with_error(handler, 400, str(error))
```

#### ✅ Errors are never swallowed silently

Every `except` block transforms the error into an HTTP response or re-raises. No bare `except: pass`.

---

### 9. Formatting

> **Reference**: [clean-code-javascript#formatting](https://github.com/ryanmcdermott/clean-code-javascript#formatting)

#### ✅ Consistent formatting

Follows PEP 8 conventions. Use `black` or `ruff format` to automate — no debates.

#### ✅ Consistent naming (Python conventions)

- Constants: `DEFAULT_PORT`, `TASK_STATUS`
- Functions/methods: `create_task`, `get_task_by_id` (snake_case)
- Classes: `TaskService`, `InMemoryTaskRepository` (PascalCase)
- Private: `_repository`, `_is_valid_status` (underscore prefix)
- Modules/files: `task_service.py`, `task_handler.py` (snake_case)

#### ✅ Function callers and callees are close

In `handler/task_handler.py`, helper functions (`_parse_json_body`, `_handle_service_error`) are placed directly below the handler methods that use them.

---

### 10. Comments

> **Reference**: [clean-code-javascript#comments](https://github.com/ryanmcdermott/clean-code-javascript#comments)

#### ✅ Docstrings explain WHY and provide context, not obvious WHAT

```python
# ✅ Good — explains the design decision
class TaskRepository(Protocol):
    """Task persistence contract.

    Using Protocol (structural subtyping) — Python's equivalent of interfaces.
    Consumers only depend on methods they actually use.
    """
```

#### ✅ No commented-out code

Zero instances of commented-out code in the entire project.

#### ✅ No journal comments

No changelog comments — that's what `git log` is for.

#### ✅ No positional markers

No `# ========== SECTION ==========` noise. Module and class structure speaks for itself.

---

## Summary Table

| Principle | Where Applied |
|-----------|---------------|
| Meaningful names | All dataclass fields, function names, modules |
| Searchable names | `TaskStatus` enum, `DEFAULT_PORT` constant |
| No magic numbers | Named constants for port, status values |
| Default parameters | `CreateTaskRequest(description="")` |
| Functions do one thing | Every function across all layers |
| Minimal arguments | Dataclass DTOs instead of multiple params |
| No flags as params | Separate handler methods per HTTP verb |
| No side effects | `frozen=True` dataclasses, `replace()` for updates |
| No globals | All state in class instances, injected via `__init__` |
| Encapsulate conditionals | `_is_valid_status()`, `_handle_service_error()` |
| Composition over inheritance | DI via constructor, no deep class chains |
| Private members | Underscore-prefixed attributes (`_tasks`, `_repository`) |
| SRP | One module = one responsibility |
| OCP | New repo implementations without modifying service |
| LSP | Any Protocol implementer is substitutable |
| ISP | Small, focused Protocol classes |
| DIP | Constructors accept Protocol types |
| Single concept per test | One assertion scenario per test method |
| Graceful shutdown | Signal handling for SIGINT/SIGTERM |
| Never ignore errors | Every except block handles properly |
| Custom error types | `TaskNotFoundError`, `ValidationError` |
| Consistent formatting | PEP 8, snake_case, PascalCase conventions |
| Docstrings explain why | Design decisions documented, not obvious code |
| No dead code | Zero commented-out or unused code |

---

## Design Decisions

1. **Zero dependencies** — Pure Python standard library (`http.server`, `unittest`, `dataclasses`). Demonstrates that clean code doesn't require frameworks.
2. **Protocol over ABC** — `typing.Protocol` enables structural subtyping (duck typing with type safety) without forcing inheritance.
3. **Frozen dataclasses** — Immutability by default prevents accidental side effects.
4. **`dataclasses.replace()`** — Creates new instances for updates instead of mutation.
5. **Type hints everywhere** — Self-documenting code that catches errors early.

---

## Inspired By

- [clean-code-javascript](https://github.com/ryanmcdermott/clean-code-javascript) by Ryan McDermott
- [Clean Code](https://www.amazon.com/Clean-Code-Handbook-Software-Craftsmanship/dp/0132350882) by Robert C. Martin
- [PEP 8](https://peps.python.org/pep-0008/) — Python Style Guide
- [PEP 544](https://peps.python.org/pep-0544/) — Protocols: Structural subtyping

## License

MIT
