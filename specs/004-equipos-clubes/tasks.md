# Tasks: Gestión de Equipos / Clubes

**Input**: Design documents from `/specs/004-equipos-clubes/`  
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/routes-and-services.md`, `quickstart.md`

## Phase 1: Setup & Baseline

- [X] T001 Verificar rama activa `004-equipos-clubes`, `.specify/feature.json` apuntando a `specs/004-equipos-clubes` y entorno limpio antes de editar código
- [X] T002 Ejecutar línea base con `manage.py check`, `manage.py makemigrations --check --dry-run` y `manage.py test eventos` (confirmando las 23 pruebas previas en verde)

---

## Phase 2: Foundational (Modelos, Migración, Repositorios y Admin)

- [X] T003 Crear modelo `Equipo` (`nombre`, `sigla`, `deporte` `PROTECT`, `ciudad`, `entrenador`, `activo`, `descripcion`, `fecha_creacion`, `total_miembros`, `total_inscripciones`) y añadir `Participante.equipo` (`PROTECT`) + `EventoParticipante.equipo` (`PROTECT`) en `eventos/models.py`
- [X] T004 Generar y aplicar migración `eventos/migrations/0005_equipo_y_relaciones.py` (`makemigrations --name equipo_y_relaciones` y `migrate`)
- [X] T005 Implementar `EquipoRepository` (`get_all`, `get_activos`, `get_activos_por_deporte`, `get_by_deporte`, `get_filtrados`, `get_by_id`, `get_by_nombre_ci`, `count_activos`, `create`, `update`, `delete`) y ampliar `ParticipanteRepository` e `InscripcionRepository` con `select_related('equipo')`, `get_by_equipo` y `equipo_id`/`actualizar_equipo` en `eventos/repositories.py`
- [X] T006 Registrar `EquipoAdmin` y añadir `equipo` en `ParticipanteAdmin` y `EventoParticipanteAdmin` en `eventos/admin.py`

**Checkpoint**: Base de datos migrada, Admin configurado y repositorios optimizados sin N+1.

---

## Phase 3: User Story 1 - Administrar equipos/clubes deportivos (Priority: P1)

**Goal**: Permitir crear, listar, ver detalle, editar y eliminar equipos con validaciones de unicidad, normalización de sigla, bloqueo de cambio de deporte con inscripciones de otro deporte y protección referencial en `EquipoService.eliminar()` y `DeporteService.eliminar()`.

**Independent Test**: Crear/editar/eliminar equipos validando duplicados insensibles a mayúsculas, sigla en mayúsculas, bloqueo de borrado de deporte con equipos y bloqueo de borrado de equipo con miembros o inscripciones.

- [X] T007 [US1] Implementar `EquipoService` (CRUD, normalización de `nombre`/`ciudad`/`sigla` en mayúsculas, unicidad CI, bloqueo de cambio de `deporte` si existen inscripciones en otro deporte, protección referencial en `eliminar`) y ampliar `DeporteService.eliminar` contra `EquipoRepository.get_by_deporte` en `eventos/services.py`
- [X] T008 [US1] Implementar `EquipoForm` (con `validate_unique` no-op, limpieza y `sigla` en mayúsculas) en `eventos/forms.py`
- [X] T009 [US1] Implementar vistas `EquipoListView`, `EquipoCreateView`, `EquipoDetailView`, `EquipoUpdateView` y `EquipoDeleteView` (sobrescribiendo `form_valid()`) en `eventos/views.py`
- [X] T010 [US1] Registrar rutas `lista_equipos`, `crear_equipo`, `detalle_equipo`, `editar_equipo` y `eliminar_equipo` en `eventos/urls.py`
- [X] T011 [P] [US1] Crear templates `eventos/templates/eventos/lista_equipos.html`, `eventos/templates/eventos/crear_equipo.html`, `eventos/templates/eventos/detalle_equipo.html` y `eventos/templates/eventos/eliminar_equipo.html`
- [X] T012 [US1] Agregar pruebas unitarias de `EquipoRepositoryTest` y reglas CRUD/protección referencial en `EquipoServiceTest` en `eventos/tests.py`

---

## Phase 4: User Story 2 - Afiliar participantes a equipos/clubes (Priority: P2)

**Goal**: Permitir afiliar participantes a equipos activos desde el formulario de participante y desde las acciones rápidas de miembros en el detalle del equipo, impidiendo afiliaciones a equipos inactivos o reasignaciones rápidas conflictivas.

**Independent Test**: Afiliar participante a equipo activo desde su formulario y desde `detalle_equipo`, verificar rechazo ante equipo inactivo o participante perteneciente a otro equipo, conservar equipo inactivo al editar otros campos del participante y remover miembro.

- [X] T013 [US2] Ampliar `ParticipanteService` (`obtener_por_equipo`, validación de `equipo_id` activo al crear o cambiar de equipo conservando equipo actual en edición) y agregar `agregar_miembro`/`remover_miembro` en `EquipoService` en `eventos/services.py`
- [X] T014 [US2] Ampliar `ParticipanteForm` con campo opcional `equipo` (activos en creación, `Q(activo=True) | Q(pk=instance.equipo_id)` en edición) y crear `EquipoMiembroForm` en `eventos/forms.py`
- [X] T015 [US2] Actualizar `ParticipanteCreateView` y `ParticipanteUpdateView` para pasar `equipo_id`/`actualizar_equipo`, actualizar `EquipoDetailView` con `miembros`/`form_miembro`/`inscripciones`, e implementar `@require_POST equipo_agregar_miembro` y `equipo_remover_miembro` en `eventos/views.py`
- [X] T016 [US2] Registrar rutas `agregar_miembro_equipo` y `remover_miembro_equipo` en `eventos/urls.py`
- [X] T017 [P] [US2] Actualizar `eventos/templates/eventos/crear_participante.html` con el selector de equipo y completar en `eventos/templates/eventos/detalle_equipo.html` el formulario rápido de miembros y tabla con botón Remover
- [X] T018 [US2] Agregar pruebas de afiliación, conservación de equipo inactivo, `agregar_miembro` y `remover_miembro` en `EquipoServiceTest` en `eventos/tests.py`

---

## Phase 5: User Story 3 - Representar equipos/clubes en inscripciones de eventos (Priority: P3)

**Goal**: Permitir asignar opcionalmente un equipo activo del mismo deporte en inscripciones (formulario completo y rápido desde evento), conservando 100% compatibilidad con inscripciones individuales sin equipo.

**Independent Test**: Inscribir participante seleccionando equipo compatible de deporte activo, rechazar equipo de otro deporte o equipo inactivo en nueva inscripción/cambio/reactivación, y permitir editar observaciones de una inscripción cuyo equipo pasó a inactivo.

- [X] T019 [US3] Ampliar `InscripcionService` (`obtener_por_equipo`, `_validar_equipo_inscripcion` en `crear` y `actualizar` validando existencia, `equipo.deporte_id == evento.deporte_id` y equipo activo al asignar/cambiar/reactivar) en `eventos/services.py`
- [X] T020 [US3] Ampliar `InscripcionForm` (campo opcional `equipo` filtrado en edición por deporte) e `InscripcionRapidaForm(evento_id=None, deporte_id=None)` (equipos activos del deporte del evento) en `eventos/forms.py`
- [X] T021 [US3] Actualizar `EventoDetailView`, `evento_inscribir_participante`, `InscripcionCreateView` e `InscripcionUpdateView` para pasar `deporte_id` y persistir `equipo_id`/`actualizar_equipo` en `eventos/views.py`
- [X] T022 [P] [US3] Actualizar `eventos/templates/eventos/crear_inscripcion.html` y `eventos/templates/eventos/detalle_evento.html` (selector de equipo en inscripción rápida y columna Equipo en la tabla de inscripciones)
- [X] T023 [US3] Agregar pruebas de representación por equipo en inscripciones (mismo deporte, rechazo por otro deporte, rechazo por equipo inactivo y conservación sin cambio) en `EquipoServiceTest` en `eventos/tests.py`

---

## Phase 6: User Story 4 - Consultar, filtrar y navegar equipos desde menú, dashboard y fichas relacionadas (Priority: P4)

**Goal**: Ofrecer navegación desde el menú principal, tarjeta resumen en inicio, listado filtrable por deporte/ciudad/estado y visualización de equipo en todas las vistas relacionadas.

**Independent Test**: Filtrar equipos por deporte, ciudad y estado activo en `lista_equipos`, validar tarjeta `Equipos Activos` en `home`, y verificar visibilidad del equipo en listas y detalles de participantes, inscripciones y categorías.

- [X] T024 [US4] Actualizar vista `home` añadiendo `total_equipos_activos` mediante `EquipoService.contar_activos()` en `eventos/views.py`
- [X] T025 [P] [US4] Agregar menú desplegable "Equipos" (`Listar`, `Crear`) en `eventos/templates/eventos/base.html` y tarjeta "Equipos Activos" en `eventos/templates/eventos/home.html`
- [X] T026 [P] [US4] Actualizar `eventos/templates/eventos/lista_participantes.html`, `eventos/templates/eventos/detalle_participante.html`, `eventos/templates/eventos/lista_inscripciones.html`, `eventos/templates/eventos/detalle_inscripcion.html` y `eventos/templates/eventos/detalle_categoria.html` mostrando el equipo asociado
- [X] T027 [US4] Implementar `EquipoViewsTest` verificando CRUD completo, filtros GET (`deporte`, `ciudad`, `activo`), dashboard `home`, acciones de miembros, inscripción con equipo, protección de `EquipoDeleteView.form_valid()` y visibilidad en todas las vistas relacionadas en `eventos/tests.py`

---

## Phase 7: Polish, Consistencia y Puertas de Calidad (Final)

- [X] T028 Verificar que no existan importaciones ni lógica de negocio fuera de `eventos/services.py` (cumplimiento estricto N-Capas)
- [X] T029 Ejecutar `PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py check` y `makemigrations --check --dry-run`
- [X] T030 Ejecutar suite completa `PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py test eventos --verbosity=2` (todas las pruebas existentes + nuevas en verde)
- [X] T031 Verificar compilación Python (`py_compile`), parsing AST y longitud máxima de línea `<= 127` caracteres en `eventos/`
- [X] T032 Actualizar estado de tareas `[X]` en `specs/004-equipos-clubes/tasks.md` y revisar `git status -s` antes de confirmar cambios
