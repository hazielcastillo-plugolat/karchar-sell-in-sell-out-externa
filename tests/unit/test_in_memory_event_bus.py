from datetime import datetime, timezone
from typing import List

from src.application.dto.domain_event import DomainEvent
from src.application.services.in_memory_event_bus import InMemoryEventBus


class DummySubscriber:
    def __init__(self) -> None:
        self.received: List[DomainEvent] = []

    def handle(self, event: DomainEvent) -> None:
        self.received.append(event)


def make_event(name: str, payload: dict) -> DomainEvent:
    return DomainEvent(name=name, occurred_on=datetime.now(timezone.utc), payload=payload)


def test_publish_sends_event_to_registered_subscriber() -> None:
    bus = InMemoryEventBus()
    subscriber = DummySubscriber()
    bus.subscribe("SellInRegistered", subscriber)

    event = make_event("SellInRegistered", {"order_id": "SO-1"})
    bus.publish(event)

    assert subscriber.received == [event]


def test_publish_all_handles_multiple_events() -> None:
    bus = InMemoryEventBus()
    subscriber = DummySubscriber()
    bus.subscribe("InventoryAdjusted", subscriber)

    events = [
        make_event("InventoryAdjusted", {"sku": "SKU-1", "qty": 5}),
        make_event("InventoryAdjusted", {"sku": "SKU-1", "qty": -2}),
    ]
    bus.publish_all(events)

    assert subscriber.received == events
