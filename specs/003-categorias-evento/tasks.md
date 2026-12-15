---
description: "Task list for feature 003-categorias-evento (Gestión de Categorías por Evento)"
---

# Tasks: Gestión de Categorías por Evento

**Input**: Design documents from `/specs/003-categorias-evento/`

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

- [X] T001 Verify active branch `003-categorias-evento` and run baseline `manage.py check` and `manage.py test eventos` (19 existing tests) against `eventos_deportivos/settings.py`
- [X] T002 Verify clean migration state (`manage.py makemigrations --check --dry-run`) in `eventos/migrations/`

---

## Phase 2: Foundational (Data Access Layer & Admin Prerequisites)

**Purpose**: Core `CategoriaEvento` model, `EventoParticipante.categoria` relation, migration, repositories, and admin registration blocking all user stories

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T003 Create model `CategoriaEvento` (`CategoriaEvento.evento`, `CategoriaEvento.nombre`, `CategoriaEvento.genero`, `CategoriaEvento.edad_minima`, `CategoriaEvento.edad_maxima`, `CategoriaEvento.cupo_maximo`, `CategoriaEvento.descripcion`, `CategoriaEvento.fecha_creacion` per `data-model.md`, plus `inscritos_activos`, `cupos_disponibles`, `esta_llena`, `rango_edad_display`) and add `EventoParticipante.categoria` (`ForeignKey(CategoriaEvento, on_delete=PROTECT, null=True, blank=True)` per `data-model.md`) in `eventos/models.py`
- [X] T004 Generate and apply Django migration (`eventos/migrations/0004_categoria_evento_y_inscripcion.py`) using `makemigrations --name categoria_evento_y_inscripcion` and `migrate`
- [X] T005 Implement `CategoriaEventoRepository` (CRUD, filters, case-insensitive lookup per event, and `sum_cupos_por_evento` per `contracts/routes-and-services.md`) and extend `InscripcionRepository` (`select_related(..., 'categoria')`, `get_by_categoria`, `count_activas_por_categoria`, `categoria_id` in `create`/`update`) in `eventos/repositories.py`
- [X] T006 [P] Register `CategoriaEventoAdmin` and add `categoria` to `EventoParticipanteAdmin` (`list_display` and `list_filter`) in `eventos/admin.py`

**Checkpoint**: Data Access Layer, migration, and Django Admin are ready

---

## Phase 3: User Story 1 - Administrar categorías dentro de eventos vigentes (Priority: P1) 🎯 MVP

**Goal**: Full CRUD for event categories with per-event case-insensitive unique name validation, age range validation, blocking mutations on past events, blocking delete when inscriptions exist, and navbar entry.

**Independent Test**: Create categories inside a future event, verify duplicate names (case-insensitive) fail within the same event but succeed in another event, verify inverted age range fails, verify past-event mutations fail, and confirm delete succeeds without inscriptions and blocks when inscriptions exist.

### Implementation for User Story 1

- [X] T007 [US1] Implement `CategoriaEventoService` core CRUD (`obtener_todas`, `obtener_por_id`, `obtener_por_evento`, `crear`, `actualizar`, `eliminar` validating `CategoriaEvento.nombre` per-event uniqueness, `CategoriaEvento.genero`, `CategoriaEvento.edad_minima`/`CategoriaEvento.edad_maxima` ordering `>= 1`, past-event lock, and blocking delete with inscriptions per `data-model.md`) in `eventos/services.py`
- [X] T008 [US1] Create `CategoriaEventoForm` (`ModelForm` with Bootstrap 5.3 widgets, future-event queryset on create, disabled `evento` on edit, no-op `validate_unique()` delegating uniqueness to `CategoriaEventoService`, and `edad_maxima >= edad_minima` format check) in `eventos/forms.py`
- [X] T009 [US1] Implement `CategoriaEventoListView`, `CategoriaEventoCreateView` (supporting `?evento=<id>` preselection), `CategoriaEventoDetailView`, `CategoriaEventoUpdateView`, and `CategoriaEventoDeleteView` (invoking `CategoriaEventoService.eliminar()` inside `form_valid()` per Constitution Principle II) in `eventos/views.py`
- [X] T010 [US1] Register URL routes `lista_categorias`, `crear_categoria`, `detalle_categoria`, `editar_categoria`, and `eliminar_categoria` in `eventos/urls.py`
- [X] T011 [P] [US1] Create category CRUD templates `eventos/templates/eventos/lista_categorias.html`, `eventos/templates/eventos/crear_categoria.html`, `eventos/templates/eventos/detalle_categoria.html`, and `eventos/templates/eventos/eliminar_categoria.html`
- [X] T012 [P] [US1] Add "Categorías" dropdown menu (`Listar`, `Crear`) to navbar in `eventos/templates/eventos/base.html`

### Tests for User Story 1

- [X] T013 [US1] Add Repository, Service, and View tests for US1 (CRUD, same-event case-insensitive duplicate rejection vs cross-event allowance, inverted age range rejection, `edad <= 0` rejection, past-event lock, and `CategoriaEventoDeleteView.form_valid()` blocking delete with inscriptions) in `eventos/tests.py`

**Checkpoint**: User Story 1 (MVP) is complete and independently verifiable

---

## Phase 4: User Story 2 - Controlar coherencia de cupos entre categorías y evento (Priority: P2)

**Goal**: Bidirectional capacity coherence ensuring sum of category capacities does not exceed `evento.cupo_maximo` and category capacity cannot drop below current active inscriptions.

**Independent Test**: On an event with `cupo_maximo = 10` and a category with `cupo_maximo = 6`, verify adding a category with `cupo_maximo = 6` fails (12 > 10), adding one with `cupo_maximo = 4` succeeds, reducing `evento.cupo_maximo` to 8 fails, and reducing category `cupo_maximo` below its active inscriptions fails.

### Implementation for User Story 2

- [X] T014 [US2] Enforce `CategoriaEvento.cupo_maximo` (per `data-model.md`) sum validation against `evento.cupo_maximo` and active-inscription lower bound inside `CategoriaEventoService`, and validate `evento.cupo_maximo >= sum_cupos_por_evento` inside `EventoService.actualizar` in `eventos/services.py`
- [X] T015 [US2] Ensure `CategoriaEventoCreateView` and `CategoriaEventoUpdateView` forward `cupo_maximo` (with `actualizar_cupo=True` on edit) cleanly in `eventos/views.py`
- [X] T016 [US2] Display category `cupo_maximo` and active capacity hints cleanly in `eventos/templates/eventos/crear_categoria.html`

### Tests for User Story 2

- [X] T017 [US2] Add Service and View tests for US2 (blocking category creation/update when sum exceeds `evento.cupo_maximo`, allowing unlimited event or unlimited category `cupo_maximo=None`, blocking reducing `categoria.cupo_maximo` below active enrollments, and blocking reducing `evento.cupo_maximo` below sum of categories) in `eventos/tests.py`

**Checkpoint**: User Stories 1 and 2 work independently and together

---

## Phase 5: User Story 3 - Inscribir participantes en una categoría y controlar su aforo (Priority: P3)

**Goal**: Optional `EventoParticipante.categoria` assignment on enrollment creation/edit, validating same-event ownership and category capacity limits across all enrollment flows.

**Independent Test**: Enroll participants into a category with `cupo_maximo = 2`, verify the 3rd enrollment (or reactivation from `CANCELADA`) is rejected even if the event still has overall capacity, verify assigning a category from another event fails, and confirm enrolling without a category continues working.

### Implementation for User Story 3

- [X] T018 [US3] Extend `InscripcionService.crear` and `InscripcionService.actualizar` to validate `EventoParticipante.categoria` (per `data-model.md`) existence, `categoria.evento_id == evento_id`, and category capacity (excluding self on edit) when active in `eventos/services.py`
- [X] T019 [US3] Extend `InscripcionForm` (optional `categoria` filtered to `instance.evento` on edit) and `InscripcionRapidaForm` (accepting `evento_id` to filter `categoria`) in `eventos/forms.py`
- [X] T020 [US3] Update `EventoDetailView`, `evento_inscribir_participante`, `InscripcionCreateView`, and `InscripcionUpdateView` to bind `evento_id` on `InscripcionRapidaForm` and forward `categoria_id` to `InscripcionService` in `eventos/views.py`
- [X] T021 [P] [US3] Add optional `categoria` field to `eventos/templates/eventos/crear_inscripcion.html` and `eventos/templates/eventos/detalle_evento.html` quick enrollment form
- [X] T022 [P] [US3] Display assigned `categoria` across `eventos/templates/eventos/lista_inscripciones.html`, `eventos/templates/eventos/detalle_inscripcion.html`, `eventos/templates/eventos/detalle_evento.html`, and `eventos/templates/eventos/detalle_participante.html`

### Tests for User Story 3

- [X] T023 [US3] Add Repository, Service, and View tests for US3 (enrolling with category via quick form and general form, blocking cross-event category assignment, blocking when category is full, freeing category slot on cancel/delete, editing inscription in full category without false error, and enrolling without category) in `eventos/tests.py`

**Checkpoint**: User Stories 1, 2, and 3 are complete and verified

---

## Phase 6: User Story 4 - Consultar, filtrar y navegar categorías desde el menú y desde el evento (Priority: P4)

**Goal**: Filter centralized categories list by event and gender, link `+ Agregar Categoría` directly from event detail with preselected event, and display enrolled participants on category detail.

**Independent Test**: Create categories across 2 events and multiple genders, filter `/categorias/` by event and gender, open `/events/<id>/` and click `+ Agregar Categoría` (event preselected), and view `/categorias/<id>/` showing enrolled participants.

### Implementation for User Story 4

- [X] T024 [US4] Implement `CategoriaEventoService.obtener_filtradas` in `eventos/services.py`
- [X] T025 [US4] Wire GET query filters (`evento`, `genero`) in `CategoriaEventoListView`, pass `categorias` in `EventoDetailView`, and pass `inscripciones` (`InscripcionRepository.get_by_categoria`) in `CategoriaEventoDetailView` inside `eventos/views.py`
- [X] T026 [P] [US4] Add filter bar (`evento`, `genero`) and capacity/enrolled columns to `eventos/templates/eventos/lista_categorias.html`
- [X] T027 [P] [US4] Add "Categorías del Evento" section with `+ Agregar Categoría` link in `eventos/templates/eventos/detalle_evento.html` and enrolled inscriptions table in `eventos/templates/eventos/detalle_categoria.html`

### Tests for User Story 4

- [X] T028 [US4] Add Service and View tests for US4 (filtering categories by event and gender, `?evento=<id>` preselection on `crear_categoria`, `detalle_evento` category listing, and `detalle_categoria` inscriptions table) in `eventos/tests.py`

**Checkpoint**: All four user stories (P1–P4) are complete and independently verified

---

## Phase 7: Polish & Cross-Cutting Verification

**Purpose**: Regression safety and Constitution Principle IV quality gates

- [X] T029 Verify all existing tests (Deportes, Sedes, Participantes, Eventos, Inscripciones) continue passing alongside all new CategoriaEvento tests in `eventos/tests.py`
- [X] T030 Run full quality gates (`manage.py check`, `manage.py makemigrations --check --dry-run`, `manage.py test eventos --verbosity=2`, and Python `py_compile`/AST/line-length `<= 127` check) and validate `specs/003-categorias-evento/quickstart.md` scenarios

---

## Dependencies & Execution Order

- **Phase 1 (Setup)** → **Phase 2 (Foundational)** → **Phases 3–6 (US1 → US2 → US3 → US4)** → **Phase 7 (Polish)**.
- **Parallel opportunities (`[P]`)**:
  - Phase 2: `T006` (`admin.py`) in parallel with `T005` (`repositories.py`) once `T003` completes.
  - Phase 3 (US1): `T011` (4 category templates) and `T012` (`base.html`).
  - Phase 5 (US3): `T021` (`crear_inscripcion.html`, `detalle_evento.html`) and `T022` (`lista_inscripciones.html`, `detalle_inscripcion.html`, `detalle_participante.html`).
  - Phase 6 (US4): `T026` (`lista_categorias.html`) and `T027` (`detalle_evento.html`, `detalle_categoria.html`).

## Implementation Strategy

- **MVP First**: Phases 1–3 (`T001`–`T013`, 13 tasks) deliver the standalone `CategoriaEvento` CRUD module with tests.
- **Incremental Delivery**: Add US2 (capacity coherence), US3 (enrollment integration & category capacity), US4 (filters & event/category navigation), and Polish (regression & CI gates).
