# Implementation Plan: Gestión de Inscripciones a Eventos

**Branch**: `001-gestion-inscripciones` | **Date**: 2026-12-15 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-gestion-inscripciones/spec.md`

## Summary

Implementar la gestión integral de inscripciones de participantes a eventos deportivos respetando estrictamente la arquitectura en 3 capas (`Presentation → Business Logic → Data Access`) y el flujo estándar de 9 pasos de `GuiaEstudiante.md`. Se amplía `Evento` con el atributo opcional `cupo_maximo` y `EventoParticipante` con `estado` (`PENDIENTE`, `CONFIRMADA`, `CANCELADA`), `observaciones` y unicidad por `(evento, numero_inscripcion)`. Se incorporan `InscripcionRepository` e `InscripcionService` dedicados, formularios, vistas CRUD y acciones rápidas (inscribir, cambiar estado, desinscribir), templates Bootstrap 5.3, integración en navegación/inicio/detalles de evento y participante, registro en Django Admin y pruebas automatizadas en las tres capas.

## Technical Context

**Language/Version**: Python 3.9+ (objetivo Docker `python:3.10-slim`; verificado localmente con Python 3.14 + site-packages Django 4.2.27)

**Primary Dependencies**: Django 4.2.27, Bootstrap 5.3 (CDN en `base.html`), `asgiref==3.11.0`, `sqlparse==0.5.4`

**Storage**: SQLite en desarrollo local y pruebas automatizadas; PostgreSQL 15-alpine compatible en despliegue Docker (migraciones ORM portables sin SQL específico de motor)

**Testing**: `django.test.TestCase` (`python manage.py test eventos`) cubriendo Repository, Service y Views + `manage.py check` + `makemigrations --check --dry-run` + `flake8`

**Target Platform**: Aplicación web monolítica en Linux / contenedor Docker

**Project Type**: web-application (monolito Django N-Capas + MVC)

**Performance Goals**: Consultas de listados y detalles libres de problemas N+1 mediante `select_related('evento', 'evento__deporte', 'participante')` y `prefetch_related('inscripciones__participante')`

**Constraints**: Cero lógica de negocio en vistas o formularios; cero dependencias HTTP en servicios; compatibilidad total con entidades existentes (`Deporte`, `Participante`, `Evento`, `EventoParticipante`) y con `.github/workflows/ci.yml`

**Scale/Scope**: 1 módulo funcional nuevo (`Inscripciones`) + ampliación mínima y retrocompatible en `Evento`, 4 historias de usuario (P1–P4), 8 rutas web y 4 templates nuevos + 6 templates existentes actualizados

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **I. Arquitectura N-Capas Estricta**: Se mantiene el flujo `View → Form → Service → Repository → Model` sin lógica de negocio en vistas/formularios ni mutaciones ORM directas desde vistas. (`InscripcionRepository` aísla el ORM; `InscripcionService` encapsula todas las reglas de negocio; vistas solo invocan servicios y traducen `ValidationError` a `messages`.)
- [x] **II. Flujo Estándar en 9 Pasos**: El diseño respeta el orden `Model (+ migraciones) → Repository → Service → Form → Views → URLs → Templates → Admin → Navegación`, usando `DeleteView.form_valid()` en eliminaciones (`InscripcionDeleteView` invoca `InscripcionService.eliminar()` en `form_valid()`).
- [x] **III. Integridad de Dominio y Validación Defensiva**: Las invariantes, normalización y prevención de duplicados/conflictos viven en `eventos/services.py` lanzando `ValidationError` (eventos pasados, duplicados activos, reactivación de canceladas, cupo máximo, unicidad de número de inscripción, protección al reducir `cupo_maximo`).
- [x] **IV. Verificación Automatizada y Puertas de Calidad**: Se planifican pruebas para Repository, Service y View en `eventos/tests.py` cubriendo US1–US4 y todos los casos borde junto con `check`, `makemigrations --check --dry-run`, `test` y `flake8`.
- [x] **V. Portabilidad y Docker**: Las migraciones usan exclusivamente primitivas estándar de Django ORM (compatibles con SQLite y PostgreSQL 15) sin cambios que rompan `Dockerfile` ni `requirements.txt`.
- [x] **VI. SDD y Aislamiento por Rama**: Todo el trabajo permanece acotado a la rama `001-gestion-inscripciones` y preserva compatibilidad con `Deporte`, `Participante` y `Evento` (incluyendo delegación de `EventoService.inscribir_participante` y `desinscribir_participante`).

*Post-Phase 1 Re-Check*: Todos los gates continúan aprobados tras definir `data-model.md` y `contracts/routes-and-services.md`. No existen violaciones que requieran justificación.

## Project Structure

### Documentation (this feature)

```text
specs/001-gestion-inscripciones/
├── plan.md                              # Este archivo (/speckit-plan)
├── research.md                          # Decisiones técnicas (Phase 0)
├── data-model.md                        # Modelos, restricciones y transiciones (Phase 1)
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
├── models.py                            # [MOD] Evento.cupo_maximo, EventoParticipante.estado/observaciones/constraints
├── migrations/
│   └── 0002_*.py                        # [NEW] Migración de esquema para Evento y EventoParticipante
├── repositories.py                      # [MOD] InscripcionRepository + soporte cupo_maximo en EventoRepository
├── services.py                          # [MOD] InscripcionService + validación cupo_maximo/delegación en EventoService
├── forms.py                             # [MOD] EventoForm (cupo_maximo), InscripcionForm, InscripcionRapidaForm
├── views.py                             # [MOD] Vistas CRUD/acciones de Inscripción + contexto actualizado en Evento/Participante/Home
├── urls.py                              # [MOD] 8 rutas de inscripciones y acciones rápidas en eventos
├── admin.py                             # [MOD] EventoAdmin (cupo_maximo) y EventoParticipanteAdmin (estado, observaciones)
├── tests.py                             # [MOD] Pruebas unitarias e integración (Repository, Service, Views)
└── templates/eventos/
    ├── base.html                        # [MOD] Menú desplegable "Inscripciones"
    ├── home.html                        # [MOD] Tarjeta de total de inscripciones activas
    ├── crear_evento.html                # [MOD] Campo cupo_maximo
    ├── lista_eventos.html               # [MOD] Columna de inscritos activos / cupo disponible
    ├── detalle_evento.html              # [MOD] Cupo, formulario rápido de inscripción y tabla con estados/acciones
    ├── detalle_participante.html        # [MOD] Número y estado de inscripción por evento
    ├── lista_inscripciones.html         # [NEW] Listado centralizado con filtros (evento, participante, estado)
    ├── crear_inscripcion.html           # [NEW] Formulario de creación/edición de inscripción
    ├── detalle_inscripcion.html         # [NEW] Ficha de detalle de inscripción con acciones de estado
    └── eliminar_inscripcion.html        # [NEW] Confirmación de desinscripción
```

**Structure Decision**: Se mantiene el monolito Django existente con la aplicación `eventos/` organizada por archivos de capa (`models.py`, `repositories.py`, `services.py`, `forms.py`, `views.py`, `urls.py`, `admin.py`, `templates/eventos/`, `tests.py`), tal como definen `Arquitectura.md` y `GuiaEstudiante.md`.

## Complexity Tracking

> Sin violaciones a la Constitución; no se requieren excepciones.
