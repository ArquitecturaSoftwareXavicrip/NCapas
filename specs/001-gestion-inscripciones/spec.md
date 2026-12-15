# Feature Specification: Gestión de Inscripciones a Eventos

**Feature Branch**: `001-gestion-inscripciones`

**Created**: 2026-12-15

**Status**: Draft

**Input**: User description: "Funcionalidades sobre la inscripción"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Inscribir participantes en eventos vigentes (Priority: P1)

Un organizador necesita registrar participantes existentes en un evento deportivo futuro, ya sea directamente desde la ficha del evento o desde un formulario general de inscripciones, asignando un número de inscripción opcional (o dejando que el sistema genere uno automáticamente) para llevar control formal de los inscritos.

**Why this priority**: Es el núcleo del flujo de inscripciones; actualmente los participantes y eventos existen de forma aislada en la interfaz y no es posible inscribir personas desde la aplicación web.

**Independent Test**: Se puede probar creando un deporte, un evento futuro y un participante, registrando la inscripción desde la interfaz y verificando que aparece en el detalle del evento y del participante, además de impedir duplicados y registros en eventos pasados.

**Acceptance Scenarios**:

1. **Given** un evento deportivo con fecha futura y un participante registrado que aún no está inscrito, **When** el organizador inscribe al participante en ese evento (con o sin número de inscripción manual), **Then** el sistema crea la inscripción en estado inicial `Confirmada` (o el estado seleccionado), asigna un número de inscripción único dentro del evento si se omitió y muestra un mensaje de confirmación.
2. **Given** un participante que ya posee una inscripción activa (`Pendiente` o `Confirmada`) en un evento, **When** el organizador intenta inscribirlo nuevamente en el mismo evento, **Then** el sistema rechaza la operación y muestra un mensaje claro indicando que el participante ya está inscrito.
3. **Given** un evento cuya fecha ya transcurrió, **When** el organizador intenta inscribir un participante en dicho evento, **Then** el sistema rechaza la operación informando que no se permiten inscripciones en eventos pasados.

---

### User Story 2 - Gestionar el estado de la inscripción y cancelar o desinscribir (Priority: P2)

Un organizador necesita actualizar el estado de una inscripción (`Pendiente`, `Confirmada`, `Cancelada`), agregar observaciones breves cuando corresponda y desinscribir o cancelar la participación de una persona en un evento futuro, liberando su cupo automáticamente.

**Why this priority**: En la operación real de eventos deportivos existen inscripciones pendientes de validación, cancelaciones por retiro del participante y retiros definitivos que deben reflejarse sin perder trazabilidad.

**Independent Test**: Se puede probar creando una inscripción en estado `Pendiente`, cambiándola a `Confirmada`, luego cancelándola (verificando liberación de cupo) y finalmente desinscribiendo un participante desde la vista de evento o desde el listado de inscripciones.

**Acceptance Scenarios**:

1. **Given** una inscripción en estado `Pendiente` para un evento futuro, **When** el organizador la confirma, **Then** su estado pasa a `Confirmada` y el cambio se refleja inmediatamente en las vistas del evento, del participante y del listado de inscripciones.
2. **Given** una inscripción activa (`Pendiente` o `Confirmada`) en un evento futuro con cupo máximo, **When** el organizador cancela la inscripción o desinscribe al participante, **Then** la inscripción pasa a estado `Cancelada` (o se elimina si elige desinscribir) y el cupo ocupado disminuye en 1, quedando disponible para otro participante.
3. **Given** un participante cuya inscripción anterior en un evento futuro fue `Cancelada`, **When** el organizador vuelve a habilitar o reinscribir al participante en ese evento habiendo cupo disponible, **Then** el sistema permite reactivar su participación sin generar registros duplicados.
4. **Given** un evento cuya fecha ya transcurrió, **When** el organizador intenta cambiar el estado o eliminar una inscripción de ese evento, **Then** el sistema bloquea la modificación para preservar el registro histórico del evento realizado.

---

### User Story 3 - Controlar cupo máximo y disponibilidad de eventos (Priority: P3)

Un organizador necesita definir opcionalmente un cupo máximo de participantes para cada evento y visualizar de forma clara los cupos ocupados y disponibles, impidiendo inscripciones cuando el evento alcanza su capacidad máxima.

**Why this priority**: Permite prevenir sobreinscripciones en torneos y carreras con capacidad limitada, complementando la inscripción básica con control operativo real.

**Independent Test**: Se puede probar configurando un evento futuro con cupo máximo de 2 participantes, inscribiendo 2 personas (alcanzando estado lleno), intentando inscribir una tercera (debe rechazarse) y verificando que cancelar una de las dos vuelve a habilitar la inscripción de la tercera.

**Acceptance Scenarios**:

1. **Given** un evento futuro configurado con cupo máximo igual a `N` que ya tiene `N` inscripciones activas (`Pendiente` o `Confirmada`), **When** el organizador intenta inscribir un participante adicional, **Then** el sistema rechaza la operación indicando que el evento no tiene cupos disponibles.
2. **Given** un evento sin cupo máximo definido (campo vacío), **When** el organizador inscribe participantes en ese evento, **Then** el sistema permite inscripciones sin restricción de capacidad y muestra el cupo como "Sin límite".
3. **Given** un evento futuro con 5 inscripciones activas, **When** el organizador intenta editar el evento para fijar un cupo máximo menor a 5 (por ejemplo, 3), **Then** el sistema rechaza la actualización indicando que el cupo no puede ser inferior a los inscritos activos actuales.
4. **Given** un evento con cupo configurado, **When** un usuario consulta la lista o el detalle del evento, **Then** visualiza claramente el conteo de inscritos activos frente al cupo máximo y los cupos disponibles (o una etiqueta visual de "Cupo lleno").

---

### User Story 4 - Consultar, filtrar y navegar el registro centralizado de inscripciones (Priority: P4)

Un organizador necesita acceder desde la navegación principal a un listado centralizado de todas las inscripciones del sistema, poder filtrarlas por evento, participante o estado, ver su detalle y navegar fácilmente hacia el evento o el participante relacionado.

**Why this priority**: Brinda visibilidad global de las inscripciones sin tener que revisar evento por evento, facilitando tareas administrativas y de seguimiento.

**Independent Test**: Se puede probar creando varias inscripciones en distintos eventos y estados, abriendo la sección "Inscripciones" desde el menú principal, aplicando filtros por evento y estado, y verificando que los resultados y enlaces de detalle coinciden exactamente.

**Acceptance Scenarios**:

1. **Given** múltiples inscripciones registradas en distintos eventos y estados, **When** el organizador accede a la vista principal de Inscripciones y filtra por un evento y/o un estado específico, **Then** el sistema muestra únicamente las inscripciones que cumplen los criterios seleccionados con sus datos clave (código/número, participante, evento, fecha de inscripción y estado).
2. **Given** un participante con inscripciones en varios eventos, **When** el organizador abre el detalle del participante, **Then** observa cada evento inscrito junto con su número de inscripción y estado actual.
3. **Given** inscripciones registradas en el sistema, **When** un usuario accede a la página de inicio, **Then** visualiza un indicador resumido con el total de inscripciones activas y acceso directo a la gestión de inscripciones.

---

### Edge Cases

- ¿Qué ocurre si el organizador intenta asignar manualmente un número de inscripción que ya está siendo usado por otro participante en el mismo evento? El sistema debe rechazarlo indicando que el número de inscripción ya existe para ese evento.
- ¿Qué ocurre si el organizador ingresa un cupo máximo igual a 0 o negativo al crear o editar un evento? El sistema debe rechazar el valor exigiendo un entero positivo mayor o igual a 1 (o dejarlo vacío para "Sin límite").
- ¿Qué ocurre si el organizador intenta inscribir un participante inexistente o en un evento inexistente? El sistema debe rechazar la solicitud con un mensaje claro de entidad no encontrada.
- ¿Qué ocurre si un participante tiene una inscripción en un evento futuro y se intenta eliminar el evento o el participante? El comportamiento referencial existente debe mantenerse consistente sin dejar inscripciones huérfanas, y las vistas deben reflejar la actualización inmediatamente.
- ¿Qué ocurre cuando se intenta confirmar una inscripción cancelada en un evento que mientras tanto alcanzó su cupo máximo? El sistema debe verificar la disponibilidad de cupo antes de reactivarla y rechazar la operación si no hay cupos libres.
- ¿Qué ocurre si se envía un número de inscripción compuesto únicamente por espacios en blanco? El sistema debe tratarlo como omitido y generar un número automático válido.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST permitir crear inscripciones asociando un participante existente con un evento deportivo futuro, tanto desde el detalle del evento como desde un formulario general de inscripciones.
- **FR-002**: Cada inscripción MUST registrar: evento, participante, fecha/hora de inscripción, número de inscripción, estado (`Pendiente`, `Confirmada` o `Cancelada`) y observaciones opcionales.
- **FR-003**: Si el organizador no proporciona un número de inscripción al crear el registro, el sistema MUST generar automáticamente un número legible y único dentro del evento (por ejemplo, `INS-<id_evento>-<correlativo>`).
- **FR-004**: El sistema MUST rechazar números de inscripción duplicados dentro del mismo evento (ignorando espacios en los extremos).
- **FR-005**: El sistema MUST impedir inscribir al mismo participante más de una vez de forma activa en el mismo evento. Si existe una inscripción previa en estado `Cancelada` para ese par evento-participante, el sistema MUST permitir reactivarla actualizando su estado y observaciones en lugar de crear un registro duplicado.
- **FR-006**: El sistema MUST impedir crear, editar estado, reactivar o eliminar inscripciones pertenecientes a eventos cuya fecha ya pasó.
- **FR-007**: El sistema MUST permitir configurar opcionalmente un `cupo_maximo` entero positivo (>= 1) en cada evento; si no se especifica, el evento no tendrá límite de cupo.
- **FR-008**: Para efectos de control de aforo, el sistema MUST contabilizar como cupos ocupados únicamente las inscripciones activas (estados `Pendiente` y `Confirmada`); las inscripciones en estado `Cancelada` NO ocupan cupo.
- **FR-009**: El sistema MUST impedir crear o reactivar una inscripción cuando el evento ya alcanzó su `cupo_maximo`.
- **FR-010**: El sistema MUST impedir actualizar el `cupo_maximo` de un evento a un valor menor que la cantidad actual de inscripciones activas en dicho evento.
- **FR-011**: El sistema MUST permitir consultar el detalle de una inscripción, actualizar su estado (`Pendiente`, `Confirmada`, `Cancelada`), número de inscripción y observaciones, así como eliminar (desinscribir) una inscripción de un evento futuro previa confirmación.
- **FR-012**: El sistema MUST proveer una vista centralizada de listado de inscripciones accesible desde la navegación principal, con filtros por evento, participante y estado.
- **FR-013**: La vista de detalle de evento MUST mostrar la disponibilidad de cupo, la tabla de inscripciones con número, fecha, estado y acciones rápidas (cambiar estado / desinscribir), y un control directo para inscribir nuevos participantes cuando el evento esté vigente y con cupo disponible.
- **FR-014**: La vista de detalle de participante MUST mostrar el número de inscripción y estado de cada evento en el que figura, y la pantalla de inicio MUST mostrar el total de inscripciones activas.

### Key Entities *(include if feature involves data)*

- **Inscripción**: Representa el vínculo formal de un Participante en un Evento deportivo. Atributos clave: evento asociado, participante asociado, fecha y hora de inscripción, número de inscripción (único por evento), estado (`Pendiente`, `Confirmada`, `Cancelada`) y observaciones opcionales.
- **Evento (ampliación de atributo)**: Entidad existente que representa un evento deportivo; incorpora el atributo opcional `cupo_maximo` (capacidad máxima de inscripciones activas permitidas) y deriva su conteo de inscritos activos y cupos disponibles.
- **Participante (referencia)**: Entidad existente que representa a la persona inscrita en uno o más eventos deportivos.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Un organizador puede completar el registro de un participante en un evento vigente en menos de 30 segundos (en máximo 2 pasos desde el detalle del evento).
- **SC-002**: El 100% de los intentos inválidos (duplicados activos, eventos pasados, cupo excedido, número de inscripción repetido en el mismo evento o reducción de cupo por debajo de los inscritos activos) son bloqueados antes de persistirse y muestran un mensaje explicativo en español.
- **SC-003**: Al cancelar o desinscribir a un participante de un evento con cupo lleno, la disponibilidad del cupo se refleja inmediatamente y permite registrar un nuevo participante en el siguiente intento.
- **SC-004**: El organizador puede localizar inscripciones específicas por evento, participante o estado desde el listado centralizado en menos de 10 segundos.
- **SC-005**: Todas las funcionalidades existentes de Deportes, Participantes y Eventos continúan operando sin regresiones después de incorporar la gestión de inscripciones.

## Assumptions

- El sistema actual no exige autenticación de usuarios finales para las vistas web (uso por parte de organizadores/administradores en entorno educativo), por lo que la gestión de inscripciones sigue el mismo modelo de acceso que Deportes, Eventos y Participantes.
- Cuando se inscribe un participante desde el formulario rápido del detalle del evento sin indicar estado explícito, el estado predeterminado es `Confirmada`; desde el formulario completo de inscripción el organizador puede elegir entre `Pendiente` y `Confirmada`.
- El formato sugerido para el número de inscripción autogenerado cuando se deja vacío es legible y determinístico por evento (por ejemplo `INS-<id_evento>-001`, incrementando sin colisionar con números ya asignados en ese evento).
- Las inscripciones ya existentes en la base de datos antes de esta funcionalidad asumirán el estado `Confirmada` por defecto para mantener compatibilidad retrospectiva.
- La integración con futuras entidades del roadmap (Sedes, Categorías, Equipos, Árbitros) se realizará en sus respectivas ramas sin bloquear esta funcionalidad.
