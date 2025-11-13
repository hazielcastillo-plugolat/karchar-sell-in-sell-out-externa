# Guías de Desarrollo para Karcher – ERP Sync

Estas reglas aplican a cualquier agente o desarrollador que contribuya en `src/`, `tests/` o `docs/`.

1. **Comunicación y contexto**
   - Antes de mostrar código explica brevemente qué harás y en qué capa impacta.
   - Cuando la solución pueda escalar en el futuro, añade un ejemplo mínimo (p. ej. “para soportar un tercer retailer, crea un nuevo adaptador `RetailerAdapter` implementando `ErpGateway`”).
2. **Estilo arquitectónico**
   - Toda funcionalidad debe seguir Clean Architecture y mantener separadas las capas `domain`, `application`, `infrastructure` e `interface`.
   - Respeta SOLID: servicios con una sola responsabilidad; evita “servicios Dios”.
   - Prefiere interfaces pequeñas y específicas en `src/application/ports` o `src/domain/repositories`.
3. **Código y comentarios**
   - Usa comentarios solo cuando aclaren decisiones relevantes (ej. reglas de negocio). Nada de comentarios obvios.
   - No introduzcas frameworks o librerías inexistentes; prioriza herramientas comunes en Python o Node.js.
4. **Pruebas**
   - Sugiere y aplica al menos 1–2 pruebas unitarias cuando el cambio introduzca lógica nueva. Ubica unit tests en `tests/unit` y casos de aplicación en `tests/application`.
5. **Buenas prácticas de capas**
   - No filtres datos de infraestructura dentro del dominio; utiliza DTOs y mapeadores en la capa de aplicación.
   - Evita dependencias innecesarias entre capas; solo los adaptadores concretos pueden conocer detalles externos.
   - Cuando los casos de uso disparen procesos secundarios (notificaciones, sincronizaciones), usa el `EventBus` definido en `src/application/ports` para mantener el acoplamiento bajo.
6. **Documentación**
   - Mantén `docs/` actualizado tras cada cambio relevante. Cualquier nueva arquitectura o modificación debe incluirse con diagramas Mermaid.
   - Describe los pasos de operación o scripts CLI cuando se agreguen en `src/interface/cli`.

Seguir estas reglas asegura que los agentes futuros comprendan rápidamente la estructura actual del repositorio y mantengan un ritmo de colaboración consistente.
