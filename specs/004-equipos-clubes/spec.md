# Feature Specification: Gestión de Equipos / Clubes

**Feature Branch**: `004-equipos-clubes`

**Created**: 2026-12-15

**Status**: Draft

**Input**: User description: "Equipos / Clubes"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Administrar equipos/clubes deportivos (Priority: P1)

Un administrador deportivo necesita crear, consultar, editar y eliminar equipos o clubes deportivos (por ejemplo "Club Deportivo Los Cóndores", sigla "LDC", deporte "Fútbol", ciudad "Quito"), indicando nombre, sigla opcional, deporte principal, ciudad, entrenador o delegado opcional, estado activo/inactivo y descripción, garantizando integridad referencial respecto a deportes, miembros e inscripciones.

**Why this priority**: Establece el catálogo maestro de clubes y equipos sobre el cual se afilian participantes y se representan delegaciones en los eventos.

**Independent Test**: Se puede probar creando equipos con nombres válidos, comprobando rechazo ante nombre duplicado insensible a mayúsculas o campos obligatorios vacíos, editando atributos, bloqueando el cambio de deporte cuando existen inscripciones asociadas en otro deporte, y bloqueando la eliminación cuando el equipo tiene miembros o inscripciones (o al intentar eliminar un deporte que posee equipos asociados).

**Acceptance Scenarios**:

1. **Given** un deporte registrado en el sistema, **When** el administrador crea un equipo con nombre único, sigla opcional, deporte, ciudad, entrenador opcional y estado activo, **Then** el sistema normaliza los textos (sigla en mayúsculas), registra el equipo y lo muestra en el listado y ficha de detalle.
2. **Given** un equipo llamado "Club Los Cóndores", **When** el administrador intenta crear otro equipo llamado "  club los cóndores  ", **Then** el sistema rechaza la operación indicando que ya existe un equipo con ese nombre.
3. **Given** un equipo que posee participantes afiliados o inscripciones registradas en eventos, **When** el administrador intenta eliminarlo, **Then** el sistema impide la eliminación informando las dependencias activas.
4. **Given** un deporte que tiene al menos un equipo asociado, **When** alguien intenta eliminar ese deporte, **Then** el sistema bloquea la eliminación para preservar la integridad referencial.
5. **Given** un equipo de Fútbol con inscripciones en eventos de Fútbol, **When** el administrador intenta cambiar el deporte principal del equipo a Atletismo, **Then** el sistema rechaza el cambio por existir inscripciones vinculadas a otro deporte.

---

### User Story 2 - Afiliar participantes a equipos/clubes (Priority: P2)

Un organizador necesita afiliar opcionalmente a cada participante a un equipo o club activo tanto desde el formulario del participante como mediante la gestión rápida de miembros en la ficha del equipo, así como desvincular miembros cuando dejen de pertenecer al club.

**Why this priority**: Permite mantener actualizada la plantilla de integrantes de cada club y evitar duplicidades o afiliaciones inconsistentes.

**Independent Test**: Se puede probar afiliando un participante a un equipo activo desde la ficha de participante y desde el detalle del equipo, verificando que un equipo inactivo rechaza nuevas afiliaciones, que un participante ya afiliado al mismo equipo o a otro equipo distinto no puede reasignarse silenciosamente desde la acción rápida del equipo, y que se puede remover un miembro correctamente.

**Acceptance Scenarios**:

1. **Given** un equipo activo y un participante sin equipo asignado, **When** el organizador agrega al participante como miembro desde la ficha del equipo o desde la edición del participante, **Then** el participante queda afiliado y aparece en la tabla de miembros del equipo.
2. **Given** un equipo marcado como inactivo, **When** alguien intenta afiliar a un participante nuevo o cambiar a otro participante hacia ese equipo, **Then** el sistema rechaza la operación indicando que el equipo está inactivo.
3. **Given** un participante que ya pertenece a un equipo que posteriormente pasó a estado inactivo, **When** el organizador edita el teléfono o apellido del participante manteniendo su equipo actual, **Then** el sistema permite guardar los cambios sin forzar la desvinculación.
4. **Given** un participante afiliado al Equipo A, **When** desde la ficha del Equipo B se intenta agregarlo rápidamente sin haberlo desvinculado del Equipo A, **Then** el sistema rechaza la operación indicando que el participante ya pertenece a otro equipo (aunque sí permite cambiarlo explícitamente desde la edición de participante hacia un equipo activo).
5. **Given** un participante afiliado a un equipo, **When** el organizador presiona "Remover" en la ficha del equipo, **Then** el participante queda desvinculado sin eliminar al participante ni sus inscripciones históricas.

---

### User Story 3 - Representar equipos/clubes en inscripciones de eventos (Priority: P3)

Un organizador necesita registrar opcionalmente el equipo o club al que representa un participante al inscribirlo en un evento (o al editar su inscripción), validando coherencia de deporte y disponibilidad/estado del equipo, manteniendo total compatibilidad con inscripciones individuales sin equipo.

**Why this priority**: Conecta los clubes con la competencia real dentro de cada evento sin romper las inscripciones individuales existentes.

**Independent Test**: Se puede probar inscribiendo un participante en un evento de Fútbol representando a un equipo activo de Fútbol (desde inscripción rápida y formulario general), comprobando rechazo si se selecciona un equipo de otro deporte o inactivo, y verificando que las inscripciones sin equipo continúan funcionando normalmente.

**Acceptance Scenarios**:

1. **Given** un evento vigente de Atletismo y un equipo activo de Atletismo, **When** el organizador inscribe a un participante seleccionando dicho equipo, **Then** la inscripción guarda la representación del equipo y la muestra en las vistas de evento, categoría, inscripciones y equipo.
2. **Given** un evento de Natación y un equipo registrado en Fútbol, **When** alguien intenta registrar o editar una inscripción del evento asociando el equipo de Fútbol, **Then** el sistema rechaza la operación indicando que el equipo no pertenece al deporte del evento.
3. **Given** un equipo marcado como inactivo, **When** alguien intenta usarlo en una nueva inscripción o cambiar una inscripción hacia ese equipo, **Then** el sistema rechaza la operación indicando que el equipo no está activo.
4. **Given** una inscripción ya guardada con un equipo que posteriormente pasó a inactivo, **When** el organizador edita únicamente el número o las observaciones de esa inscripción sin cambiar de equipo, **Then** el sistema permite guardar la edición.
5. **Given** un evento en el que no se selecciona ningún equipo, **When** se registra o edita una inscripción individual, **Then** el sistema permite completarla normalmente con total retrocompatibilidad.

---

### User Story 4 - Consultar, filtrar y navegar equipos desde el menú, dashboard y fichas relacionadas (Priority: P4)

Un organizador necesita acceder al módulo de Equipos desde la barra de navegación principal y desde el panel de inicio ("Equipos Activos"), filtrar el listado por deporte, ciudad y estado activo/inactivo, y visualizar el equipo asociado en las vistas de participantes, inscripciones, evento y categoría.

**Why this priority**: Facilita la consulta operativa de delegaciones y el seguimiento rápido desde cualquier vista relacionada del sistema.

**Independent Test**: Se puede probar creando varios equipos (activos e inactivos, en distintas ciudades y deportes), filtrando en "Equipos → Listar" por deporte, ciudad y estado, verificando el contador en la pantalla de inicio y comprobando la columna/campo Equipo en participantes, inscripciones, detalle de evento y detalle de categoría.

**Acceptance Scenarios**:

1. **Given** equipos registrados en diferentes deportes, ciudades y estados, **When** el organizador accede a "Equipos → Listar" y aplica filtros por deporte, ciudad y/o estado activo, **Then** se muestran únicamente los equipos coincidentes con su sigla, deporte, ciudad, total de miembros e inscripciones.
2. **Given** equipos activos e inactivos en el sistema, **When** el organizador abre la página principal de inicio, **Then** visualiza la tarjeta resumen "Equipos Activos" con el conteo exacto y enlace directo al listado de equipos.
3. **Given** participantes afiliados a un equipo e inscripciones vinculadas a un equipo, **When** el organizador consulta el detalle del equipo, listado/detalle de participantes, detalle de evento, detalle de categoría y listado/detalle de inscripciones, **Then** visualiza correctamente el nombre/sigla del equipo con enlace a su ficha.

---

### Edge Cases

- ¿Qué ocurre si el usuario ingresa `nombre` o `ciudad` compuestos únicamente por espacios en blanco? Deben rechazarse como campos obligatorios vacíos.
- ¿Qué ocurre con las variaciones de mayúsculas/minúsculas y espacios en `sigla` (por ejemplo `"  ldu  "`)? Debe limpiarse a `"LDU"`, o quedar vacía cuando solo contiene espacios.
- ¿Qué ocurre si un evento pasado tiene inscripciones asociadas a un equipo? No se bloquea la lectura en la ficha del equipo, pero las acciones rápidas de cambio en eventos pasados siguen restringidas por la regla existente de inscripciones.
- ¿Qué ocurre si se intenta agregar como miembro desde la ficha del equipo a un participante que ya está en ese mismo equipo? Debe rechazarse informando que ya es miembro de ese equipo.
- ¿Qué ocurre con los participantes e inscripciones creados antes de esta funcionalidad? Conservan `equipo` vacío y siguen operando sin restricciones adicionales.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST permitir crear, listar, consultar detalle, editar y eliminar equipos/clubes deportivos accesibles desde el menú principal ("Equipos") y desde el resumen del inicio.
- **FR-002**: Cada equipo MUST registrar: nombre (obligatorio y único sin distinguir mayúsculas/minúsculas), sigla opcional (hasta 15 caracteres, normalizada en mayúsculas), deporte asociado (obligatorio), ciudad (obligatoria), entrenador opcional, indicador de estado activo (verdadero por defecto), descripción opcional y fecha de creación.
- **FR-003**: El sistema MUST normalizar textos eliminando espacios extremos y rechazar nombres o ciudades vacíos, así como nombres duplicados insensibles a mayúsculas/minúsculas.
- **FR-004**: El sistema MUST impedir eliminar un deporte que tenga equipos asociados.
- **FR-005**: El sistema MUST impedir eliminar un equipo que tenga participantes afiliados o inscripciones asociadas.
- **FR-006**: El sistema MUST impedir cambiar el deporte principal de un equipo si existen inscripciones asociadas a ese equipo cuyo evento pertenezca a un deporte distinto.
- **FR-007**: Cada participante MUST poder afiliarse opcionalmente a un equipo/club desde su formulario de creación/edición y desde la gestión de miembros en la ficha del equipo.
- **FR-008**: El sistema MUST impedir afiliar un participante a un equipo inactivo; en edición de participante solo se permitirá conservar el mismo equipo si ya lo tenía previamente asignado.
- **FR-009**: Desde la acción rápida de agregar miembro en la ficha de un equipo, el sistema MUST validar que el equipo esté activo, que el participante exista, que no pertenezca ya al mismo equipo y que no pertenezca a otro equipo distinto sin desvinculación previa, y MUST permitir remover a un miembro existente.
- **FR-010**: Cada inscripción en evento MUST poder asociar opcionalmente un equipo/club tanto en el formulario completo de inscripción como en la inscripción rápida del detalle de evento.
- **FR-011**: Cuando una inscripción especifica un equipo, el sistema MUST validar que el equipo exista y que su deporte coincida con el deporte del evento (`equipo.deporte == evento.deporte`).
- **FR-012**: Al asignar o cambiar el equipo de una inscripción (creación, reactivación o actualización cambiando de equipo), el sistema MUST validar que el equipo esté activo; si al editar una inscripción no se cambia el equipo previamente asignado, permitirá conservarlo aunque el equipo esté inactivo.
- **FR-013**: El listado centralizado de equipos MUST permitir filtrar por deporte, ciudad y estado activo/inactivo, y mostrar el resumen de miembros e inscripciones de cada equipo.
- **FR-014**: La página principal de inicio MUST mostrar el contador de "Equipos Activos" con enlace al módulo de equipos.
- **FR-015**: Las vistas de participantes (creación/edición, listado, detalle), inscripciones (creación/edición, listado, detalle), detalle de evento y detalle de categoría MUST mostrar el equipo asignado cuando exista.

### Key Entities *(include if feature involves data)*

- **Equipo / Club**: Entidad deportiva vinculada a un deporte específico que agrupa participantes y representa delegaciones en eventos. Atributos: nombre (único), sigla opcional, deporte, ciudad, entrenador opcional, activo, descripción opcional y fecha de creación.
- **Participante (ampliación de relación)**: Incorpora una referencia opcional hacia su equipo o club de afiliación actual.
- **Inscripción (ampliación de relación)**: Incorpora una referencia opcional hacia el equipo o club al que representa el participante en ese evento.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Un organizador puede crear un equipo, afiliar un participante y registrar su inscripción representando al equipo en menos de 1 minuto.
- **SC-002**: El 100% de las validaciones de dominio (nombre duplicado, deporte distinto al del evento en inscripciones, equipo inactivo en nuevas afiliaciones/inscripciones, cambio de deporte con inscripciones de otro deporte, conflicto de reasignación rápida y borrado con dependencias en equipos o deportes) bloquean la operación antes de persistir con mensaje claro en español.
- **SC-003**: Un organizador puede filtrar equipos por deporte, ciudad y estado activo desde el listado centralizado en menos de 10 segundos.
- **SC-004**: El 100% de las funcionalidades previas (Deportes, Sedes, Categorías por evento, Participantes, Eventos e Inscripciones individuales sin equipo) mantienen su comportamiento sin regresiones.

## Assumptions

- Un participante pertenece como máximo a un equipo/club de forma simultánea (`equipo` opcional en el perfil del participante), lo que mantiene la estructura simple y coherente con el alcance de la asignatura.
- En inscripciones a eventos, la selección de equipo es opcional para conservar compatibilidad total con competidores individuales y con datos o pruebas previas.
- Un equipo se asocia a un deporte principal; las inscripciones que representen a ese equipo deben corresponder a eventos de ese mismo deporte.
