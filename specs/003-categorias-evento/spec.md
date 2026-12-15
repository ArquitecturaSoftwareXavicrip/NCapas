# Feature Specification: Gestión de Categorías por Evento

**Feature Branch**: `003-categorias-evento`

**Created**: 2026-12-15

**Status**: Draft

**Input**: User description: "Categorías por evento"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Administrar categorías dentro de eventos vigentes (Priority: P1)

Un organizador necesita crear, consultar, editar y eliminar categorías dentro de un evento deportivo futuro (por ejemplo "Sub-18 Masculino", "Élite Femenino" o "Máster 40+ Mixto"), indicando nombre, género, rango de edad opcional, cupo máximo opcional y descripción, para organizar las divisiones competitivas de cada evento.

**Why this priority**: Permite estructurar las divisiones competitivas de un evento antes de asignar inscripciones o controlar cupos segmentados.

**Independent Test**: Se puede probar creando categorías en un evento futuro, validando unicidad de nombre por evento (insensible a mayúsculas), validando rangos de edad, bloqueando cambios en eventos pasados, y comprobando que una categoría sin inscripciones puede eliminarse mientras que una con inscripciones se bloquea.

**Acceptance Scenarios**:

1. **Given** un evento deportivo futuro, **When** el organizador crea una categoría con nombre único dentro de ese evento, género (`Mixto`, `Masculino` o `Femenino`), rango de edad válido y cupo opcional, **Then** el sistema registra la categoría y la muestra tanto en el detalle del evento como en el listado general de categorías.
2. **Given** un evento que ya tiene una categoría llamada "Sub-18", **When** el organizador intenta crear otra categoría "sub-18" en el mismo evento, **Then** el sistema rechaza la operación indicando que ya existe esa categoría en el evento (aunque permite usar el nombre "Sub-18" en un evento diferente).
3. **Given** una categoría con edad mínima 25 y edad máxima 18, **When** el organizador intenta guardarla, **Then** el sistema rechaza la operación indicando que la edad máxima no puede ser menor que la edad mínima.
4. **Given** un evento cuya fecha ya transcurrió, **When** el organizador intenta crear, editar o eliminar una categoría de ese evento, **Then** el sistema bloquea la operación para preservar el historial del evento realizado.
5. **Given** una categoría que posee inscripciones asociadas, **When** el organizador intenta eliminarla, **Then** el sistema impide la eliminación informando que existen inscripciones registradas en dicha categoría.

---

### User Story 2 - Controlar coherencia de cupos entre categorías y evento (Priority: P2)

Un organizador necesita que los cupos máximos configurados en las categorías de un evento sean coherentes tanto con el cupo máximo global del evento como con los participantes ya inscritos en cada categoría.

**Why this priority**: Evita prometer más cupos sumados entre categorías que la capacidad total del evento o reducir una categoría por debajo de sus inscritos actuales.

**Independent Test**: Se puede probar configurando un evento con cupo máximo 10, creando una categoría con cupo 6, intentando crear una segunda categoría con cupo 6 (suma 12 > 10, debe rechazarse), creando una con cupo 4 (éxito), e intentando reducir el cupo de una categoría por debajo de sus inscritos activos (debe rechazarse).

**Acceptance Scenarios**:

1. **Given** un evento futuro con cupo máximo de 20 y una categoría con cupo máximo de 12, **When** el organizador intenta crear una segunda categoría en el mismo evento con cupo máximo de 10 (suma 22 > 20), **Then** el sistema rechaza la operación indicando que la suma de cupos de las categorías supera el cupo máximo del evento.
2. **Given** una categoría con 3 inscripciones activas, **When** el organizador intenta editar la categoría para fijar un cupo máximo de 2, **Then** el sistema rechaza el cambio indicando que el cupo de la categoría no puede ser menor que sus inscritos activos actuales.
3. **Given** un evento futuro cuyas categorías suman un cupo máximo total de 15, **When** el organizador intenta editar el evento para reducir su cupo máximo global a 10, **Then** el sistema rechaza el cambio indicando que el cupo del evento no puede ser menor que la suma de cupos de sus categorías.

---

### User Story 3 - Inscribir participantes en una categoría y controlar su aforo (Priority: P3)

Un organizador necesita asignar opcionalmente una categoría del evento al registrar o editar una inscripción, asegurando que la categoría pertenezca al mismo evento y que no se exceda el cupo máximo de esa categoría.

**Why this priority**: Conecta directamente las categorías con el flujo de inscripciones ya construido, dando valor real al control segmentado de participantes.

**Independent Test**: Se puede probar inscribiendo participantes en una categoría con cupo 2 desde el detalle del evento y desde el formulario general, verificando que el tercer intento en esa categoría se rechaza por cupo lleno aunque el evento tenga otros cupos libres, y que intentar asignar una categoría de otro evento se rechaza.

**Acceptance Scenarios**:

1. **Given** un evento futuro con categorías configuradas y un participante, **When** el organizador inscribe al participante seleccionando una categoría con cupo disponible, **Then** la inscripción queda vinculada a esa categoría y se visualiza en el detalle del evento, detalle de la categoría, listado de inscripciones y detalle del participante.
2. **Given** una categoría con cupo máximo de 2 que ya tiene 2 inscripciones activas, **When** el organizador intenta inscribir un tercer participante en esa categoría (o reactivar una inscripción cancelada de esa categoría), **Then** el sistema rechaza la operación indicando que la categoría no tiene cupos disponibles.
3. **Given** un evento A y una categoría que pertenece a un evento B, **When** alguien intenta asociar la categoría del evento B en una inscripción del evento A, **Then** el sistema rechaza la operación indicando que la categoría no pertenece al evento seleccionado.
4. **Given** un evento sin categorías creadas (o cuando el organizador no selecciona categoría), **When** se inscribe un participante sin categoría, **Then** el sistema permite completar la inscripción normalmente manteniendo retrocompatibilidad total.

---

### User Story 4 - Consultar, filtrar y navegar categorías desde el menú y desde el evento (Priority: P4)

Un organizador necesita acceder desde la navegación principal a un listado centralizado de categorías filtrable por evento y género, ver el detalle de cada categoría con sus participantes inscritos, y crear categorías directamente desde la ficha del evento con el evento preseleccionado.

**Why this priority**: Agiliza la administración diaria cuando existen múltiples eventos y divisiones competitivas.

**Independent Test**: Se puede probar creando categorías en dos eventos con distintos géneros, filtrando en "Categorías → Listar" por evento y género, abriendo la ficha de una categoría para ver sus inscritos y usando el acceso directo "+ Agregar Categoría" desde el detalle de un evento.

**Acceptance Scenarios**:

1. **Given** categorías registradas en diferentes eventos y géneros, **When** el organizador accede a "Categorías → Listar" y filtra por evento y/o género, **Then** visualiza únicamente las categorías coincidentes junto con su evento, género, rango de edad e inscritos/cupo.
2. **Given** un evento futuro abierto en su vista de detalle, **When** el organizador hace clic en "Agregar Categoría", **Then** el formulario de creación se abre con ese evento preseleccionado.
3. **Given** una categoría con participantes inscritos, **When** el organizador consulta el detalle de la categoría, **Then** visualiza los datos de la categoría y la tabla de inscripciones pertenecientes a ella.

---

### Edge Cases

- ¿Qué ocurre si el organizador ingresa `edad_minima = 0` o negativa, o `cupo_maximo = 0` o negativo? El sistema debe exigir valores enteros positivos (`>= 1`) cuando se proporcionen (o permitir dejarlos vacíos).
- ¿Qué ocurre si se envía un nombre de categoría compuesto solo por espacios en blanco? Debe rechazarse como campo obligatorio vacío.
- ¿Qué ocurre si se cancela o desinscribe a un participante de una categoría con cupo lleno? El cupo de esa categoría se libera inmediatamente (las inscripciones en estado `Cancelada` no ocupan cupo de categoría ni de evento).
- ¿Qué ocurre si al editar una inscripción existente se cambia de Categoría A a Categoría B? El sistema debe validar que Categoría B pertenezca al mismo evento y tenga cupo disponible antes de aplicar el cambio.
- ¿Qué ocurre con los eventos e inscripciones creados antes de esta funcionalidad? Continúan funcionando sin requerir categorías (`categoria` vacía es válida).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST permitir crear, listar, ver detalle, editar y eliminar categorías asociadas a eventos deportivos, accesibles desde el menú principal ("Categorías") y desde la ficha de cada evento.
- **FR-002**: Cada categoría de evento MUST registrar: evento asociado (obligatorio), nombre (obligatorio y único por evento sin distinguir mayúsculas/minúsculas), género (`Mixto`, `Masculino` o `Femenino`, por defecto `Mixto`), edad mínima opcional (`>= 1`), edad máxima opcional (`>= 1`), cupo máximo opcional (`>= 1`), descripción opcional y fecha de creación.
- **FR-003**: El sistema MUST validar que, si se ingresan ambas edades, `edad_maxima >= edad_minima`, normalizar textos con eliminación de espacios extremos y rechazar nombres duplicados dentro del mismo evento.
- **FR-004**: El sistema MUST impedir crear, editar o eliminar categorías pertenecientes a eventos cuya fecha ya transcurrió.
- **FR-005**: El sistema MUST impedir eliminar una categoría que tenga inscripciones asociadas.
- **FR-006**: Cuando el evento padre define un `cupo_maximo`, el sistema MUST impedir crear o actualizar una categoría si la suma de `cupo_maximo` de las categorías del evento supera `evento.cupo_maximo`.
- **FR-007**: Al editar una categoría y establecer o reducir su `cupo_maximo`, el sistema MUST impedir que sea menor que el número actual de inscripciones activas (`Pendiente` + `Confirmada`) en esa categoría.
- **FR-008**: Al editar un evento y establecer o reducir su `cupo_maximo`, el sistema MUST impedir que sea menor que la suma de `cupo_maximo` de las categorías del evento que tengan cupo definido.
- **FR-009**: El sistema MUST permitir asociar opcionalmente una categoría a cada inscripción al crearla o editarla (tanto desde el formulario rápido del evento como desde el formulario general de inscripciones).
- **FR-010**: Cuando una inscripción especifica categoría, el sistema MUST validar que la categoría exista y pertenezca al mismo evento de la inscripción.
- **FR-011**: Cuando una inscripción se crea, reactiva desde `Cancelada` o cambia hacia una categoría con `cupo_maximo` definido en estado activo (`Pendiente` o `Confirmada`), el sistema MUST impedir la operación si la categoría ya alcanzó su cupo máximo.
- **FR-012**: El listado centralizado de categorías MUST soportar filtros por evento y género, mostrando inscritos activos frente a cupo.
- **FR-013**: La ficha de detalle del evento MUST mostrar sus categorías con acceso directo para agregar una nueva categoría preseleccionando el evento, y la ficha de detalle de categoría MUST mostrar las inscripciones asociadas.
- **FR-014**: Las vistas de inscripciones (listado, detalle de evento, detalle de inscripción y detalle de participante) MUST mostrar la categoría asignada cuando exista.

### Key Entities *(include if feature involves data)*

- **Categoría de Evento**: Representa una división competitiva perteneciente a un Evento deportivo. Atributos clave: evento, nombre (único por evento), género, edad mínima opcional, edad máxima opcional, cupo máximo opcional, descripción opcional y fecha de creación.
- **Inscripción (ampliación de relación)**: Entidad existente que incorpora una referencia opcional hacia **Categoría de Evento**, validando pertenencia al mismo evento y disponibilidad de cupo por categoría.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Un organizador puede crear categorías para un evento vigente e inscribir participantes en ellas en menos de 1 minuto.
- **SC-002**: El 100% de las validaciones de dominio (nombre duplicado en mismo evento, rango de edad invertido, suma de cupos > cupo del evento, reducción de cupo por debajo de inscritos, categoría de otro evento, cupo de categoría lleno, mutaciones en eventos pasados y borrado con inscripciones) bloquean la operación antes de persistir con mensaje claro en español.
- **SC-003**: Un organizador puede filtrar categorías por evento y género desde el listado centralizado en menos de 10 segundos.
- **SC-004**: El 100% de las funcionalidades existentes (Deportes, Sedes, Participantes, Eventos e Inscripciones) mantienen su comportamiento sin regresiones.

## Assumptions

- Las categorías pertenecen a un evento específico (modelo "Categorías por evento"), permitiendo que distintos eventos definan nombres iguales como "Sub-18" o "Élite" con cupos o rangos propios.
- La asignación de categoría en una inscripción es opcional para mantener compatibilidad con eventos sin categorías configuradas y con datos/pruebas existentes.
- Al crear una inscripción en el formulario rápido dentro de un evento que tiene categorías, el selector ofrece únicamente las categorías de ese evento; en el formulario general se validará la correspondencia evento-categoría en la capa de servicio.
- Las inscripciones en estado `Cancelada` no ocupan cupo de la categoría ni del evento.
