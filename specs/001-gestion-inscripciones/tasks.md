---
description: "Task list for feature 001-gestion-inscripciones (Gestión de Inscripciones a Eventos)"
---

# Tasks: Gestión de Inscripciones a Eventos

**Input**: Design documents from `/specs/001-gestion-inscripciones/`

**Prerequisites**: `plan.md` (required), `spec.md` (required), `research.md`, `data-model.md`, `contracts/routes-and-services.md`, `quickstart.md`

**Tests**: Automated tests across Repository, Service, and View layers in `eventos/tests.py` are MANDATORY per Constitution Principle IV.

**Organization**: Tasks are grouped by user story (P1 → P4) to enable independent implementation and testing of each story while strictly following the 9-step N-Layer order from `GuiaEstudiante.md`.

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

**Purpose**: Verify branch state and local Django runtime baseline before modifying code

- [X] T001 Verify active branch `001-gestion-inscripciones` and run Django baseline check (`PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py check`) against `eventos_deportivos/settings.py`
- [X] T002 Verify existing migration state (`PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py makemigrations --check --dry-run`) in `eventos/migrations/`

---

## Phase 2: Foundational (Data Access Layer & Admin Prerequisites)

**Purpose**: Core schema, migration, repository abstraction, and admin configuration that BLOCK all user stories

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T003 Update `Evento` (`Evento.cupo_maximo` per `data-model.md`) with read-only availability helpers (`inscritos_activos` evaluating over `self.inscripciones.all()` to leverage `prefetch_related` and avoid N+1 queries, `cupos_disponibles`, `esta_lleno`, `es_pasado`) and extend `EventoParticipante` (`EventoParticipante.evento`, `EventoParticipante.participante`, `EventoParticipante.fecha_inscripcion`, `EventoParticipante.numero_inscripcion`, `EventoParticipante.estado`, `EventoParticipante.observaciones`, plus `UniqueConstraint` `unique_numero_inscripcion_por_evento` per `data-model.md`) in `eventos/models.py`
- [X] T004 Generate and apply Django schema migration (`eventos/migrations/0002_*.py`) for `Evento` and `EventoParticipante` using `PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py makemigrations && PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py migrate`
- [X] T005 Implement `InscripcionRepository` (all query, filter, counting, and CRUD methods per `contracts/routes-and-services.md`) and extend `EventoRepository` (`cupo_maximo` persistence and `prefetch_related('inscripciones__participante')`) in `eventos/repositories.py`
- [X] T006 [P] Update `EventoAdmin` (display `cupo_maximo`) and `EventoParticipanteAdmin` (display/filter `estado` and search `observaciones`) in `eventos/admin.py`

**Checkpoint**: Data Access Layer, database schema, and Django Admin are ready — user story implementation can begin

---

## Phase 3: User Story 1 - Inscribir participantes en eventos vigentes (Priority: P1) 🎯 MVP

**Goal**: Enable organizers to enroll existing participants into future events from both the event detail page and a dedicated creation form, with automatic unique registration number generation and blocking of active duplicates and past events.

**Independent Test**: Create a sport, a future event, and a participant; enroll the participant from the event detail page or `/inscripciones/crear/` without a manual code, confirm auto-generated `INS-<evento_id>-001` and `Confirmada` status appear, and verify duplicate enrollments and past-event enrollments are rejected with clear Spanish messages.

### Implementation for User Story 1

- [X] T007 [US1] Implement `InscripcionService` core methods (`obtener_todas`, `obtener_por_id`, `obtener_por_evento`, `generar_numero_inscripcion`, `crear` validating existing entities, future event, valid initial `EventoParticipante.estado` per `data-model.md`, active duplicate guard, and unique `EventoParticipante.numero_inscripcion` per `data-model.md`) and delegate `EventoService.inscribir_participante` in `eventos/services.py`
- [X] T008 [US1] Create `InscripcionForm` (creation mode with future-event queryset, `PENDIENTE`/`CONFIRMADA` choices, and no-op `validate_unique()` override so `InscripcionService` handles active duplicates, `numero_inscripcion` uniqueness, and `CANCELADA` reactivation per Constitution I & III) and `InscripcionRapidaForm` in `eventos/forms.py`
- [X] T009 [US1] Implement `InscripcionCreateView` (redirecting to `eventos:detalle_evento` on success so US1 MVP stays independent of US4), `evento_inscribir_participante` POST action, and update `EventoDetailView` context (`inscripciones`, `form_inscripcion_rapida`) in `eventos/views.py`
- [X] T010 [US1] Register URL routes `crear_inscripcion` (`inscripciones/crear/`) and `inscribir_en_evento` (`eventos/<int:pk>/inscribir/`) in `eventos/urls.py`
- [X] T011 [P] [US1] Create registration creation template with safe cancel link to `eventos:lista_eventos` (independent of US4) in `eventos/templates/eventos/crear_inscripcion.html`
- [X] T012 [P] [US1] Update event detail template with quick enrollment form and inscriptions table showing number, date, and status in `eventos/templates/eventos/detalle_evento.html`

### Tests for User Story 1

- [X] T013 [US1] Add Repository, Service, and View tests for US1 (enrollment creation, auto-generated number collision avoidance, blank-space number handling, duplicate number rejection, active duplicate rejection, past-event rejection, quick enrollment POST) in `eventos/tests.py`

**Checkpoint**: User Story 1 (MVP) is fully functional and independently verifiable

---

## Phase 4: User Story 2 - Gestionar el estado de la inscripción y cancelar o desinscribir (Priority: P2)

**Goal**: Enable organizers to view inscription details, update status (`Pendiente`, `Confirmada`, `Cancelada`) and observations, reactivate canceled inscriptions without creating duplicates, and unregister participants via safe Django 4.2 `DeleteView.form_valid()`, while locking past events.

**Independent Test**: Create a `Pendiente` inscription, transition it to `Confirmada`, cancel it, re-enroll the same participant (verifying reactivation of the same record without duplicates), unregister via confirmation screen, and confirm all mutations fail on past events.

### Implementation for User Story 2

- [X] T014 [US2] Implement `InscripcionService` lifecycle operations (`actualizar`, `cambiar_estado`, `eliminar`, `eliminar_por_evento_y_participante`, and reactivation of `CANCELADA` records inside `crear` preserving `unique_together` and `EventoParticipante.estado`/`EventoParticipante.observaciones` per `data-model.md`) and delegate `EventoService.desinscribir_participante` in `eventos/services.py`
- [X] T015 [US2] Extend `InscripcionForm` to support edit mode (disable `evento` and `participante` while keeping `instance.evento` in queryset, and expose all 3 status choices `PENDIENTE`/`CONFIRMADA`/`CANCELADA`) in `eventos/forms.py`
- [X] T016 [US2] Implement `InscripcionDetailView`, `InscripcionUpdateView` (redirecting to `eventos:detalle_inscripcion`), `InscripcionDeleteView` (invoking `InscripcionService.eliminar()` inside `form_valid()` per Constitution Principle II and redirecting to `eventos:detalle_evento`), `inscripcion_cambiar_estado` (validating `next` via `url_has_allowed_host_and_scheme` with fallback to `eventos:detalle_evento`), and `evento_desinscribir_participante` in `eventos/views.py`
- [X] T017 [US2] Register URL routes `detalle_inscripcion`, `editar_inscripcion`, `eliminar_inscripcion`, `cambiar_estado_inscripcion`, and `desinscribir_de_evento` in `eventos/urls.py`
- [X] T018 [P] [US2] Create inscription detail template with status transition, unregister actions, and back link to `eventos:detalle_evento` (independent of US4) in `eventos/templates/eventos/detalle_inscripcion.html`
- [X] T019 [P] [US2] Create unregister confirmation template with cancel link to `eventos:detalle_inscripcion` (independent of US4) in `eventos/templates/eventos/eliminar_inscripcion.html`
- [X] T020 [US2] Update `eventos/templates/eventos/crear_inscripcion.html` for edit-mode display and add quick status/unregister action buttons in `eventos/templates/eventos/detalle_evento.html`

### Tests for User Story 2

- [X] T021 [US2] Add Service and View tests for US2 (status transitions, observations update, canceled inscription reactivation without duplicates, `InscripcionDeleteView` POST invoking `form_valid()`, quick status change and quick unregister POST, and blocking edits/deletes on past events) in `eventos/tests.py`

**Checkpoint**: User Stories 1 and 2 work independently and together

---

## Phase 5: User Story 3 - Controlar cupo máximo y disponibilidad de eventos (Priority: P3)

**Goal**: Allow optional `cupo_maximo` configuration on events, display active enrolled count vs capacity/availability, prevent over-enrollment or reactivation when full, and block reducing capacity below current active enrollments.

**Independent Test**: Configure a future event with `cupo_maximo = 2`, enroll 2 participants (reaching "Cupo lleno"), verify a 3rd enrollment is rejected, verify reducing `cupo_maximo` to 1 is rejected, cancel 1 inscription and verify the 3rd participant can now enroll, and verify events with empty `cupo_maximo` show "Sin límite".

### Implementation for User Story 3

- [X] T022 [US3] Enforce `Evento.cupo_maximo` (per `data-model.md`) validation (`>= 1` on create/update, `>= active_count` on update) in `EventoService` and enforce active-capacity checks (`PENDIENTE` + `CONFIRMADA`) on creation and reactivation from `CANCELADA` in `InscripcionService` inside `eventos/services.py`
- [X] T023 [US3] Add optional `cupo_maximo` field with `clean_cupo_maximo()` (`>= 1` if provided) to `EventoForm` in `eventos/forms.py`
- [X] T024 [US3] Update `EventoCreateView` and `EventoUpdateView` to forward `cupo_maximo` (including clearing to `None` on update) to `EventoService` in `eventos/views.py`
- [X] T025 [P] [US3] Add `cupo_maximo` input field to event form template in `eventos/templates/eventos/crear_evento.html`
- [X] T026 [P] [US3] Display active enrolled count, capacity (`X / Y` or `Sin límite`), and `Cupo lleno` badge in `eventos/templates/eventos/lista_eventos.html`
- [X] T027 [US3] Display capacity summary and conditionally hide/disable quick enrollment form when event is full or past in `eventos/templates/eventos/detalle_evento.html`

### Tests for User Story 3

- [X] T028 [US3] Add Repository, Service, and View tests for US3 (`cupo_maximo <= 0` rejection, unlimited event behavior, blocking enrollment when full, blocking reactivation of canceled inscription when full, freeing cupo on cancel/delete, and blocking `cupo_maximo` reduction below active count) in `eventos/tests.py`

**Checkpoint**: User Stories 1, 2, and 3 are fully functional and independently testable

---

## Phase 6: User Story 4 - Consultar, filtrar y navegar el registro centralizado de inscripciones (Priority: P4)

**Goal**: Provide a centralized, filterable Inscriptions list accessible from the main navigation bar, enrich the participant detail page with registration number and status per event, and display the total active inscriptions metric on the home dashboard.

**Independent Test**: Create inscriptions across multiple events and statuses, open "Inscripciones → Listar" from the navbar, filter by event, participant, and status, verify participant detail displays number and status for each event, and confirm the Home page displays the active inscriptions counter card.

### Implementation for User Story 4

- [X] T029 [US4] Implement `InscripcionService.obtener_filtradas`, `obtener_por_participante`, `contar_activas_totales`, and `contar_activas_por_evento` in `eventos/services.py`
- [X] T030 [US4] Implement `InscripcionListView` (GET query filters `evento`, `participante`, `estado`), update `ParticipanteDetailView` context with `inscripciones`, and update `home` context with `total_inscripciones_activas` in `eventos/views.py`, and register `lista_inscripciones` (`inscripciones/`) in `eventos/urls.py`
- [X] T031 [P] [US4] Create centralized filterable inscriptions list template in `eventos/templates/eventos/lista_inscripciones.html`
- [X] T032 [P] [US4] Add "Inscripciones" dropdown menu (`Listar`, `Crear`) to navbar in `eventos/templates/eventos/base.html`, update participant detail table to show number/status in `eventos/templates/eventos/detalle_participante.html`, add active inscriptions summary card in `eventos/templates/eventos/home.html`, and add quick navigation link to `eventos:lista_inscripciones` in `eventos/templates/eventos/detalle_inscripcion.html` and `eventos/templates/eventos/crear_inscripcion.html`

### Tests for User Story 4

- [X] T033 [US4] Add Service and View tests for US4 (filtering by event/participant/status, navbar navigation links, participant detail showing registration number and status, and home page active inscriptions count excluding `CANCELADA`) in `eventos/tests.py`

**Checkpoint**: All four user stories (P1–P4) are complete and independently verified

---

## Phase 7: Polish & Cross-Cutting Verification

**Purpose**: Regression safety, code quality gates, and end-to-end validation across the entire feature

- [X] T034 Add regression tests verifying existing `Deporte`, `Participante`, and `Evento` CRUD workflows remain intact in `eventos/tests.py`
- [X] T035 Run full Constitution Principle IV quality gates (`manage.py check`, `manage.py makemigrations --check --dry-run`, `manage.py test eventos --verbosity=2`, and Python syntax / line-length `<= 127` / flake8 check) and verify all end-to-end scenarios from `specs/001-gestion-inscripciones/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — starts immediately.
- **Foundational (Phase 2)**: Depends on Phase 1 — **BLOCKS all user stories (Phases 3–6)**.
  - Within Phase 2: `T003` (models) → `T004` (migrations) → `T005` (repositories); `T006` (admin) can run in parallel with `T005` once `T003` is complete.
- **User Stories (Phases 3–6)**: All depend on Phase 2 completion.
  - **US1 (Phase 3 - P1 🎯 MVP)**: Core creation flow — recommended first.
  - **US2 (Phase 4 - P2)**: Builds on US1's `InscripcionService`, `InscripcionForm`, and `detalle_evento.html`.
  - **US3 (Phase 5 - P3)**: Extends `EventoService`/`EventoForm` and connects capacity enforcement into `InscripcionService` and event templates.
  - **US4 (Phase 6 - P4)**: Adds centralized listing/filtering, participant detail enhancement, navbar menu, and home dashboard card.
- **Polish (Phase 7)**: Depends on Phases 3–6 completion.

### Parallel Opportunities

- **Phase 2**: `T005` (`eventos/repositories.py`) and `T006` (`eventos/admin.py`) touch distinct files after `T003`/`T004`.
- **Phase 3 (US1)**: `T011` (`crear_inscripcion.html`) and `T012` (`detalle_evento.html`) can be authored in parallel once `T010` URL names exist.
- **Phase 4 (US2)**: `T018` (`detalle_inscripcion.html`) and `T019` (`eliminar_inscripcion.html`) can be authored in parallel.
- **Phase 5 (US3)**: `T025` (`crear_evento.html`) and `T026` (`lista_eventos.html`) can be updated in parallel.
- **Phase 6 (US4)**: `T031` (`lista_inscripciones.html`) and `T032` (`base.html`, `detalle_participante.html`, `home.html`) can be authored in parallel.

### Parallel Example: User Story 1

```bash
# Templates for US1 can be written in parallel (separate files):
Task T011: "Create registration creation template in eventos/templates/eventos/crear_inscripcion.html"
Task T012: "Update event detail template with quick enrollment form and inscriptions table in eventos/templates/eventos/detalle_evento.html"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (Setup) + Phase 2 (Foundational: Model, Migration, Repository, Admin).
2. Complete Phase 3 (User Story 1: Service, Forms, Views, URLs, Templates, Tests).
3. **STOP and VALIDATE**: Run `manage.py test eventos` and verify US1 independently.

### Incremental Delivery

1. Setup + Foundational → Data Access Layer ready.
2. Add US1 (P1) → MVP enrollment flow operational.
3. Add US2 (P2) → Full status lifecycle, reactivation, and safe unregister.
4. Add US3 (P3) → Event capacity (`cupo_maximo`) enforcement and availability UI.
5. Add US4 (P4) → Centralized filterable list, navbar, participant detail, and home dashboard metric.
6. Polish (Phase 7) → Regression tests and full CI/Constitution verification gates.
