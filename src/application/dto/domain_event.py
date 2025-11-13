from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Mapping


@dataclass(frozen=True, slots=True)
class DomainEvent:
    """Representa información mínima para propagar hechos del dominio."""

    name: str
    occurred_on: datetime
    payload: Mapping[str, Any]
