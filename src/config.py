"""Configuration loading module.

Uses default values instead of scattered conditionals.
Single Responsibility: only handles configuration.
"""

import os
from dataclasses import dataclass


# Searchable, meaningful constant — no magic numbers.
DEFAULT_PORT = 8000


@dataclass(frozen=True)
class Config:
    """Application configuration.

    Uses meaningful, pronounceable names — not abbreviations like 'p' or 'cfg_str'.
    frozen=True makes it immutable after creation.
    """

    port: int


def load_config() -> Config:
    """Load configuration from environment variables with sensible defaults.

    Default values are defined in one place — not scattered across the codebase.
    """
    port = int(os.environ.get("APP_PORT", DEFAULT_PORT))

    return Config(port=port)
