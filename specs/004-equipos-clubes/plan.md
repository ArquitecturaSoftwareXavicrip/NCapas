# Implementation Plan: Gestión de Equipos / Clubes

**Branch**: `004-equipos-clubes` | **Date**: 2026-12-15 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/004-equipos-clubes/spec.md`

## Summary

Implementar el módulo de **Equipos / Clubes** siguiendo estrictamente la arquitectura en 3 capas (`Presentation → Business Logic → Data Access`) y el flujo estándar de 9 pasos de `GuiaEstudiante.md`. Se incorpora la entidad `Equipo`, las relaciones opcionales `Participante.equipo` y `EventoParticipante.equipo` con `on_delete=PROTECT`, `EquipoRepository`, extensiones en `ParticipanteRepository` e `InscripcionRepository`, `EquipoService` (incluyendo afiliación/remoción rápida de miembros), validaciones de integridad referencial y coherencia de deporte en `DeporteService`, `ParticipanteService` e `InscripcionService`, formularios, vistas CRUD (usando `EquipoDeleteView.form_valid()`), 7 rutas web, 4 templates nuevos + 10 templates existentes actualizados, registro en Django Admin y pruebas automatizadas en las tres capas.

## Technical Context

**Language/Version**: Python 3.10–3.12 (CI `ubuntu-24.04` y Docker `python:3.10-slim`; compatible en host local Python 3.14 vía `eventos/apps.py`)

**Primary Dependencies**: Django 4.2.27, Bootstrap 5.3 (CDN en `base.html`), `asgiref==3.11.0`, `sqlparse==0.5.4`

**Storage**: SQLite en desarrollo local y pruebas; PostgreSQL 15-alpine compatible en Docker (migraciones ORM estándar)

**Testing**: `django.test.TestCase` (`python manage.py test eventos`) cubriendo Repository, Service y Views + `manage.py check` + `makemigrations --check --dry-run` + `flake8`

**Target Platform**: Aplicación web monolítica en Linux / contenedor Docker

**Project Type**: web-application (monolito Django N-Capas + MVC)

**Performance Goals**: Consultas optimizadas sin N+1 mediante `select_related('deporte')` y `prefetch_related('miembros', 'inscripciones')` en `EquipoRepository`, `select_related('equipo')` en `ParticipanteRepository`, y `'equipo'` en `InscripcionRepository`

**Constraints**: Cero lógica de negocio en vistas o formularios; cero objetos HTTP en servicios; 100% retrocompatible con participantes e inscripciones sin equipo y con las 23 pruebas existentes

**Scale/Scope**: 1 entidad nueva (`Equipo`) + 2 relaciones opcionales (`Participante.equipo`, `EventoParticipante.equipo`), 4 historias de usuario (P1–P4), 7 rutas web nuevas, 4 templates nuevos + 10 templates existentes actualizados

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **I. Arquitectura N-Capas Estricta**: Se mantiene el flujo `View → Form → Service → Repository → Model`. Reglas de unicidad (`iexact`), normalización de sigla en mayúsculas, bloqueo de cambio de deporte con inscripciones de otro deporte, afiliación/remoción de miembros, equipos activos y correspondencia `equipo.deporte == evento.deporte` residen exclusivamente en `EquipoService`, `DeporteService`, `ParticipanteService` e `InscripcionService`.
- [x] **II. Flujo Estándar en 9 Pasos**: Orden `Model (+ migraciones) → Repository → Service → Form → Views → URLs → Templates → Admin → Navegación`, usando `EquipoDeleteView.form_valid()` para ejecutar `EquipoService.eliminar()`.
- [x] **III. Integridad de Dominio y Validación Defensiva**: Protección referencial (`on_delete=PROTECT` en `Equipo.deporte`, `Participante.equipo` y `EventoParticipante.equipo` + validación explícita en `DeporteService.eliminar` y `EquipoService.eliminar`), validación de equipo activo al asignar/afiliar y conservación en edición sin cambio, y normalización `.strip()` con mensajes en español.
- [x] **IV. Verificación Automatizada y Puertas de Calidad**: Pruebas unitarias e integración planificadas para `EquipoRepository`, `EquipoService`, `DeporteService`/`ParticipanteService`/`InscripcionService` (reglas de equipo), vistas CRUD/filtros/miembros/dashboard y regresión de las 23 pruebas previas.
- [x] **V. Portabilidad y Docker**: Migraciones ORM portables entre SQLite y PostgreSQL 15 sin dependencias externas nuevas.
- [x] **VI. SDD y Aislamiento por Rama**: Trabajo estrictamente acotado a la rama `004-equipos-clubes`.

*Post-Phase 1 Re-Check*: Todos los 6 gates continúan aprobados tras definir `data-model.md` y `contracts/routes-and-services.md`.

## Project Structure

### Documentation (this feature)

```text
specs/004-equipos-clubes/
├── plan.md                              # Este archivo (/speckit-plan)
├── research.md                          # Decisiones técnicas (Phase 0)
├── data-model.md                        # Entidad Equipo, relaciones en Participante/EventoParticipante e invariantes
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
├── models.py                            # [MOD] Nuevo modelo Equipo + Participante.equipo + EventoParticipante.equipo
├── migrations/
│   └── 0005_equipo_y_relaciones.py      # [NEW] Migración de Equipo y relaciones opcionales
├── repositories.py                      # [MOD] EquipoRepository + extensiones en ParticipanteRepository e InscripcionRepository
├── services.py                          # [MOD] EquipoService + validaciones de equipo en DeporteService, ParticipanteService e InscripcionService
├── forms.py                             # [MOD] EquipoForm, EquipoMiembroForm + campo equipo en ParticipanteForm, InscripcionForm e InscripcionRapidaForm
├── views.py                             # [MOD] Vistas CRUD/miembros de Equipo + home + soporte equipo_id en Participante, Evento e Inscripción
├── urls.py                              # [MOD] 7 rutas web para equipos y gestión de miembros
├── admin.py                             # [MOD] EquipoAdmin + equipo en ParticipanteAdmin y EventoParticipanteAdmin
├── tests.py                             # [MOD] Pruebas Repository, Service y Views para Equipos y regresión
└── templates/eventos/
    ├── base.html                        # [MOD] Menú desplegable "Equipos"
    ├── home.html                        # [MOD] Tarjeta resumen "Equipos Activos"
    ├── crear_participante.html          # [MOD] Selector opcional de equipo
    ├── lista_participantes.html         # [MOD] Columna Equipo
    ├── detalle_participante.html        # [MOD] Campo Equipo con enlace
    ├── crear_inscripcion.html           # [MOD] Selector opcional de equipo
    ├── detalle_evento.html              # [MOD] Selector equipo en inscripción rápida + columna Equipo
    ├── lista_inscripciones.html         # [MOD] Columna Equipo
    ├── detalle_inscripcion.html         # [MOD] Campo Equipo con enlace
    ├── detalle_categoria.html           # [MOD] Columna Equipo
    ├── lista_equipos.html               # [NEW] Listado filtrable por deporte, ciudad y estado activo
    ├── crear_equipo.html                # [NEW] Formulario crear/editar equipo
    ├── detalle_equipo.html              # [NEW] Ficha de equipo, gestión de miembros e inscripciones
    └── eliminar_equipo.html             # [NEW] Confirmación de eliminación de equipo
```

**Structure Decision**: Se mantiene el monolito Django N-Capas existente en `eventos/` respetando `Arquitectura.md` y `GuiaEstudiante.md`.

## Complexity Tracking

> Sin violaciones a la Constitución; no se requieren excepciones.
