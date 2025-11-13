from __future__ import annotations

from collections import defaultdict
from typing import Dict, List

from src.application.dto.domain_event import DomainEvent
from src.application.ports.event_bus import EventBus, EventSubscriber


class InMemoryEventBus(EventBus):
    """Event bus ligero para pruebas y entorno educativo."""

    def __init__(self) -> None:
        self._subscribers: Dict[str, List[EventSubscriber]] = defaultdict(list)

    def subscribe(self, event_name: str, subscriber: EventSubscriber) -> None:
        self._subscribers[event_name].append(subscriber)

    def publish(self, event: DomainEvent) -> None:
        for subscriber in self._subscribers.get(event.name, []):
            subscriber.handle(event)
