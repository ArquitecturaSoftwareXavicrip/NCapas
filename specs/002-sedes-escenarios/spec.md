# Feature Specification: Gestión de Sedes y Escenarios Deportivos

**Feature Branch**: `002-sedes-escenarios`

**Created**: 2026-12-15

**Status**: Draft

**Input**: User description: "Sedes / Escenarios deportivos"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Administrar el catálogo de sedes y escenarios deportivos (Priority: P1)

Un organizador necesita registrar, consultar, editar y eliminar sedes o escenarios deportivos (como estadios, coliseos, canchas, piscinas o pistas), guardando su nombre, tipo de escenario, ciudad, dirección, capacidad máxima de aforo, disponibilidad y observaciones, para centralizar los lugares donde se realizan los eventos.

**Why this priority**: Es la base operativa del módulo; sin un catálogo estructurado de sedes no es posible asignar escenarios a eventos ni controlar aforos ni disponibilidad de recintos.

**Independent Test**: Se puede probar creando una sede, consultándola en el listado y en su ficha de detalle, editando sus atributos, intentando crear una sede con nombre duplicado o capacidad inválida (deben rechazarse), y eliminando una sede sin eventos frente a una sede con eventos asociados (esta última debe bloquearse).

**Acceptance Scenarios**:

1. **Given** un organizador en el formulario de creación de sede, **When** ingresa un nombre único, tipo de escenario, ciudad, dirección y una capacidad positiva (o vacía si no aplica límite), **Then** el sistema registra la sede como disponible por defecto, normaliza los textos y muestra un mensaje de confirmación.
2. **Given** una sede registrada con el nombre "Estadio Olímpico", **When** el organizador intenta crear otra sede con el mismo nombre (incluso con diferencias de mayúsculas/minúsculas o espacios en los extremos), **Then** el sistema rechaza la operación indicando que ya existe una sede con ese nombre.
3. **Given** una sede que tiene al menos un evento asociado, **When** el organizador intenta eliminarla, **Then** el sistema impide la eliminación y muestra un mensaje explicando que posee eventos asociados.
4. **Given** una sede sin eventos asociados, **When** el organizador confirma su eliminación, **Then** el sistema elimina la sede y muestra confirmación.

---

### User Story 2 - Asociar sedes a eventos deportivos y validar coherencia de aforo (Priority: P2)

Un organizador necesita vincular un evento deportivo con una sede disponible del catálogo al crearlo o editarlo, asegurando que el cupo máximo del evento no exceda la capacidad del escenario y que no se puedan asignar sedes inactivas o reducir la capacidad de una sede por debajo de los eventos futuros ya comprometidos.

**Why this priority**: Conecta el catálogo de sedes con el núcleo del sistema (Eventos e Inscripciones), garantizando consistencia real entre la capacidad física del escenario y el cupo configurado en cada evento.

**Independent Test**: Se puede probar creando una sede disponible con capacidad 100 y otra inactiva, asociando la sede disponible a un evento futuro con cupo 80 (éxito), intentando fijar cupo 120 en ese evento (rechazo), intentando asignar la sede inactiva (rechazo), e intentando reducir la capacidad de la sede a 50 mientras existe el evento con cupo 80 (rechazo).

**Acceptance Scenarios**:

1. **Given** una sede disponible con capacidad de 100 personas, **When** el organizador crea o edita un evento futuro asociando esa sede y un cupo máximo de 80 (o sin cupo máximo), **Then** el sistema guarda la asociación y muestra la sede con enlace directo en el listado y detalle del evento.
2. **Given** una sede disponible con capacidad de 50 personas, **When** el organizador intenta crear o editar un evento asociado a esa sede con un cupo máximo de 60, **Then** el sistema rechaza la operación indicando que el cupo del evento supera la capacidad de la sede.
3. **Given** una sede marcada como no disponible (inactiva), **When** el organizador intenta asignarla a un evento nuevo o cambiar un evento hacia esa sede, **Then** el sistema rechaza la operación informando que la sede no está disponible.
4. **Given** una sede con un evento futuro que tiene cupo máximo de 80 (o 30 participantes inscritos activos), **When** el organizador intenta editar la sede para fijar una capacidad menor a 80 (o menor a 30 si el evento no tenía cupo), **Then** el sistema rechaza el cambio para preservar la coherencia de aforo de los eventos vigentes.

---

### User Story 3 - Prevenir conflictos de programación en la misma sede (Priority: P3)

Un organizador necesita que el sistema impida programar dos eventos en la misma sede en exactamente la misma fecha y hora, y poder visualizar en la ficha de detalle de cada sede los eventos programados en ella.

**Why this priority**: Evita reservas dobles del mismo escenario deportivo y da visibilidad directa de la agenda de cada recinto.

**Independent Test**: Se puede probar programando un evento en "Coliseo Mayor" para una fecha y hora futura, intentando crear o mover un segundo evento a "Coliseo Mayor" en esa misma fecha y hora (debe rechazarse), programándolo en otro horario (éxito) y comprobando que ambos aparecen en el detalle de la sede.

**Acceptance Scenarios**:

1. **Given** una sede con un evento programado para el 20/01/2027 a las 10:00, **When** el organizador intenta crear o reprogramar otro evento distinto en la misma sede para el 20/01/2027 a las 10:00, **Then** el sistema rechaza la operación indicando que ya existe otro evento programado en esa sede para la misma fecha y hora.
2. **Given** una sede con un evento programado para el 20/01/2027 a las 10:00, **When** el organizador edita ese mismo evento sin cambiar su sede ni su horario (por ejemplo, actualiza su descripción), **Then** el sistema permite guardar el cambio sin falso conflicto consigo mismo.
3. **Given** una sede con eventos asociados, **When** un usuario consulta el detalle de la sede, **Then** visualiza los datos del escenario y el listado de eventos programados en ella con acceso directo a cada evento.

---

### User Story 4 - Consultar, filtrar sedes y visualizar métricas en el inicio (Priority: P4)

Un organizador necesita buscar y filtrar sedes por ciudad, tipo de escenario y disponibilidad desde una sección dedicada en la navegación principal, además de ver el total de sedes disponibles en la página de inicio.

**Why this priority**: Facilita localizar rápidamente escenarios aptos al planificar eventos cuando el catálogo crece.

**Independent Test**: Se puede probar registrando sedes en distintas ciudades, tipos y estados de disponibilidad, aplicando combinaciones de filtros en el listado de sedes y verificando el contador de sedes disponibles en la página de inicio.

**Acceptance Scenarios**:

1. **Given** múltiples sedes registradas en diferentes ciudades, tipos y estados de disponibilidad, **When** el organizador accede a "Sedes → Listar" y filtra por ciudad, tipo de escenario y/o disponibilidad, **Then** el sistema muestra únicamente las sedes que cumplen los criterios junto con la cantidad de eventos asociados.
2. **Given** sedes registradas (algunas disponibles y otras no disponibles), **When** un usuario abre la página de inicio, **Then** visualiza un indicador resumido con el total de sedes disponibles y acceso directo al listado de sedes.

---

### Edge Cases

- ¿Qué ocurre si el organizador intenta registrar una sede con capacidad igual a 0 o negativa? El sistema debe rechazar el valor exigiendo un entero positivo mayor o igual a 1 (o dejarlo vacío si no se desea fijar límite).
- ¿Qué ocurre si el organizador ingresa nombre, ciudad o dirección compuestos solo por espacios en blanco? El sistema debe rechazarlos como campos obligatorios vacíos.
- ¿Qué ocurre con los eventos que ya existían antes de esta funcionalidad y solo tenían texto en `lugar` sin sede asignada? Siguen funcionando normalmente con `sede` vacía (opcional), mostrando el valor de `lugar` sin errores ni migraciones destructivas.
- ¿Qué ocurre si al crear un evento el organizador selecciona una sede y deja el campo `lugar` vacío (o lo ingresa)? Si `lugar` se ingresa se conserva; si se deja vacío habiendo seleccionado una sede, el sistema puede completarlo automáticamente con el nombre/ciudad de la sede para mantener consistencia en vistas existentes.
- ¿Qué ocurre si una sede ya asignada a un evento futuro se marca posteriormente como "No disponible"? Se permite inactivar la sede para futuros eventos nuevos sin romper los eventos ya asociados, pero el sistema impide asignar esa sede a nuevos eventos o cambiar otros eventos hacia ella.
- ¿Qué ocurre si se intenta ver, editar o eliminar una sede inexistente? El sistema debe mostrar un mensaje claro indicando que la sede no fue encontrada sin provocar errores internos.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST permitir crear, listar, ver detalle, editar y eliminar sedes/escenarios deportivos accesibles desde la navegación principal ("Sedes").
- **FR-002**: Cada sede MUST registrar: nombre (obligatorio y único sin distinguir mayúsculas/minúsculas), tipo de escenario (seleccionable entre un catálogo predefinido: `Estadio`, `Coliseo`, `Cancha`, `Piscina`, `Pista`, `Complejo Deportivo`, `Otro`), ciudad (obligatoria), dirección (obligatoria), capacidad máxima opcional (entero positivo `>= 1`), estado de disponibilidad (`Disponible` por defecto) y observaciones opcionales.
- **FR-003**: El sistema MUST normalizar textos eliminando espacios en los extremos y rechazar nombres duplicados (comparación insensible a mayúsculas/minúsculas), campos obligatorios vacíos y capacidades menores a 1.
- **FR-004**: El sistema MUST impedir eliminar una sede que tenga eventos asociados, mostrando un mensaje claro en español.
- **FR-005**: El sistema MUST permitir asociar opcionalmente una sede a cada evento al crearlo o editarlo, manteniendo retrocompatibilidad con eventos existentes sin sede asignada.
- **FR-006**: Cuando se asocia una sede al crear un evento (o al cambiar la sede de un evento existente), el sistema MUST verificar que la sede exista y esté marcada como `Disponible`.
- **FR-007**: Cuando un evento tiene una sede con `capacidad` definida y el evento define `cupo_maximo`, el sistema MUST impedir que `cupo_maximo` supere la `capacidad` de la sede.
- **FR-008**: Al editar una sede y establecer o reducir su `capacidad`, el sistema MUST impedir que la nueva capacidad sea menor que el `cupo_maximo` o que el número de inscritos activos de cualquier evento futuro asociado a esa sede.
- **FR-009**: El sistema MUST impedir crear o editar un evento en la misma sede y exactamente la misma fecha y hora que otro evento ya registrado (excluyendo el propio evento en edición).
- **FR-010**: Al crear o editar un evento con sede seleccionada, si el organizador omite el campo texto `lugar`, el sistema MUST autocompletar `lugar` con el nombre de la sede para mantener consistencia visual.
- **FR-011**: El listado de sedes MUST ofrecer filtros por ciudad (búsqueda parcial insensible a mayúsculas/minúsculas), tipo de escenario y disponibilidad, mostrando la cantidad de eventos asociados a cada sede.
- **FR-012**: La ficha de detalle de sede MUST mostrar todos sus atributos y la tabla de eventos asociados con enlace a cada evento.
- **FR-013**: El listado y detalle de eventos MUST mostrar la sede asociada (con enlace a su ficha) cuando exista, y la página de inicio MUST mostrar un indicador resumido del total de sedes disponibles.

### Key Entities *(include if feature involves data)*

- **Sede (Escenario Deportivo)**: Representa un recinto físico donde se celebran eventos deportivos. Atributos clave: nombre (único), tipo de escenario, ciudad, dirección, capacidad máxima opcional, disponibilidad (`Disponible` / `No disponible`), observaciones opcionales y fecha de creación.
- **Evento (ampliación de relación)**: Entidad existente que incorpora una referencia opcional hacia **Sede**, validando disponibilidad, coherencia de `cupo_maximo <= sede.capacidad` y ausencia de conflictos de horario en la misma sede.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Un organizador puede registrar una nueva sede y asociarla a un evento futuro en menos de 1 minuto.
- **SC-002**: El 100% de las validaciones de dominio (nombre duplicado, capacidad inválida, eliminación de sede con eventos, asignación de sede no disponible, cupo superior a capacidad de sede, reducción de capacidad incompatible y conflicto de horario en la misma sede) bloquean la operación antes de persistir y muestran un mensaje explicativo en español.
- **SC-003**: Un organizador puede localizar sedes por ciudad, tipo o disponibilidad desde el listado en menos de 10 segundos.
- **SC-004**: El 100% de las funcionalidades previas (Deportes, Participantes, Eventos e Inscripciones con control de cupo) continúan operando sin regresiones.

## Assumptions

- El modelo de acceso sin autenticación en las vistas web se mantiene consistente con Deportes, Eventos, Participantes e Inscripciones.
- El conflicto de horario en una sede (FR-009) se evalúa por coincidencia exacta de fecha y hora (`evento.fecha`) ya que el modelo actual de `Evento` registra un instante único (`fecha`) y no una hora de finalización; esto mantiene el alcance limpio y determinístico sin alterar la estructura horaria existente.
- Si una sede ya asignada a un evento futuro se marca como `No disponible`, ese evento ya existente puede seguir editando otros campos (como su descripción o cupo) sin exigir cambiar de sede, mientras que ningún evento nuevo ni cambio de sede podrá apuntar a una sede no disponible.
- El campo `lugar` de `Evento` se conserva por compatibilidad con registros existentes y formularios previos, volviéndose opcional cuando se selecciona una sede (autocompletándose con el nombre de la sede si queda vacío).
