# Implementation Plan: Gestión de Árbitros / Jueces

**Branch**: `005-arbitros-jueces` | **Date**: 2026-12-15 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/005-arbitros-jueces/spec.md`

## Summary

Implementar el módulo de **Árbitros / Jueces** siguiendo estrictamente la arquitectura en 3 capas (`Presentation → Business Logic → Data Access`) y el flujo estándar de 9 pasos de `GuiaEstudiante.md`. Se incorporan las entidades `Arbitro` y `EventoArbitro`, `ArbitroRepository` y `AsignacionArbitroRepository`, `ArbitroService` y `AsignacionArbitroService`, protección en `DeporteService.eliminar()`, formularios `ArbitroForm` y `AsignacionArbitroForm`, vistas CRUD (usando `ArbitroDeleteView.form_valid()`) y acciones de asignación arbitral en evento, 7 rutas web, 4 templates nuevos + 3 templates existentes actualizados, registro en Django Admin y pruebas unitarias e integración en las tres capas.

## Technical Context

**Language/Version**: Python 3.10–3.12 (CI `ubuntu-24.04` y Docker `python:3.10-slim`; compatible en host local Python 3.14 vía `eventos/apps.py`)

**Primary Dependencies**: Django 4.2.27, Bootstrap 5.3 (CDN en `base.html`), `asgiref==3.11.0`, `sqlparse==0.5.4`

**Storage**: SQLite en desarrollo local y pruebas; PostgreSQL 15-alpine compatible en Docker (migraciones ORM estándar)

**Testing**: `django.test.TestCase` (`python manage.py test eventos`) cubriendo Repository, Service y Views + `manage.py check` + `makemigrations --check --dry-run` + `flake8`

**Target Platform**: Aplicación web monolítica en Linux / contenedor Docker

**Project Type**: web-application (monolito Django N-Capas + MVC)

**Performance Goals**: Consultas optimizadas sin N+1 mediante `select_related('deporte').prefetch_related('asignaciones')` en `ArbitroRepository`, y `select_related('evento', 'evento__deporte', 'arbitro', 'arbitro__deporte')` en `AsignacionArbitroRepository`

**Constraints**: Cero lógica de negocio en vistas o formularios; cero objetos HTTP en servicios; 100% retrocompatible con los 27 tests existentes y eventos sin árbitros asignados

**Scale/Scope**: 2 entidades nuevas (`Arbitro`, `EventoArbitro`), 4 historias de usuario (P1–P4), 7 rutas web nuevas, 4 templates nuevos + 3 templates existentes actualizados

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **I. Arquitectura N-Capas Estricta**: Se mantiene el flujo `View → Form → Service → Repository → Model`. Reglas de unicidad (`email`, `licencia` CI), bloqueo de cambio de deporte con asignaciones de otro deporte, disponibilidad, coherencia de deporte, único `Árbitro Principal` por evento, conflicto horario exacto, conflicto árbitro-participante activo y bloqueo en eventos pasados residen exclusivamente en `ArbitroService`, `AsignacionArbitroService` y `DeporteService`.
- [x] **II. Flujo Estándar en 9 Pasos**: Orden `Model (+ migraciones) → Repository → Service → Form → Views → URLs → Templates → Admin → Navegación`, usando `ArbitroDeleteView.form_valid()` para ejecutar `ArbitroService.eliminar()`.
- [x] **III. Integridad de Dominio y Validación Defensiva**: Protección referencial (`on_delete=PROTECT` en `Arbitro.deporte` y `EventoArbitro.arbitro` + validación explícita en `DeporteService.eliminar` y `ArbitroService.eliminar`), normalización de correo (`.lower()`) y licencia (`.upper()`) y mensajes claros en español.
- [x] **IV. Verificación Automatizada y Puertas de Calidad**: Pruebas planificadas para `ArbitroRepository` / `AsignacionArbitroRepository`, `ArbitroService` / `AsignacionArbitroService` / `DeporteService`, vistas CRUD/filtros/cuerpo arbitral/inicio y regresión de las 27 pruebas previas.
- [x] **V. Portabilidad y Docker**: Migraciones ORM portables entre SQLite y PostgreSQL 15 sin dependencias externas nuevas.
- [x] **VI. SDD y Aislamiento por Rama**: Trabajo estrictamente acotado a la rama `005-arbitros-jueces`.

*Post-Phase 1 Re-Check*: Todos los 6 gates continúan aprobados tras definir `data-model.md` y `contracts/routes-and-services.md`.

## Project Structure

### Documentation (this feature)

```text
specs/005-arbitros-jueces/
├── plan.md                              # Este archivo (/speckit-plan)
├── research.md                          # Decisiones técnicas (Phase 0)
├── data-model.md                        # Entidades Arbitro y EventoArbitro e invariantes
├── quickstart.md                        # Guía de verificación end-to-end
├── contracts/
│   └── routes-and-services.md           # Contratos de URLs, Forms, Services y Repositories
├── checklists/
│   └── requirements.md                  # Checklist de calidad de spec.md
└── tasks.md                             # Lista de tareas ejecutable (/speckit-tasks)
```

### Source Code (repository root)

```text
eventos/
├── models.py                            # [MOD] Nuevos modelos Arbitro y EventoArbitro
├── migrations/
│   └── 0006_arbitro_y_asignacion_evento.py # [NEW] Migración de Arbitro y EventoArbitro
├── repositories.py                      # [MOD] ArbitroRepository y AsignacionArbitroRepository
├── services.py                          # [MOD] ArbitroService, AsignacionArbitroService y extensión en DeporteService
├── forms.py                             # [MOD] ArbitroForm y AsignacionArbitroForm
├── views.py                             # [MOD] Vistas CRUD de Arbitro, acciones arbitrales en evento, detalle_evento y home
├── urls.py                              # [MOD] 7 rutas web para árbitros y asignaciones en eventos
├── admin.py                             # [MOD] ArbitroAdmin y EventoArbitroAdmin
├── tests.py                             # [MOD] Pruebas Repository, Service y Views para Árbitros y regresión
└── templates/eventos/
    ├── base.html                        # [MOD] Menú desplegable "Árbitros"
    ├── home.html                        # [MOD] Tarjeta resumen "Árbitros Disponibles"
    ├── detalle_evento.html              # [MOD] Sección Cuerpo Arbitral con asignación y remoción
    ├── lista_arbitros.html              # [NEW] Listado filtrable por deporte, nivel y disponibilidad
    ├── crear_arbitro.html               # [NEW] Formulario crear/editar árbitro
    ├── detalle_arbitro.html             # [NEW] Ficha de árbitro y sus asignaciones en eventos
    └── eliminar_arbitro.html            # [NEW] Confirmación de eliminación de árbitro
```

**Structure Decision**: Se mantiene el monolito Django N-Capas existente en `eventos/` respetando `Arquitectura.md` y `GuiaEstudiante.md`.

## Complexity Tracking

> Sin violaciones a la Constitución; no se requieren excepciones.
