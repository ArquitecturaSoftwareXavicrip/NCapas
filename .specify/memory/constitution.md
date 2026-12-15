<!--
Sync Impact Report
- Version change: template (unversioned) → 1.0.0
- Modified principles: N/A (initial ratification)
- Added sections:
  - Core Principles (I–VI)
  - Restricciones Técnicas y Estándares de Stack
  - Flujo de Desarrollo y Puertas de Calidad
  - Governance
- Removed sections: None
- Templates requiring updates:
  - ✅ updated: .specify/templates/plan-template.md (Constitution Check gates aligned to N-Layer + 9-step + CI/Docker)
  - ✅ verified: .specify/templates/spec-template.md (compatible without structural changes)
  - ✅ updated: .specify/templates/tasks-template.md (Django N-Layer path conventions and testing requirement)
  - ✅ verified: README.md, Arquitectura.md, GuiaEstudiante.md (aligned as architectural baseline)
- Follow-up TODOs: None
-->

# Sistema de Eventos Deportivos Constitution

## Core Principles

### I. Arquitectura N-Capas Estricta (NO NEGOCIABLE)
Toda funcionalidad DEBE respetar la separación estricta en 3 capas combinada con el patrón MVC de Django:
- **Capa de Presentación** (`eventos/views.py`, `eventos/forms.py`, `eventos/urls.py`, `eventos/templates/eventos/`): recibe peticiones HTTP, valida únicamente formato y estructura de entrada, delega la lógica a servicios y renderiza templates HTML. PROHIBIDO ejecutar lógica de negocio o mutaciones directas al ORM desde vistas.
- **Capa de Lógica de Negocio** (`eventos/services.py`): centraliza el 100% de reglas de negocio, validaciones de dominio, normalización de datos y coordinación entre repositorios, lanzando `django.core.exceptions.ValidationError` ante incumplimientos. PROHIBIDO acoplar servicios a objetos HTTP/Presentación (`request`, `messages`, `redirect`, formularios).
- **Capa de Acceso a Datos** (`eventos/models.py`, `eventos/repositories.py`): define entidades/relaciones ORM y abstrae consultas y operaciones CRUD en clases `*Repository`, aplicando optimizaciones de consulta (`select_related`, `prefetch_related`). PROHIBIDO alojar reglas de negocio de dominio en repositorios.
- **Flujo obligatorio**: `Usuario → View (Controller) → Form → Service → Repository → Model → Base de Datos`.

*Justificación*: Mantiene bajo acoplamiento, alta cohesión, reutilización y testabilidad independiente por capa conforme a `Arquitectura.md`.

### II. Flujo Estándar de Extensión en 9 Pasos
Todo nuevo componente o entidad funcional DEBE implementarse respetando el orden secuencial establecido en `GuiaEstudiante.md`:
1. `Model` (`eventos/models.py`) + migraciones (`makemigrations` y `migrate`).
2. `Repository` (`eventos/repositories.py`).
3. `Service` (`eventos/services.py`).
4. `Form` (`eventos/forms.py`).
5. `Views` (`eventos/views.py`).
6. `URLs` (`eventos/urls.py`).
7. `Templates` (`eventos/templates/eventos/`, extendiendo `eventos/base.html` con Bootstrap 5.3).
8. `Admin` (`eventos/admin.py`).
9. `Navegación` (`eventos/templates/eventos/base.html`) y métricas en `home` cuando corresponda.

En Django 4.2+, las vistas de eliminación (`DeleteView`) DEBEN invocar al servicio correspondiente desde `form_valid()` (asegurando que la petición `POST` pase por las validaciones de negocio) y nunca ejecutar eliminaciones directas por ORM que omitan reglas del servicio.

### III. Integridad de Dominio y Validación Defensiva
Toda operación de creación, edición, eliminación o vinculación DEBE validar sus invariantes en la Capa de Negocio (`eventos/services.py`), con independencia de las validaciones de formato en formularios.
- Se DEBE proteger la integridad referencial antes de eliminar entidades con registros dependientes.
- Se DEBEN impedir duplicados, fechas pasadas cuando la regla lo prohíba, cupos/aforos excedidos o asignaciones conflictivas.
- Los campos de texto DEBEN normalizarse (`.strip()`, correos en minúsculas) antes de persistirse.
- Las excepciones `ValidationError` DEBEN traducirse en mensajes claros en español mediante `django.contrib.messages` en la capa de presentación, sin exponer trazas internas.

### IV. Verificación Automatizada y Puertas de Calidad
Toda funcionalidad DEBE incluir pruebas automatizadas con el framework de pruebas de Django (`eventos/tests.py` o paquete `eventos/tests/`) cubriendo las tres capas:
- **Repositorios**: CRUD, filtros y relaciones.
- **Servicios**: flujos exitosos y cada regla de negocio negativa (`ValidationError`).
- **Presentación**: vistas HTTP clave (listado, creación, detalle, edición, eliminación y manejo de errores).

Antes de dar por concluida cualquier rama, DEBEN ejecutarse y aprobarse sin errores:
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test`
- Revisión de estilo compatible con `.github/workflows/ci.yml` (`flake8` sin errores críticos `E9,F63,F7,F82` y longitud máxima de línea de 127 caracteres).

### V. Portabilidad, Configuración por Entorno y Despliegue en Docker
El sistema DEBE ser ejecutable tanto en desarrollo local (SQLite por defecto) como en contenedores mediante `Dockerfile` y `docker-compose.yml` con soporte configurable para PostgreSQL 15 mediante variables de entorno (`DEBUG`, `SECRET_KEY`, `ALLOWED_HOSTS`, `DB_ENGINE`/`DB_NAME`/`DB_USER`/`DB_PASSWORD`/`DB_HOST`/`DB_PORT`).
- El proyecto DEBE mantener `.dockerignore` actualizado y migraciones limpias e idempotentes para despliegue en contenedor.
- Las dependencias en `requirements.txt` DEBEN mantenerse explícitas, mínimas y compatibles con Python 3.9+/3.10 y Django 4.2.x.

### VI. Desarrollo Guiado por Especificaciones (SDD) y Aislamiento por Rama
Cada funcionalidad del roadmap (Inscripciones, Sedes/Escenarios deportivos, Categorías por evento, Equipos/Clubes, Árbitros/Jueces y despliegue en Docker) DEBE desarrollarse en una rama Git dedicada siguiendo el ciclo Spec Kit:
`specify → clarify (si aplica) → plan → tasks → analyze → implement`.
- Ninguna implementación DEBE iniciar sin especificación (`spec.md`), plan técnico (`plan.md`) verificado contra esta Constitución y lista de tareas (`tasks.md`).
- Cada rama DEBE limitarse al alcance de su funcionalidad y preservar la compatibilidad con las entidades, rutas y pruebas existentes.

## Restricciones Técnicas y Estándares de Stack

- **Lenguaje y Framework**: Python 3.9+ (imagen Docker `python:3.10-slim`) y Django 4.2.27.
- **Interfaz de Usuario**: Templates Django con HTML5, CSS3 (`static/css/style.css`) y Bootstrap 5.3, siguiendo la convención visual existente en `eventos/templates/eventos/`.
- **Persistencia**: SQLite para desarrollo local y pruebas rápidas; PostgreSQL 15-alpine en despliegue Docker Compose.
- **Idioma y Localización**: Interfaz, mensajes de validación, nombres visibles (`verbose_name`), documentación y especificaciones en español (`LANGUAGE_CODE = 'es-es'`, `TIME_ZONE = 'America/Guayaquil'`, `USE_TZ = True`).
- **Compatibilidad CI**: Todo cambio DEBE mantenerse compatible con los jobs de `.github/workflows/ci.yml` (lint, test, migrations, security, build).

## Flujo de Desarrollo y Puertas de Calidad

1. **Rama por funcionalidad**: Crear una rama dedicada desde `main` antes de iniciar cada funcionalidad (`###-nombre-funcionalidad`).
2. **Especificación y Planificación**: Generar `specs/<rama>/spec.md`, `plan.md` (con `Constitution Check` completo), `data-model.md` y `tasks.md`.
3. **Implementación por capas**: Ejecutar las tareas respetando el orden Model → Repository → Service → Form → View → URL → Template → Admin → Navegación → Pruebas.
4. **Verificación previa al cierre**: Validar migraciones, pruebas unitarias/integración, `manage.py check`, lint y, cuando aplique, construcción y arranque en Docker.
5. **Documentación viva**: Actualizar `README.md` o `GuiaEstudiante.md` cuando una funcionalidad incorpore nuevos módulos o cambios de despliegue.

## Governance

Esta Constitución prevalece sobre prácticas informales o decisiones ad-hoc en todo el repositorio.
- **Procedimiento de enmienda**: Cualquier cambio a los principios requiere actualización explícita de `.specify/memory/constitution.md`, actualización del informe de impacto (Sync Impact Report) y verificación de coherencia en `.specify/templates/`.
- **Política de versionado** (SemVer):
  - `MAJOR`: Eliminación o redefinición incompatible de principios o reglas de gobernanza.
  - `MINOR`: Adición de nuevos principios, secciones o expansión sustancial de lineamientos.
  - `PATCH`: Aclaraciones, correcciones de redacción o ajustes menores sin cambio semántico.
- **Cumplimiento**: Todo `plan.md` DEBE evaluar explícitamente el cumplimiento de los principios I–VI en su sección `Constitution Check`; cualquier desviación requiere justificación en `Complexity Tracking`. Las referencias operativas de arquitectura y extensión se mantienen en `Arquitectura.md` y `GuiaEstudiante.md`.

**Version**: 1.0.0 | **Ratified**: 2026-12-15 | **Last Amended**: 2026-12-15
