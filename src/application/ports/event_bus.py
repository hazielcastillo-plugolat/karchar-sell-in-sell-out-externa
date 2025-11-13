from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol, Sequence

from src.application.dto.domain_event import DomainEvent


class EventSubscriber(Protocol):
    """Suscriptor que reacciona a eventos de dominio."""

    def handle(self, event: DomainEvent) -> None:
        ...


class EventBus(ABC):
    """Contrato para publicar eventos sin exponer detalles de infraestructura."""

    @abstractmethod
    def subscribe(self, event_name: str, subscriber: EventSubscriber) -> None:
        """Registra un suscriptor para un tipo de evento."""

    @abstractmethod
    def publish(self, event: DomainEvent) -> None:
        """Publica un evento individual."""

    def publish_all(self, events: Sequence[DomainEvent]) -> None:
        for event in events:
            self.publish(event)
