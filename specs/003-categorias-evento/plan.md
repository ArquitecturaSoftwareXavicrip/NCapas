# Implementation Plan: Gestión de Categorías por Evento

**Branch**: `003-categorias-evento` | **Date**: 2026-12-15 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/003-categorias-evento/spec.md`

## Summary

Implementar el módulo de **Categorías por evento** siguiendo estrictamente la arquitectura en 3 capas (`Presentation → Business Logic → Data Access`) y el flujo estándar de 9 pasos de `GuiaEstudiante.md`. Se incorpora la entidad `CategoriaEvento`, la relación opcional `EventoParticipante.categoria` con `on_delete=PROTECT`, `CategoriaEventoRepository`, `CategoriaEventoService`, validaciones cruzadas de cupo en `EventoService` e `InscripcionService`, formularios, vistas CRUD (usando `DeleteView.form_valid()`), 5 rutas web, 4 templates nuevos + 6 templates existentes actualizados, registro en Django Admin y pruebas automatizadas en las tres capas.

## Technical Context

**Language/Version**: Python 3.10–3.12 (CI `ubuntu-24.04` y Docker `python:3.10-slim`; compatible en host local Python 3.14 vía `eventos/apps.py`)

**Primary Dependencies**: Django 4.2.27, Bootstrap 5.3 (CDN en `base.html`), `asgiref==3.11.0`, `sqlparse==0.5.4`

**Storage**: SQLite en desarrollo local y pruebas; PostgreSQL 15-alpine compatible en Docker (migraciones ORM estándar)

**Testing**: `django.test.TestCase` (`python manage.py test eventos`) cubriendo Repository, Service y Views + `manage.py check` + `makemigrations --check --dry-run` + `flake8`

**Target Platform**: Aplicación web monolítica en Linux / contenedor Docker

**Project Type**: web-application (monolito Django N-Capas + MVC)

**Performance Goals**: Consultas optimizadas sin N+1 mediante `select_related('evento', 'evento__deporte')` y `prefetch_related('inscripciones')` en `CategoriaEventoRepository`, más `'categoria'` en `InscripcionRepository`

**Constraints**: Cero lógica de negocio en vistas o formularios; cero objetos HTTP en servicios; 100% retrocompatible con eventos e inscripciones sin categoría y con las 19 pruebas existentes

**Scale/Scope**: 1 entidad nueva (`CategoriaEvento`) + 1 relación opcional (`EventoParticipante.categoria`), 4 historias de usuario (P1–P4), 5 rutas web nuevas, 4 templates nuevos + 6 templates existentes actualizados

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **I. Arquitectura N-Capas Estricta**: Se mantiene el flujo `View → Form → Service → Repository → Model`. Reglas de unicidad por evento (`iexact`), rango de edades, coherencia de cupos con el evento, pertenencia evento-categoría y cupo de categoría residen exclusivamente en `CategoriaEventoService`, `EventoService` e `InscripcionService`.
- [x] **II. Flujo Estándar en 9 Pasos**: Orden `Model (+ migraciones) → Repository → Service → Form → Views → URLs → Templates → Admin → Navegación`, usando `CategoriaEventoDeleteView.form_valid()` para ejecutar `CategoriaEventoService.eliminar()`.
- [x] **III. Integridad de Dominio y Validación Defensiva**: Protección referencial (`on_delete=PROTECT` + validación en servicio), bloqueo de mutaciones en eventos pasados, suma de cupos `<= evento.cupo_maximo`, y normalización `.strip()` con mensajes en español.
- [x] **IV. Verificación Automatizada y Puertas de Calidad**: Pruebas unitarias e integración planificadas para `CategoriaEventoRepository`, `CategoriaEventoService`, `EventoService`/`InscripcionService` (reglas de categoría), vistas CRUD/filtros y regresión de las 19 pruebas previas.
- [x] **V. Portabilidad y Docker**: Migraciones ORM portables entre SQLite y PostgreSQL 15 sin dependencias externas nuevas.
- [x] **VI. SDD y Aislamiento por Rama**: Trabajo estrictamente acotado a la rama `003-categorias-evento`.

*Post-Phase 1 Re-Check*: Todos los 6 gates continúan aprobados tras definir `data-model.md` y `contracts/routes-and-services.md`.

## Project Structure

### Documentation (this feature)

```text
specs/003-categorias-evento/
├── plan.md                              # Este archivo (/speckit-plan)
├── research.md                          # Decisiones técnicas (Phase 0)
├── data-model.md                        # Entidad CategoriaEvento, relación en EventoParticipante e invariantes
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
├── models.py                            # [MOD] Nuevo modelo CategoriaEvento + EventoParticipante.categoria
├── migrations/
│   └── 0004_*.py                        # [NEW] Migración de CategoriaEvento y EventoParticipante.categoria
├── repositories.py                      # [MOD] CategoriaEventoRepository + extensiones en InscripcionRepository
├── services.py                          # [MOD] CategoriaEventoService + validaciones de categoría/cupos en EventoService e InscripcionService
├── forms.py                             # [MOD] CategoriaEventoForm + campo categoria en InscripcionForm e InscripcionRapidaForm
├── views.py                             # [MOD] Vistas CRUD de Categoría + soporte categoria_id en inscripción y detalle_evento
├── urls.py                              # [MOD] 5 rutas web para categorías
├── admin.py                             # [MOD] CategoriaEventoAdmin + categoria en EventoParticipanteAdmin
├── tests.py                             # [MOD] Pruebas Repository, Service y Views para Categorías y regresión
└── templates/eventos/
    ├── base.html                        # [MOD] Menú desplegable "Categorías"
    ├── detalle_evento.html              # [MOD] Sección Categorías del Evento + selector categoría en inscripción rápida
    ├── crear_inscripcion.html           # [MOD] Campo opcional categoría
    ├── lista_inscripciones.html         # [MOD] Columna Categoría
    ├── detalle_inscripcion.html         # [MOD] Campo Categoría con enlace
    ├── detalle_participante.html        # [MOD] Columna Categoría
    ├── lista_categorias.html            # [NEW] Listado filtrable por evento y género
    ├── crear_categoria.html             # [NEW] Formulario crear/editar categoría
    ├── detalle_categoria.html           # [NEW] Ficha de categoría e inscripciones asociadas
    └── eliminar_categoria.html          # [NEW] Confirmación de eliminación de categoría
```

**Structure Decision**: Se mantiene el monolito Django N-Capas existente en `eventos/` respetando `Arquitectura.md` y `GuiaEstudiante.md`.

## Complexity Tracking

> Sin violaciones a la Constitución; no se requieren excepciones.
