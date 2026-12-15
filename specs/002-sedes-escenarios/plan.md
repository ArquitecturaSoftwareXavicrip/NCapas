# Implementation Plan: Gestión de Sedes y Escenarios Deportivos

**Branch**: `002-sedes-escenarios` | **Date**: 2026-12-15 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/002-sedes-escenarios/spec.md`

## Summary

Implementar el módulo de **Sedes / Escenarios deportivos** siguiendo la arquitectura N-Capas estricta (`Presentation → Business Logic → Data Access`) y el flujo estándar de 9 pasos de `GuiaEstudiante.md`. Se incorpora la entidad `Sede`, la relación opcional `Evento.sede` con `on_delete=PROTECT`, `SedeRepository`, `SedeService`, validaciones cruzadas de disponibilidad, aforo (`cupo_maximo <= sede.capacidad`) y conflicto de horario en `EventoService`, formularios, vistas CRUD (usando `DeleteView.form_valid()`), 5 rutas web, 4 templates nuevos + 5 templates existentes actualizados, Django Admin y pruebas automatizadas en las tres capas.

## Technical Context

**Language/Version**: Python 3.10–3.12 (CI `ubuntu-24.04` y Docker `python:3.10-slim`; compatible en host local Python 3.14 vía `eventos/apps.py`)

**Primary Dependencies**: Django 4.2.27, Bootstrap 5.3 (CDN en `base.html`), `asgiref==3.11.0`, `sqlparse==0.5.4`

**Storage**: SQLite en desarrollo local y pruebas; PostgreSQL 15-alpine compatible en Docker (migraciones ORM estándar)

**Testing**: `django.test.TestCase` (`python manage.py test eventos`) cubriendo Repository, Service y Views + `manage.py check` + `makemigrations --check --dry-run` + `flake8`

**Target Platform**: Aplicación web monolítica en Linux / contenedor Docker

**Project Type**: web-application (monolito Django N-Capas + MVC)

**Performance Goals**: Listados y detalles sin consultas N+1 mediante `prefetch_related('eventos')` en `SedeRepository` y `select_related('deporte', 'sede')` en `EventoRepository`

**Constraints**: Cero lógica de negocio en vistas o formularios; cero objetos HTTP en servicios; 100% retrocompatible con eventos sin sede asignada y con las 13 pruebas existentes de `001-gestion-inscripciones`

**Scale/Scope**: 1 entidad nueva (`Sede`) + 1 relación opcional (`Evento.sede`), 4 historias de usuario (P1–P4), 5 rutas web nuevas, 4 templates nuevos + 5 templates existentes actualizados

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **I. Arquitectura N-Capas Estricta**: Se mantiene el flujo `View → Form → Service → Repository → Model`. Toda validación de dominio (unicidad case-insensitive, disponibilidad, coherencia de aforo, conflicto horario, protección referencial) reside en `SedeService` y `EventoService`; `SedeForm` desactiva `validate_unique()` para no duplicar/eludir reglas del servicio.
- [x] **II. Flujo Estándar en 9 Pasos**: Orden `Model (+ migraciones) → Repository → Service → Form → Views → URLs → Templates → Admin → Navegación`, con `SedeDeleteView.form_valid()` invocando `SedeService.eliminar()`.
- [x] **III. Integridad de Dominio y Validación Defensiva**: Protección referencial (`SedeService.eliminar` + `on_delete=PROTECT`), validación bidireccional de aforo, bloqueo de conflictos horarios y normalización `.strip()` con mensajes claros en español.
- [x] **IV. Verificación Automatizada y Puertas de Calidad**: Pruebas planificadas para `SedeRepository`, `SedeService`, `EventoService` (reglas de sede), vistas CRUD/filtros y regresión de las 13 pruebas previas.
- [x] **V. Portabilidad y Docker**: Migraciones ORM estándar compatibles con SQLite y PostgreSQL 15 sin dependencias externas adicionales.
- [x] **VI. SDD y Aislamiento por Rama**: Alcance estricto de Sedes / Escenarios deportivos en la rama `002-sedes-escenarios`.

*Post-Phase 1 Re-Check*: Todos los 6 gates continúan aprobados tras definir `data-model.md` y `contracts/routes-and-services.md`.

## Project Structure

### Documentation (this feature)

```text
specs/002-sedes-escenarios/
├── plan.md                              # Este archivo (/speckit-plan)
├── research.md                          # Decisiones técnicas (Phase 0)
├── data-model.md                        # Entidad Sede, relación Evento.sede e invariantes (Phase 1)
├── quickstart.md                        # Guía de verificación end-to-end (Phase 1)
├── contracts/
│   └── routes-and-services.md           # Contratos de URLs, Forms, Services y Repositories (Phase 1)
├── checklists/
│   └── requirements.md                  # Checklist de calidad de spec.md
└── tasks.md                             # Lista de tareas ejecutable (/speckit-tasks)
```

### Source Code (repository root)

```text
eventos/
├── models.py                            # [MOD] Nuevo modelo Sede + Evento.sede (FK PROTECT nullable)
├── migrations/
│   └── 0003_*.py                        # [NEW] Migración de Sede y Evento.sede
├── repositories.py                      # [MOD] SedeRepository + métodos de sede y conflicto en EventoRepository
├── services.py                          # [MOD] SedeService + validaciones de sede/aforo/horario en EventoService
├── forms.py                             # [MOD] SedeForm + campo opcional sede y clean() en EventoForm
├── views.py                             # [MOD] Vistas CRUD de Sede + sede_id en EventoCreate/Update + total_sedes_disponibles en home
├── urls.py                              # [MOD] 5 rutas web para sedes
├── admin.py                             # [MOD] SedeAdmin + sede en EventoAdmin
├── tests.py                             # [MOD] Pruebas Repository, Service y Views para Sedes y regresión
└── templates/eventos/
    ├── base.html                        # [MOD] Menú desplegable "Sedes"
    ├── home.html                        # [MOD] Tarjeta de Sedes Disponibles
    ├── crear_evento.html                # [MOD] Selector de sede y ayuda de lugar opcional
    ├── lista_eventos.html               # [MOD] Columna/indicador de Sede asociada
    ├── detalle_evento.html              # [MOD] Información y enlace de Sede asociada
    ├── lista_sedes.html                 # [NEW] Listado de sedes con filtros (ciudad, tipo, disponibilidad)
    ├── crear_sede.html                  # [NEW] Formulario crear/editar sede
    ├── detalle_sede.html                # [NEW] Detalle de sede y agenda de eventos asociados
    └── eliminar_sede.html               # [NEW] Confirmación de eliminación de sede
```

**Structure Decision**: Se mantiene el monolito Django N-Capas existente en `eventos/`, siguiendo exactamente la organización de capas definida en `Arquitectura.md` y `GuiaEstudiante.md`.

## Complexity Tracking

> Sin violaciones a la Constitución; no se requieren excepciones.
