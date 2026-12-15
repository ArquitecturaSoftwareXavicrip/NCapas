# Feature Specification: Gestión de Árbitros / Jueces

**Feature Branch**: `005-arbitros-jueces`

**Created**: 2026-12-15

**Status**: Draft

**Input**: User description: "Árbitros / Jueces"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Administrar árbitros y jueces deportivos (Priority: P1)

Un administrador deportivo necesita crear, consultar, editar y eliminar árbitros o jueces deportivos (por ejemplo "Carlos Mendoza", licencia "ARB-2026-001", nivel "Nacional", deporte "Fútbol"), registrando nombre, apellido, correo electrónico único, teléfono opcional, número de licencia único, nivel de certificación (`Local`, `Regional`, `Nacional`, `Internacional`), deporte de especialidad, estado de disponibilidad y observaciones, preservando la integridad referencial frente a deportes y eventos asignados.

**Why this priority**: Construye el registro maestro de jueces certificados necesarios para dirigir y validar las competencias deportivas.

**Independent Test**: Se puede probar creando árbitros con datos válidos, verificando normalización de correo y licencia en mayúsculas, comprobando rechazo ante correo o licencia duplicados sin distinguir mayúsculas/minúsculas, bloqueando el cambio de deporte cuando existen asignaciones en otro deporte, y bloqueando la eliminación de árbitros con asignaciones (así como la eliminación de deportes que tienen árbitros registrados).

**Acceptance Scenarios**:

1. **Given** un deporte registrado en el sistema, **When** el administrador registra un árbitro con nombre, apellido, correo único, teléfono opcional, licencia única, nivel, deporte y disponibilidad activa, **Then** el sistema normaliza los datos (correo en minúsculas y licencia en mayúsculas) y guarda el árbitro correctamente.
2. **Given** un árbitro existente con correo `juez@liga.com` y licencia `ARB-001`, **When** se intenta crear otro árbitro con correo `JUEZ@liga.com` o licencia `  arb-001 `, **Then** el sistema rechaza la operación informando la duplicidad existente.
3. **Given** un árbitro de Atletismo que ya tiene asignaciones en eventos de Atletismo, **When** el administrador intenta editar su ficha cambiando el deporte a Natación, **Then** el sistema bloquea el cambio por existir asignaciones en eventos de otro deporte.
4. **Given** un árbitro que posee asignaciones en eventos, **When** alguien intenta eliminarlo, **Then** el sistema impide la eliminación para conservar el historial arbitral.
5. **Given** un deporte que posee al menos un árbitro registrado, **When** alguien intenta eliminar ese deporte, **Then** el sistema impide la eliminación por mantener árbitros asociados.

---

### User Story 2 - Asignar y remover árbitros/jueces en eventos vigentes (Priority: P2)

Un organizador necesita designar el cuerpo arbitral directamente desde la ficha de cada evento deportivo futuro, indicando el árbitro, su rol (`Árbitro Principal`, `Árbitro Asistente`, `Cronometrador / Mesa` o `Juez de Línea`) y observaciones opcionales, así como remover asignaciones cuando sea necesario antes de la realización del evento.

**Why this priority**: Habilita la asignación operativa de jueces por evento para conformar el equipo arbitral oficial.

**Independent Test**: Se puede probar abriendo un evento futuro del mismo deporte del árbitro, asignando un `Árbitro Principal` y un `Árbitro Asistente` desde la sección Cuerpo Arbitral, comprobando su visualización tanto en la ficha del evento como en la ficha del árbitro, y removiendo una asignación correctamente.

**Acceptance Scenarios**:

1. **Given** un evento deportivo futuro y un árbitro disponible de ese mismo deporte, **When** el organizador asigna el árbitro indicando un rol y observaciones opcionales desde la ficha del evento, **Then** la asignación queda registrada y visible en el evento y en la ficha del árbitro.
2. **Given** un árbitro ya asignado a un evento vigente, **When** el organizador presiona "Remover" en la tabla de Cuerpo Arbitral del evento, **Then** se elimina esa asignación sin borrar el registro maestro del árbitro ni el evento.

---

### User Story 3 - Garantizar coherencia deportiva, disponibilidad y ausencia de conflictos arbitrales (Priority: P3)

Un organizador necesita que el sistema impida automáticamente designaciones inválidas: árbitros de otro deporte, árbitros no disponibles, asignaciones duplicadas del mismo árbitro en un evento, más de un `Árbitro Principal` por evento, conflictos de horario en la misma fecha/hora, mutaciones en eventos pasados y conflictos de imparcialidad cuando el árbitro está inscrito activamente como participante en el mismo evento.

**Why this priority**: Asegura la validez reglamentaria, logística e imparcial de las designaciones arbitrales.

**Independent Test**: Se puede probar intentando asignar: (a) un árbitro no disponible, (b) un árbitro de otro deporte, (c) el mismo árbitro dos veces al mismo evento, (d) un segundo `Árbitro Principal` en un evento que ya tiene uno, (e) un árbitro ya asignado a otro evento con la misma fecha y hora, (f) un árbitro cuyo correo coincide con un participante con inscripción activa en ese evento, y (g) asignar o remover en un evento pasado.

**Acceptance Scenarios**:

1. **Given** un árbitro marcado como no disponible o especializado en un deporte distinto al del evento, **When** alguien intenta asignarlo al evento, **Then** el sistema rechaza la asignación indicando el motivo en español.
2. **Given** un evento que ya tiene asignado al árbitro X o ya cuenta con un `Árbitro Principal`, **When** se intenta volver a asignar al árbitro X o designar un segundo `Árbitro Principal`, **Then** el sistema bloquea la operación informando el conflicto de asignación.
3. **Given** un árbitro asignado al Evento A en la fecha y hora T, **When** alguien intenta asignarlo al Evento B que también ocurre exactamente en la fecha y hora T, **Then** el sistema rechaza la asignación por conflicto de horario.
4. **Given** una persona registrada como participante (con inscripción pendiente o confirmada en el Evento A) y como árbitro con el mismo correo electrónico, **When** alguien intenta asignarla como árbitro del Evento A, **Then** el sistema bloquea la asignación por conflicto de rol entre participante activo y árbitro.
5. **Given** un evento cuya fecha ya transcurrió, **When** alguien intenta asignar o remover árbitros en ese evento, **Then** el sistema bloquea la operación manteniendo el historial en modo de solo lectura.

---

### User Story 4 - Consultar, filtrar y navegar árbitros desde el menú, inicio y ficha del evento (Priority: P4)

Un organizador necesita acceder al módulo de Árbitros desde la barra de navegación principal y desde la pantalla de inicio ("Árbitros Disponibles"), filtrar árbitros por deporte, nivel y disponibilidad, y consultar en el detalle de cada árbitro sus asignaciones registradas.

**Why this priority**: Agiliza la búsqueda de jueces disponibles según certificación y especialidad desde cualquier punto del sistema.

**Independent Test**: Se puede probar creando árbitros en distintos deportes, niveles y estados de disponibilidad, filtrando en "Árbitros → Listar" por deporte, nivel y disponibilidad, verificando el contador en la página principal de inicio y consultando la tabla de eventos asignados en el detalle del árbitro.

**Acceptance Scenarios**:

1. **Given** árbitros registrados en distintos deportes, niveles y estados de disponibilidad, **When** el organizador ingresa a "Árbitros → Listar" y filtra por deporte, nivel y/o disponibilidad, **Then** visualiza únicamente los árbitros coincidentes con su licencia, nivel, deporte, estado y total de asignaciones.
2. **Given** árbitros disponibles y no disponibles registrados, **When** el organizador abre la página principal de inicio, **Then** visualiza la tarjeta resumen "Árbitros Disponibles" con el conteo exacto y enlace directo al listado de árbitros.
3. **Given** un árbitro con eventos asignados, **When** el organizador consulta el detalle del árbitro, **Then** visualiza sus datos personales, certificación y la lista de eventos con el rol desempeñado.

---

### Edge Cases

- ¿Qué ocurre si se ingresan `nombre`, `apellido`, `email` o `licencia` compuestos únicamente por espacios en blanco? Deben rechazarse como campos obligatorios vacíos.
- ¿Qué ocurre con `licencia` escrita con minúsculas y espacios (por ejemplo `"  arb-2026-10  "`)? Debe normalizarse a `"ARB-2026-10"` antes de validar unicidad y guardar.
- ¿Qué ocurre si un participante tenía una inscripción en estado `Cancelada` en un evento y su mismo correo pertenece a un árbitro? Al no estar inscrito activamente, sí puede ser asignado como árbitro (solo las inscripciones activas generan conflicto de imparcialidad).
- ¿Qué ocurre si un árbitro pasa a no disponible (`disponible = False`) después de haber sido asignado a un evento futuro? Las asignaciones ya existentes se conservan visibles, pero no se permiten nuevas asignaciones de ese árbitro hasta volver a marcarlo disponible.
- ¿Qué ocurre con eventos existentes que aún no tienen árbitros asignados? Continúan operando con normalidad sin requerir cuerpo arbitral obligatorio.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST permitir crear, listar, consultar detalle, editar y eliminar árbitros/jueces deportivos accesibles desde el menú principal ("Árbitros") y desde el resumen del inicio.
- **FR-002**: Cada árbitro MUST registrar: nombre (obligatorio), apellido (obligatorio), correo electrónico (obligatorio, válido y único insensible a mayúsculas), teléfono opcional, número de licencia (obligatorio y único insensible a mayúsculas), nivel (`Local`, `Regional`, `Nacional` o `Internacional`, por defecto `Local`), deporte de especialidad (obligatorio), disponibilidad (verdadero por defecto), observaciones opcionales y fecha de creación.
- **FR-003**: El sistema MUST normalizar textos eliminando espacios extremos, guardar correo electrónico en minúsculas y licencia en mayúsculas, y rechazar campos obligatorios vacíos o duplicados.
- **FR-004**: El sistema MUST impedir eliminar un deporte que tenga árbitros asociados.
- **FR-005**: El sistema MUST impedir eliminar un árbitro que tenga asignaciones en eventos.
- **FR-006**: El sistema MUST impedir cambiar el deporte principal de un árbitro si existen asignaciones vinculadas a eventos de otro deporte.
- **FR-007**: El sistema MUST permitir asignar y remover árbitros/jueces en eventos deportivos vigentes desde la ficha de detalle del evento, especificando el rol (`Árbitro Principal`, `Árbitro Asistente`, `Cronometrador / Mesa` o `Juez de Línea`) y observaciones opcionales.
- **FR-008**: Al asignar un árbitro a un evento, el sistema MUST validar que el evento no sea pasado, que el árbitro exista, esté disponible y pertenezca al mismo deporte del evento (`arbitro.deporte == evento.deporte`).
- **FR-009**: El sistema MUST impedir asignar al mismo árbitro más de una vez en el mismo evento.
- **FR-010**: El sistema MUST impedir asignar más de un `Árbitro Principal` dentro del mismo evento.
- **FR-011**: El sistema MUST impedir asignar un árbitro a un evento si ya se encuentra asignado a otro evento programado exactamente en la misma fecha y hora.
- **FR-012**: El sistema MUST impedir asignar un árbitro a un evento si su correo electrónico coincide (insensible a mayúsculas) con el de un participante que posee una inscripción activa (`Pendiente` o `Confirmada`) en ese mismo evento.
- **FR-013**: El sistema MUST impedir remover asignaciones arbitrales de eventos cuya fecha ya transcurrió.
- **FR-014**: El listado centralizado de árbitros MUST permitir filtrar por deporte, nivel y estado de disponibilidad, mostrando licencia, nivel, deporte, disponibilidad y cantidad de asignaciones.
- **FR-015**: La página principal de inicio MUST mostrar la tarjeta resumen "Árbitros Disponibles", la ficha de cada árbitro MUST mostrar sus asignaciones en eventos y la ficha de cada evento MUST incluir la sección "Cuerpo Arbitral".

### Key Entities *(include if feature involves data)*

- **Árbitro / Juez**: Persona certificada para dirigir competencias de un deporte específico. Atributos: nombre, apellido, email (único), teléfono opcional, licencia (única), nivel, deporte, disponibilidad, observaciones y fecha de creación.
- **Asignación de Árbitro en Evento**: Relación entre un Evento y un Árbitro que define el rol desempeñado en esa competencia (`Árbitro Principal`, `Árbitro Asistente`, `Cronometrador / Mesa`, `Juez de Línea`), observaciones opcionales y fecha de asignación.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Un organizador puede registrar un árbitro y asignarlo a un evento futuro del mismo deporte en menos de 1 minuto.
- **SC-002**: El 100% de las validaciones de dominio (email/licencia duplicados, deporte distinto, árbitro no disponible, doble asignación en el mismo evento, segundo `Árbitro Principal`, conflicto horario exacto, conflicto árbitro-participante activo en el evento, mutaciones en eventos pasados y borrado con dependencias en árbitros o deportes) bloquean la operación antes de persistir con mensaje claro en español.
- **SC-003**: Un organizador puede filtrar árbitros por deporte, nivel y disponibilidad desde el listado centralizado en menos de 10 segundos.
- **SC-004**: El 100% de las funcionalidades previas (Deportes, Sedes, Categorías por evento, Equipos/Clubes, Participantes, Eventos e Inscripciones) mantienen su comportamiento sin regresiones.

## Assumptions

- Los conflictos de horario para un árbitro evalúan coincidencia exacta de fecha y hora (`evento.fecha`) entre eventos distintos, siguiendo el mismo criterio utilizado para reservas de sedes en el proyecto.
- Un árbitro puede tener también un registro como participante con el mismo correo electrónico en distintos eventos, pero no puede desempeñar simultáneamente ambos roles (árbitro y participante activo) en el mismo evento.
- La asignación de cuerpo arbitral a un evento es opcional para preservar compatibilidad total con eventos existentes y pruebas anteriores.
