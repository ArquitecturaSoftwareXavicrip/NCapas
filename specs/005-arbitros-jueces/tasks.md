# Tasks: Gestión de Árbitros / Jueces

**Input**: Design documents from `/specs/005-arbitros-jueces/`  
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/routes-and-services.md`, `quickstart.md`

## Phase 1: Setup & Baseline

- [X] T001 Verificar rama activa `005-arbitros-jueces`, `.specify/feature.json` apuntando a `specs/005-arbitros-jueces` y estado limpio antes de editar código
- [X] T002 Ejecutar línea base con `manage.py check`, `manage.py makemigrations --check --dry-run` y `manage.py test eventos` (confirmando las 27 pruebas previas en verde)

---

## Phase 2: Foundational (Modelos, Migración, Repositorios y Admin)

- [X] T003 Crear modelos `Arbitro` (`nombre`, `apellido`, `email`, `telefono`, `licencia`, `nivel`, `deporte` `PROTECT`, `disponible`, `observaciones`, `fecha_creacion`, `nombre_completo`, `total_asignaciones`) y `EventoArbitro` (`evento` `CASCADE`, `arbitro` `PROTECT`, `rol`, `observaciones`, `fecha_asignacion`, `unique_together`) en `eventos/models.py`
- [X] T004 Generar y aplicar migración `eventos/migrations/0006_arbitro_y_asignacion_evento.py` (`makemigrations --name arbitro_y_asignacion_evento` y `migrate`)
- [X] T005 Implementar `ArbitroRepository` (`get_all`, `get_disponibles`, `get_disponibles_por_deporte`, `get_by_deporte`, `get_filtrados`, `get_by_id`, `get_by_email_ci`, `get_by_licencia_ci`, `count_disponibles`, `create`, `update`, `delete`) y `AsignacionArbitroRepository` (`get_by_id`, `get_by_evento`, `get_by_arbitro`, `get_by_evento_y_arbitro`, `existe_principal_en_evento`, `existe_conflicto_horario`, `create`, `delete`) en `eventos/repositories.py`
- [X] T006 Registrar `ArbitroAdmin` y `EventoArbitroAdmin` en `eventos/admin.py`

**Checkpoint**: Base de datos migrada, Admin configurado y repositorios optimizados sin N+1.

---

## Phase 3: User Story 1 - Administrar árbitros y jueces deportivos (Priority: P1)

**Goal**: Permitir crear, listar, ver detalle, editar y eliminar árbitros con unicidad insensible a mayúsculas de email y licencia, normalización de textos, bloqueo de cambio de deporte con asignaciones de otro deporte y protección referencial en `ArbitroService.eliminar()` y `DeporteService.eliminar()`.

**Independent Test**: Crear/editar/eliminar árbitros validando email/licencia únicos CI, licencia en mayúsculas, bloqueo de borrado de deporte con árbitros y bloqueo de borrado de árbitro con asignaciones.

- [X] T007 [US1] Implementar `ArbitroService` (CRUD, normalización de `email` minúsculas y `licencia` mayúsculas, unicidad CI, bloqueo de cambio de deporte con asignaciones de otro deporte, protección referencial en `eliminar`) y ampliar `DeporteService.eliminar` contra `ArbitroRepository.get_by_deporte` en `eventos/services.py`
- [X] T008 [US1] Implementar `ArbitroForm` (con `validate_unique` no-op, limpieza y normalización de email/licencia) en `eventos/forms.py`
- [X] T009 [US1] Implementar vistas `ArbitroListView`, `ArbitroCreateView`, `ArbitroDetailView`, `ArbitroUpdateView` y `ArbitroDeleteView` (sobrescribiendo `form_valid()`) en `eventos/views.py`
- [X] T010 [US1] Registrar rutas `lista_arbitros`, `crear_arbitro`, `detalle_arbitro`, `editar_arbitro` y `eliminar_arbitro` en `eventos/urls.py`
- [X] T011 [P] [US1] Crear templates `eventos/templates/eventos/lista_arbitros.html`, `eventos/templates/eventos/crear_arbitro.html`, `eventos/templates/eventos/detalle_arbitro.html` y `eventos/templates/eventos/eliminar_arbitro.html`
- [X] T012 [US1] Agregar pruebas unitarias de `ArbitroRepositoryTest` y reglas CRUD/protección referencial en `ArbitroServiceTest` en `eventos/tests.py`

---

## Phase 4: User Story 2 - Asignar y remover árbitros/jueces en eventos vigentes (Priority: P2)

**Goal**: Permitir designar y remover árbitros con rol y observaciones directamente desde la ficha del evento vigente y visualizarlos en el detalle del evento y del árbitro.

**Independent Test**: Asignar árbitros con rol `PRINCIPAL` y `ASISTENTE` en evento vigente desde el detalle de evento, verificar visibilidad en evento y árbitro, y remover la asignación sin eliminar al árbitro.

- [X] T013 [US2] Implementar `AsignacionArbitroService` (`obtener_por_evento`, `obtener_por_arbitro`, `obtener_por_id`, `asignar`, `remover`) en `eventos/services.py`
- [X] T014 [US2] Implementar `AsignacionArbitroForm(deporte_id=None)` en `eventos/forms.py`
- [X] T015 [US2] Actualizar `EventoDetailView` con `asignaciones_arbitros` y `form_asignacion_arbitro`, e implementar `@require_POST evento_asignar_arbitro` y `@require_POST evento_remover_arbitro` en `eventos/views.py`
- [X] T016 [US2] Registrar rutas `asignar_arbitro_evento` y `remover_arbitro_evento` en `eventos/urls.py`
- [X] T017 [P] [US2] Actualizar `eventos/templates/eventos/detalle_evento.html` añadiendo la sección **Cuerpo Arbitral** con formulario rápido de asignación y tabla con botón Remover
- [X] T018 [US2] Agregar pruebas de asignación y remoción en evento en `AsignacionArbitroRepository` y `ArbitroServiceTest` en `eventos/tests.py`

---

## Phase 5: User Story 3 - Garantizar coherencia deportiva, disponibilidad y ausencia de conflictos arbitrales (Priority: P3)

**Goal**: Garantizar todas las invariantes de asignación arbitral en `AsignacionArbitroService`.

**Independent Test**: Verificar rechazo al asignar árbitro no disponible, de otro deporte, duplicado en mismo evento, segundo `Árbitro Principal`, con conflicto horario en misma fecha/hora, con correo coincidente a participante inscrito activamente en el evento, y al asignar/remover en eventos pasados.

- [X] T019 [US3] Reforzar en `AsignacionArbitroService.asignar` y `remover` las validaciones de evento vigente, disponibilidad, deporte coincidente, unicidad en el evento, único `ROL_PRINCIPAL`, conflicto horario exacto y conflicto por email contra inscripciones activas del evento en `eventos/services.py`
- [X] T020 [US3] Agregar pruebas unitarias exhaustivas para las 7 reglas de conflicto y eventos pasados en `ArbitroServiceTest` en `eventos/tests.py`

---

## Phase 6: User Story 4 - Consultar, filtrar y navegar árbitros desde el menú, inicio y ficha del evento (Priority: P4)

**Goal**: Facilitar consulta filtrable por deporte/nivel/disponibilidad, contador en dashboard de inicio y navegación desde el menú principal.

**Independent Test**: Filtrar árbitros en `lista_arbitros` por deporte, nivel y disponibilidad, verificar tarjeta `Árbitros Disponibles` en `home` y flujo HTTP completo en vistas.

- [X] T021 [US4] Actualizar vista `home` añadiendo `total_arbitros_disponibles` mediante `ArbitroService.contar_disponibles()` en `eventos/views.py`
- [X] T022 [P] [US4] Agregar menú desplegable "Árbitros" (`Listar`, `Crear`) en `eventos/templates/eventos/base.html` y tarjeta "Árbitros Disponibles" en `eventos/templates/eventos/home.html`
- [X] T023 [US4] Implementar `ArbitroViewsTest` verificando CRUD completo, filtros GET (`deporte`, `nivel`, `disponible`), dashboard `home`, asignación/remoción de cuerpo arbitral en `detalle_evento`, visibilidad en `detalle_arbitro`, rechazo de conflictos y protección de `ArbitroDeleteView.form_valid()` en `eventos/tests.py`

---

## Phase 7: Polish, Consistencia y Puertas de Calidad (Final)

- [X] T024 Revisar que `ArbitroDetailView`, `EventoDetailView` y demás vistas llamen únicamente a la capa `Service` (cero acceso directo a `Repository` desde vistas)
- [X] T025 Ejecutar `PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py check`
- [X] T026 Ejecutar `PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py makemigrations --check --dry-run`
- [X] T027 Ejecutar suite completa `PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py test eventos --verbosity=2` (27 previas + nuevas pruebas en verde)
- [X] T028 Verificar compilación Python (`py_compile`), AST, ausencia de importaciones sin uso y longitud máxima de línea `<= 127` caracteres en `eventos/`
- [X] T029 Verificar retrocompatibilidad manual/lógica de eventos sin árbitros asignados y mensajes en español
- [X] T030 Marcar `T001`–`T030` como `[X]` en `specs/005-arbitros-jueces/tasks.md` y revisar `git status -s` antes de confirmar cambios
