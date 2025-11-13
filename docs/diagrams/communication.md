# Diagramas de Comunicación

## Flujo REST Sell-In → ERP
```mermaid
sequenceDiagram
    participant RetailerAPI as Retailer API
    participant Interface as Interface/API Layer
    participant UseCase as Application.UseCase
    participant Domain as Domain Services
    participant ERP as ERP Gateway (Sim)

    RetailerAPI->>Interface: POST /api/v1/sell-in
    Interface->>UseCase: DTO SellInRequest
    UseCase->>Domain: validarOrden()
    Domain-->>UseCase: OrdenValidada
    UseCase->>ERP: enviarOrden(OrdenValidada)
    ERP-->>UseCase: Ack + ExternalOrderId
    UseCase-->>Interface: SellInResponse
    Interface-->>RetailerAPI: 202 Accepted
```

## Publicación de eventos internos
```mermaid
flowchart LR
    A[Use Case Handler] -->|raiseEvent| B(EventBus Interface)
    B --> C[InMemoryEventBus]
    C --> D[InventoryProjectionSubscriber]
    C --> E[AlertGeneratorSubscriber]
    C --> F[ErpSyncSubscriber]

    subgraph Application Layer
        A
        B
    end
    subgraph Interface/Subscribers
        D
        E
        F
    end
```

Estos diagramas sirven como referencia rápida sobre cómo viajan las peticiones REST y cómo los eventos de dominio se propagan dentro del monolito modular.
