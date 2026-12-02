"""Application settings, read from environment variables.

In Kubernetes these come from a ConfigMap; in Nomad from the task `env` block.
"""

import os
import socket
import time
from dataclasses import dataclass, field

# Recorded once, when the module is first imported (i.e. at process start).
START_TIME = time.time()


def _hostname() -> str:
    # In Kubernetes the Downward API injects POD_NAME; prefer it over the container hostname.
    return os.getenv("POD_NAME") or socket.gethostname()


@dataclass(frozen=True)
class Settings:
    app_name: str = field(default_factory=lambda: os.getenv("APP_NAME", "devops-api"))
    app_version: str = field(default_factory=lambda: os.getenv("APP_VERSION", "dev"))
    platform: str = field(default_factory=lambda: os.getenv("PLATFORM", "Docker"))
    app_color: str | None = field(default_factory=lambda: os.getenv("APP_COLOR"))
    hostname: str = field(default_factory=_hostname)


def get_settings() -> Settings:
    """Build settings on each call so env changes (e.g. in tests) are picked up."""
    return Settings()
