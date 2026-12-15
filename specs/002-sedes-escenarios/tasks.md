---
description: "Task list for feature 002-sedes-escenarios (Gestión de Sedes y Escenarios Deportivos)"
---

# Tasks: Gestión de Sedes y Escenarios Deportivos

**Input**: Design documents from `/specs/002-sedes-escenarios/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/routes-and-services.md`, `quickstart.md`

**Tests**: Automated tests across Repository, Service, and View layers in `eventos/tests.py` are MANDATORY per Constitution Principle IV.

**Organization**: Tasks are grouped by user story (P1 → P4) following the 9-step N-Layer order from `GuiaEstudiante.md`.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: User story label (`[US1]`, `[US2]`, `[US3]`, `[US4]`) — used only in User Story phases
- Every task includes exact file paths

## Path Conventions

- **Django N-Layer Monolith (`eventos/`)**:
  - Data Access Layer: `eventos/models.py`, `eventos/migrations/`, `eventos/repositories.py`
  - Business Logic Layer: `eventos/services.py`
  - Presentation Layer: `eventos/forms.py`, `eventos/views.py`, `eventos/urls.py`, `eventos/templates/eventos/`
  - Admin & Tests: `eventos/admin.py`, `eventos/tests.py`

---

## Phase 1: Setup (Shared Verification Baseline)

**Purpose**: Verify branch state and baseline checks before modifying code

- [X] T001 Verify active branch `002-sedes-escenarios` and run baseline `manage.py check` and `manage.py test eventos` (13 existing tests) against `eventos_deportivos/settings.py`
- [X] T002 Verify clean migration state (`manage.py makemigrations --check --dry-run`) in `eventos/migrations/`

---

## Phase 2: Foundational (Data Access Layer & Admin Prerequisites)

**Purpose**: Core `Sede` model, `Evento.sede` relation, migration, repositories, and admin registration blocking all user stories

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T003 Create model `Sede` (`Sede.nombre`, `Sede.tipo`, `Sede.ciudad`, `Sede.direccion`, `Sede.capacidad`, `Sede.disponible`, `Sede.observaciones`, `Sede.fecha_creacion` per `data-model.md`, plus `total_eventos` helper avoiding N+1) and add `Evento.sede` (`ForeignKey(Sede, on_delete=PROTECT, null=True, blank=True)` per `data-model.md`) in `eventos/models.py`
- [X] T004 Generate and apply Django migration (`eventos/migrations/0003_sede_y_relacion_evento.py`) using `makemigrations --name sede_y_relacion_evento` and `migrate`
- [X] T005 Implement `SedeRepository` (all query, filter, case-insensitive lookup, count, and CRUD methods per `contracts/routes-and-services.md`) and extend `EventoRepository` (`select_related('deporte', 'sede')`, `get_by_sede`, `get_futuros_by_sede`, `existe_conflicto_sede_fecha`, `sede_id` in `create`/`update`) in `eventos/repositories.py`
- [X] T006 [P] Register `SedeAdmin` and add `sede` to `EventoAdmin` (`list_display` and `list_filter`) in `eventos/admin.py`

**Checkpoint**: Data Access Layer, migration, and Django Admin are ready

---

## Phase 3: User Story 1 - Administrar el catálogo de sedes y escenarios deportivos (Priority: P1) 🎯 MVP

**Goal**: Full CRUD for Sedes with case-insensitive unique name validation, positive capacity validation, safe Django 4.2 deletion blocking sedes with associated events, and navbar entry.

**Independent Test**: Create a sede, verify it in list and detail views, edit its fields, confirm duplicate name (case-insensitive) and capacity `<= 0` are rejected, confirm deletion succeeds without events and is blocked when events exist.

### Implementation for User Story 1

- [X] T007 [US1] Implement `SedeService` core CRUD (`obtener_todas`, `obtener_disponibles`, `obtener_por_id`, `crear`, `actualizar`, `eliminar` validating `Sede.nombre` case-insensitive uniqueness, required `Sede.ciudad`/`Sede.direccion`, `Sede.tipo`, `Sede.capacidad >= 1`, and blocking delete if events exist per `data-model.md`) in `eventos/services.py`
- [X] T008 [US1] Create `SedeForm` (`ModelForm` with Bootstrap 5.3 widgets, no-op `validate_unique()` override delegating uniqueness to `SedeService`, and format `clean_*` validations) in `eventos/forms.py`
- [X] T009 [US1] Implement `SedeListView`, `SedeCreateView`, `SedeDetailView`, `SedeUpdateView`, and `SedeDeleteView` (invoking `SedeService.eliminar()` inside `form_valid()` per Constitution Principle II) in `eventos/views.py`
- [X] T010 [US1] Register URL routes `lista_sedes`, `crear_sede`, `detalle_sede`, `editar_sede`, and `eliminar_sede` in `eventos/urls.py`
- [X] T011 [P] [US1] Create sede CRUD templates `eventos/templates/eventos/lista_sedes.html`, `eventos/templates/eventos/crear_sede.html`, `eventos/templates/eventos/detalle_sede.html`, and `eventos/templates/eventos/eliminar_sede.html`
- [X] T012 [P] [US1] Add "Sedes" dropdown menu (`Listar`, `Crear`) to navbar in `eventos/templates/eventos/base.html`

### Tests for User Story 1

- [X] T013 [US1] Add Repository, Service, and View tests for US1 (CRUD, case-insensitive duplicate name rejection, blank required fields rejection, `capacidad <= 0` rejection, `SedeDeleteView.form_valid()` blocking delete when events exist and succeeding without events) in `eventos/tests.py`

**Checkpoint**: User Story 1 (MVP) is complete and independently verifiable

---

## Phase 4: User Story 2 - Asociar sedes a eventos deportivos y validar coherencia de aforo (Priority: P2)

**Goal**: Optional `Evento.sede` selection in event creation/editing, availability check on assignment, bidirectional capacity coherence (`cupo_maximo <= sede.capacidad` and sede capacity reduction guard), and `lugar` auto-completion.

**Independent Test**: Assign an available sede (capacity 100) to a future event with `cupo_maximo = 80` and empty `lugar` (succeeds and autocompletes `lugar`), verify `cupo_maximo = 120` fails, verify assigning an inactive sede fails, and verify reducing sede capacity to 50 fails while the event exists.

### Implementation for User Story 2

- [X] T014 [US2] Extend `EventoService.crear` and `EventoService.actualizar` to validate `Evento.sede` (per `data-model.md`) existence, `Sede.disponible` (on create or sede change), `cupo_maximo <= sede.capacidad`, and `lugar` auto-completion, and add future-event capacity guard in `SedeService.actualizar` inside `eventos/services.py`
- [X] T015 [US2] Update `EventoForm` to add optional `sede` field (available sedes on create; available sedes plus `instance.sede` on edit), make `lugar` optional when `sede` is selected, and validate in `clean()` that at least `lugar` or `sede` is provided in `eventos/forms.py`
- [X] T016 [US2] Update `EventoCreateView` and `EventoUpdateView` to forward `sede_id` (`actualizar_sede=True` on update) to `EventoService` in `eventos/views.py`
- [X] T017 [P] [US2] Add `sede` selector and optional-lugar hint to event form in `eventos/templates/eventos/crear_evento.html`
- [X] T018 [P] [US2] Display associated `Sede` with link to `detalle_sede` in `eventos/templates/eventos/lista_eventos.html` and `eventos/templates/eventos/detalle_evento.html`

### Tests for User Story 2

- [X] T019 [US2] Add Service and View tests for US2 (assigning available sede, `lugar` autocompletion, rejecting inactive sede on new/changed assignment, allowing edits to existing event on later-inactivated sede, rejecting `cupo_maximo > sede.capacidad`, rejecting sede capacity reduction below future event `cupo_maximo` or `inscritos_activos`, and preserving backward compatibility for events without sede) in `eventos/tests.py`

**Checkpoint**: User Stories 1 and 2 work independently and together

---

## Phase 5: User Story 3 - Prevenir conflictos de programación en la misma sede (Priority: P3)

**Goal**: Prevent double-booking two distinct events at the same sede and exact date/time, while displaying the sede's event schedule on its detail page.

**Independent Test**: Schedule an event at a sede for a future datetime, verify creating or moving a second event to the same sede and datetime fails, verify editing the first event without changing sede/datetime succeeds, and confirm scheduled events render in `detalle_sede.html`.

### Implementation for User Story 3

- [X] T020 [US3] Implement `EventoService.obtener_por_sede` and enforce same-sede/same-datetime conflict validation (`EventoRepository.existe_conflicto_sede_fecha` excluding self on update) inside `EventoService.crear` and `EventoService.actualizar` in `eventos/services.py`
- [X] T021 [US3] Update `SedeDetailView.get_context_data` to supply `eventos` via `EventoService.obtener_por_sede(self.object.id)` in `eventos/views.py`
- [X] T022 [US3] Render the scheduled events table (with links to each event and sport/date/cupo info) in `eventos/templates/eventos/detalle_sede.html`

### Tests for User Story 3

- [X] T023 [US3] Add Repository, Service, and View tests for US3 (blocking double-booking same sede + exact datetime on create/update, allowing self-edit without false conflict, allowing same datetime on different sedes, and verifying schedule table in `detalle_sede`) in `eventos/tests.py`

**Checkpoint**: User Stories 1, 2, and 3 are complete and verified

---

## Phase 6: User Story 4 - Consultar, filtrar sedes y visualizar métricas en el inicio (Priority: P4)

**Goal**: Filter sedes by city, scenario type, and availability from `/sedes/`, and display the total available sedes metric card on the home page.

**Independent Test**: Create sedes across multiple cities, types, and availability states, apply GET filters on `/sedes/`, and verify `total_sedes_disponibles` card on `/`.

### Implementation for User Story 4

- [X] T024 [US4] Implement `SedeService.obtener_filtradas` and `SedeService.contar_disponibles` in `eventos/services.py`
- [X] T025 [US4] Wire GET query filters (`ciudad`, `tipo`, `disponible`) and filter context in `SedeListView`, and add `total_sedes_disponibles` to `home` in `eventos/views.py`
- [X] T026 [P] [US4] Add filter bar (`ciudad`, `tipo`, `disponible`) and event count column to `eventos/templates/eventos/lista_sedes.html`
- [X] T027 [P] [US4] Add "Sedes Disponibles" summary card linking to `eventos:lista_sedes` in `eventos/templates/eventos/home.html`

### Tests for User Story 4

- [X] T028 [US4] Add Service and View tests for US4 (filtering sedes by partial city case-insensitive, type, availability `1`/`0`, combined filters, and home dashboard `total_sedes_disponibles` excluding inactive sedes) in `eventos/tests.py`

**Checkpoint**: All four user stories (P1–P4) are complete and independently verified

---

## Phase 7: Polish & Cross-Cutting Verification

**Purpose**: Regression verification and full Constitution Principle IV quality gates

- [X] T029 Verify all existing tests (Deportes, Participantes, Eventos, Inscripciones) continue passing alongside all new Sede tests in `eventos/tests.py`
- [X] T030 Run full quality gates (`manage.py check`, `manage.py makemigrations --check --dry-run`, `manage.py test eventos --verbosity=2`, and Python `py_compile`/AST/line-length `<= 127` check) and validate `specs/002-sedes-escenarios/quickstart.md` scenarios

---

## Dependencies & Execution Order

- **Phase 1 (Setup)** → **Phase 2 (Foundational)** → **Phases 3–6 (US1 → US2 → US3 → US4)** → **Phase 7 (Polish)**.
- **Parallel opportunities (`[P]`)**:
  - Phase 2: `T006` (`admin.py`) in parallel with `T005` (`repositories.py`) once `T003` completes.
  - Phase 3 (US1): `T011` (4 sede templates) and `T012` (`base.html`).
  - Phase 4 (US2): `T017` (`crear_evento.html`) and `T018` (`lista_eventos.html`, `detalle_evento.html`).
  - Phase 6 (US4): `T026` (`lista_sedes.html`) and `T027` (`home.html`).

## Implementation Strategy

- **MVP First**: Phases 1–3 (`T001`–`T013`, 13 tasks) deliver the standalone Sedes CRUD module with tests.
- **Incremental Delivery**: Add US2 (event association & capacity coherence), US3 (schedule conflict prevention & agenda), US4 (filters & home metric), and Polish (regression & CI gates).
