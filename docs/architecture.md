# Karcher – ERP Sync: Arquitectura Basada en Clean Architecture

El objetivo es mantener un flujo claro entre las capas de dominio, aplicación y adaptadores para modelar y automatizar los procesos sell-in/sell-out que alimentan al ERP simulado.

## 1) Modelo de dominio

### Entidades, Value Objects y Agregados
- **RetailerAggregate**
  - *Entidades*: `Retailer`, `Canal`, `Sla`.
  - *Value objects*: `RetailerId`, `CanalId`, `SlaWindow`.
  - *Responsabilidades*: definir catálogos de SKU aprobados, ventanillas sell-in/sell-out, tolerancias de inventario y SLA de reposición para Walmart y Home Depot.
  - *Relaciones*: referencia `Producto` y `Inventario` para determinar políticas por canal.
  - *Reglas*: todo sell-in debe validar disponibilidad de SKU en el catálogo del retailer y respetar cantidades mínimas/máximas por orden.
- **ProductoAggregate**
  - *Entidades*: `Producto` (SKU, descripción, unidad), `Precio`, `UmbralDemanda`.
  - *Value objects*: `SkuId`, `UnidadMedida`, `CurrencyAmount`.
  - *Responsabilidades*: centralizar atributos del SKU, costos y umbrales de seguridad.
  - *Relaciones*: es referenciado por `Inventario`, `Orden` y `EventoFlujo`.
  - *Reglas*: cada SKU debe tener definidos umbrales de quiebre y sobrestock antes de permitir su comercialización.
- **InventarioAggregate**
  - *Entidades*: `Inventario`, `StockProjection`.
  - *Value objects*: `InventarioId`, `CantidadDisponible`, `CantidadComprometida`.
  - *Responsabilidades*: mantener existencias por retailer/canal, proyectar salidas y evaluar cobertura futura.
  - *Relaciones*: agregado raíz para `Orden` y `EventoFlujo` asociados al mismo SKU/retailer.
  - *Reglas*: no se permite sell-in si `CantidadDisponible - CantidadComprometida` cae por debajo del stock de seguridad; sell-out debe decrementar proyecciones primero y stock físico después.
- **OrdenAggregate**
  - *Entidades*: `Orden`, `LineaOrden`, `FlujoEstado`.
  - *Value objects*: `OrderId`, `OrderType` (sell-in/sell-out), `EstadoOrden`.
  - *Responsabilidades*: orquestar el ciclo de vida de órdenes, incluyendo aprobaciones, envíos, recepciones y conciliaciones con el ERP.
  - *Relaciones*: cada `Orden` referencia a `Inventario` y puede generar `EventoFlujo`.
  - *Reglas*: un sell-out debe vincularse a un sell-in previo o a stock existente; estados válidos: `Planificada`, `Confirmada`, `Despachada`, `Conciliada`, `Observada`.
- **EventoFlujo**
  - *Value objects*: `EventoId`, `FlujoTipo`, `Timestamp`, `Cantidad`.
  - *Responsabilidades*: registrar hechos (recepción, venta, ajuste, transferencia) para auditoría y analítica.
  - *Relaciones*: siempre ligado al agregado (`Inventario` u `Orden`) que originó el movimiento.
  - *Reglas*: los eventos son inmutables; cualquier corrección se ingresa como evento compensatorio.
- **AlertaAggregate**
  - *Entidades*: `Alerta`, `Recomendacion`.
  - *Value objects*: `AlertaId`, `NivelPrioridad`, `AlertaTipo`.
  - *Responsabilidades*: señalar riesgos de quiebre/sobrestock y sugerir acciones (nueva orden, transferencia, promoción).
  - *Relaciones*: consume indicadores de `Inventario`, `EventoFlujo` y `SimulacionERP`.
  - *Reglas*: toda alerta debe tener acción sugerida y vencimiento; prioridades se calculan por impacto proyectado.
- **SimulacionERP**
  - *Entidades*: `ErpSnapshot`, `ErpTransaction`.
  - *Value objects*: `SnapshotId`, `ExternalOrderId`.
  - *Responsabilidades*: espejar estados del ERP educativo, asegurar que cualquier ajuste en la simulación quede registrado.
  - *Relaciones*: sincroniza con `OrdenAggregate` y `InventarioAggregate`.
  - *Reglas*: la simulación es la fuente de verdad final; discrepancias generan tareas de conciliación obligatorias.

### Diagrama de contexto (Mermaid)
```mermaid
classDiagram
    class RetailerAggregate {
        RetailerId
        catalogoSku()
    }
    class ProductoAggregate {
        SkuId
        definirUmbral()
    }
    class InventarioAggregate {
        InventarioId
        proyectarStock()
    }
    class OrdenAggregate {
        OrderId
        actualizarEstado()
    }
    class EventoFlujo
    class AlertaAggregate
    class SimulacionERP

    RetailerAggregate --> ProductoAggregate : define catálogo
    InventarioAggregate --> ProductoAggregate : referencia SKU
    OrdenAggregate --> InventarioAggregate : ajusta stock
    EventoFlujo --> OrdenAggregate : rastrea movimientos
    AlertaAggregate --> InventarioAggregate : evalúa niveles
    SimulacionERP --> OrdenAggregate : sincroniza estados
```

### Diagramas de comunicación
Los detalles visuales de los flujos REST y del bus de eventos interno se encuentran en `docs/diagrams/communication.md`. Úsalos como guía para mantener consistentes los contratos de entrada y los eventos publicados.

## 2) Casos de uso (Application Layer)

| Caso de uso | Entradas | Salidas | Reglas clave | Interfaces requeridas |
|-------------|----------|---------|--------------|-----------------------|
| **RegistrarSellIn** | RetailerId, Orden sell-in con líneas, usuario | Confirmación y estado inicial | SKU debe existir en catálogo, validar stock origen y ventanas SLA | `InventoryRepository`, `OrderRepository`, `ErpGateway`, `EventLogRepository` |
| **RegistrarSellOut** | RetailerId, detalle venta, canal | Evento sell-out, ajuste de inventario | Sell-out no puede exceder stock proyectado, debe vincular evento previo | `InventoryRepository`, `OrderRepository`, `EventLogRepository` |
| **ConciliarInventario** | Periodo, RetailerId, Snapshot ERP | Reporte diferencias y ajustes propuestos | Prioriza datos ERP, genera eventos compensatorios | `InventoryRepository`, `ErpGateway`, `EventLogRepository` |
| **GenerarAlertas** | KPI request (SKU, retailer) | Lista de alertas con prioridad | Evalúa umbrales de seguridad, proyecciones de demanda | `InventoryRepository`, `AlertRepository`, `AnalyticsGateway`, `NotificationGateway` |
| **PlanReabastecimiento** | Alertas pendientes, políticas | Plan con órdenes/transferencias/promos | Crea acciones solo si capacidad logística disponible; respeta SLA | `OrderRepository`, `InventoryRepository`, `NotificationGateway` |
| **SincronizarConERP** | Eventos pendientes, timestamp | Resultado de sincronización | Transacciones idempotentes; errores generan reintentos | `ErpGateway`, `OrderRepository`, `InventoryRepository` |
| **ConsultarKpis** | Filtros (actor, periodo) | Métricas sell-in/sell-out, cobertura | Agrega solo datos consolidados; respeta permisos actor | `AnalyticsGateway`, `InventoryRepository`, `EventLogRepository` |

### Event Bus educativo
- **Ubicación**: contrato `EventBus` en `src/application/ports/event_bus.py` e implementación `InMemoryEventBus` en `src/application/services/in_memory_event_bus.py`.
- **Uso previsto**: los casos de uso publican eventos (`DomainEvent`) y los subscribers en `src/interface/subscribers` (a crear) reaccionan sin acoplarse directamente a la lógica de dominio.
- **Extensibilidad**: cuando se requiera un bus distribuido, sustituye `InMemoryEventBus` por un adaptador que implemente el mismo contrato (ej. Kafka, RabbitMQ) sin tocar los casos de uso.

## 3) Interfaces y adaptadores

- **API REST (Interface Layer)**
  - Endpoints para capturar sell-in/sell-out, revisar alertas y consultar KPIs.
  - Provee contratos versionados (`/api/v1`) para facilitar la extensión futura (ej. añadir `Retailer` adicional).
  - Ejemplo de escala: agregar `PUT /retailers/{id}/policies` con un nuevo handler manteniendo intacto el dominio.
- **CLI / Batch**
  - Scripts educativos para correr conciliaciones o sincronizaciones masivas en entornos simulados.
- **Persistence adapters**
  - Implementaciones de `InventoryRepository`, `OrderRepository`, `EventLogRepository`, `AlertRepository` (por ejemplo en PostgreSQL o MongoDB según preferencia).
- **ERP Gateway**
  - Adaptador HTTP o gRPC hacia la simulación ERP; debe soportar modo sandbox para pruebas.
- **Notification Gateway**
  - Canal (email, Teams, Slack) para alertas; enfocado en mensajes condensados que enlacen con el ERP educativo.
- **Analytics Gateway**
  - Consume un data store analítico (p. ej. un warehouse simulado) para agregar KPIs.
- **Simulation Clock**
  - Servicio para avanzar/rebobinar escenarios educativos sin alterar la lógica de dominio.

La modularización anterior permite escalar la solución introduciendo nuevos retailers o canales simplemente añadiendo adaptadores y configuraciones sin romper el núcleo de dominio ni los casos de uso existentes.

## 4) Estrategia de despliegue y riesgos iniciales

1. **Topología sugerida**: iniciar con un *monolito modular*. Permite compartir modelos y casos de uso sin sobrecostos de orquestación. Si en el futuro se requiere aislar dominios (p. ej. `Analytics` independiente), secciona los módulos actuales siguiendo los boundaries definidos y exponlos como microservicios específicos.
2. **Patrón de comunicación interna**: llamadas en proceso entre módulos y publicación de eventos de dominio (p. ej. `SellInRegistered`) dentro del monolito mediante un bus interno. Para comunicación externa usa HTTP/REST con payloads JSON. Si se necesita latencia menor entre simulador ERP y plataforma, expón un canal gRPC adicional desde `ErpGateway` sin alterar el contrato REST.
3. **Componentes principales**:
   - `Interface/API`: controla peticiones REST y valida DTOs de entrada.
   - `Application Use Cases`: coordina flujos sell-in/sell-out, conciliaciones y alertas.
   - `Domain Services`: reglas de negocio puras (calculadoras de stock, estrategia de alertas).
   - `Infrastructure/Persistence`: repositorios concretos (DB relacional/documental) y `EventLog`.
   - `ERP Gateway`: cliente hacia el ERP simulado para enviar/recibir snapshots.
   - `Notification Gateway`: canal unificado para alertas accionables.
   - `Analytics Gateway`: agrega datos históricos y KPIs.
   - `CLI/Batches`: tareas programadas (sincronización, conciliación masiva) para el entorno educativo.
4. **Riesgos técnicos a monitorear**:
   - *Consistencia de inventario*: divergencias entre el simulador ERP y el modelo interno; requiere validaciones idempotentes y reconciliaciones frecuentes.
   - *Acoplamiento excesivo*: evitar que `Application` conozca detalles de adaptadores; usa interfaces específicas para cada puerto.
   - *Crecimiento del Event Log*: planear rotación/archivado para evitar degradación de consultas.
   - *Latencia en sincronización*: monitorear tiempos de respuesta del ERP simulado y aplicar circuit breakers/reintentos.
   - *Evolución hacia microservicios*: cuando separe módulos, garantizar contratos estables y pruebas de contrato para no romper flujos educativos.
