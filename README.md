# Karcher – ERP Sync

Plataforma educativa para modelar flujos sell-in/sell-out entre Kärcher y sus retailers (Walmart, Home Depot), manteniendo un ERP simulado como sistema de registro. Basada en Clean Architecture para aislar dominio, casos de uso y adaptadores.

## Arquitectura en breve
- **Dominio**: entidades, value objects y servicios puros (`src/domain`).
- **Aplicación**: casos de uso, DTOs y puertos (`src/application`), incluidos los eventos de dominio y el `EventBus`.
- **Infraestructura**: adaptadores concretos (persistencia, ERP, notificaciones, analytics) en `src/infrastructure`.
- **Interface/Delivery**: API REST, CLI y subscribers en `src/interface`.

Diagrama de contexto, casos de uso y estrategia de despliegue viven en `docs/architecture.md`. Los flujos REST/eventos están en `docs/diagrams/communication.md`. Las reglas de colaboración están documentadas en `docs/development-guidelines.md`.

## Estructura del proyecto
```
docs/
  architecture.md
  development-guidelines.md
  diagrams/communication.md
src/
  domain/
  application/
    dto/domain_event.py
    ports/event_bus.py
    services/in_memory_event_bus.py
tests/
  unit/test_in_memory_event_bus.py
```

## Event Bus educativo
Los casos de uso publican `DomainEvent` para no acoplarse con suscriptores secundarios. Ejemplo mínimo:

```python
from datetime import datetime, timezone
from src.application.dto.domain_event import DomainEvent
from src.application.services.in_memory_event_bus import InMemoryEventBus

bus = InMemoryEventBus()

class AlertSubscriber:
    def handle(self, event: DomainEvent) -> None:
        print(event.payload["order_id"])

bus.subscribe("SellInRegistered", AlertSubscriber())
bus.publish(DomainEvent("SellInRegistered", datetime.now(timezone.utc), {"order_id": "SO-1"}))
```

Para escalar a un bus distribuido, implementa `EventBus` con la tecnología deseada (Kafka, RabbitMQ, Pub/Sub) y reemplaza la inyección en los casos de uso.

## Pruebas
- Ejecuta `python -m pytest` para validar el bus en memoria y los componentes que se agreguen.
- Ubica pruebas unitarias en `tests/unit`, pruebas de aplicación en `tests/application` y de integración en `tests/integration`.

## Próximos pasos sugeridos
1. Definir entidades/value objects del dominio en `src/domain`.
2. Crear handlers para cada caso de uso enumerado en la documentación utilizando el `EventBus`.
3. Incorporar adaptadores reales (persistencia, ERP simulado) y documentarlos con nuevos diagramas Mermaid.
