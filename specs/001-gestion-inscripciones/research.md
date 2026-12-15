# Research: Gestión de Inscripciones a Eventos

**Feature**: `001-gestion-inscripciones`  
**Date**: 2026-12-15

## Decision 1: Evolución del modelo `EventoParticipante` y atributo `cupo_maximo` en `Evento`

- **Decision**: Ampliar el modelo intermedio existente `EventoParticipante` con `estado` (`PENDIENTE`, `CONFIRMADA`, `CANCELADA`, default `CONFIRMADA`), `observaciones` (TextField opcional), `related_name='inscripciones'` en sus `ForeignKey` hacia `Evento` y `Participante`, y una restricción `UniqueConstraint` parcial sobre `(evento, numero_inscripcion)` cuando `numero_inscripcion` no es nulo ni vacío. Añadir `cupo_maximo = PositiveIntegerField(blank=True, null=True)` al modelo `Evento`.
- **Rationale**: Reutiliza la tabla intermedia `EventoParticipante` ya migrada en `0001_initial.py`, mantiene retrocompatibilidad con datos previos (inscripciones existentes pasan a `CONFIRMADA` y eventos existentes quedan con `cupo_maximo=None` equivalente a "Sin límite"), y respalda la unicidad del número de inscripción por evento tanto en servicio como en base de datos.
- **Alternatives considered**:
  - Crear un modelo nuevo `Inscripcion` separado de `EventoParticipante`: rechazado porque duplicaría la relación `Evento ↔ Participante` y rompería `Evento.participantes` (`ManyToManyField(..., through='EventoParticipante')`).
  - Usar `cupo_maximo = 0` para representar "Sin límite": rechazado porque genera ambigüedad con cupo inválido; `NULL` expresa inequívocamente "Sin límite" y permite validar `>= 1` cuando tiene valor.

## Decision 2: `InscripcionRepository` e `InscripcionService` dedicados manteniendo compatibilidad de `EventoService`

- **Decision**: Crear `InscripcionRepository` en `eventos/repositories.py` e `InscripcionService` en `eventos/services.py` como responsables principales del ciclo de vida de inscripciones. Refactorizar `EventoService.inscribir_participante` y `EventoService.desinscribir_participante` para delegar en `InscripcionService`.
- **Rationale**: Respeta el Principio de Responsabilidad Única (SOLID) y la Arquitectura N-Capas estricta (`Arquitectura.md`), evitando engordar `EventoService` con filtros, estados y CRUD completo de inscripciones, sin romper la interfaz pública ya existente de `EventoService`.
- **Alternatives considered**:
  - Mantener toda la lógica dentro de `EventoService` y `EventoRepository`: rechazado por baja cohesión y dificultad de lectura al sumar listado filtrado, edición, cambio de estado y autogeneración de códigos.

## Decision 3: Generación automática y determinística de `numero_inscripcion`

- **Decision**: Cuando el usuario omite `numero_inscripcion` (o ingresa solo espacios), `InscripcionService` genera `INS-{evento_id}-{n:03d}` iniciando en `n = 1` y avanzando hasta el primer código no presente en `InscripcionRepository.get_numeros_por_evento(evento_id)`.
- **Rationale**: Garantiza legibilidad humana, unicidad por evento y ausencia de colisiones incluso si existen códigos manuales previos o eliminaciones de registros.
- **Alternatives considered**:
  - Usar `count() + 1`: rechazado porque puede colisionar tras eliminar una inscripción intermedia o tras ingresar números manuales con el mismo formato.
  - Usar UUID corto aleatorio: rechazado por menor legibilidad para organizadores en listas de asistencia deportivas.

## Decision 4: Reactivación de inscripciones canceladas sin duplicar registros

- **Decision**: Dada la restricción `unique_together = ['evento', 'participante']`, si un organizador intenta inscribir a un participante que ya tiene una inscripción en estado `CANCELADA` para el mismo evento futuro, `InscripcionService.crear` valida cupo disponible y unicidad de número, reactiva ese mismo registro al estado solicitado (default `CONFIRMADA`), actualiza observaciones y retorna el objeto actualizado. Si el registro existente está en `PENDIENTE` o `CONFIRMADA`, lanza `ValidationError`.
- **Rationale**: Cumple FR-005 sin relajar `unique_together` ni generar registros huérfanos o duplicados por `(evento, participante)`.
- **Alternatives considered**:
  - Eliminar `unique_together` y crear múltiples filas históricas por participante/evento: rechazado porque complicaría `Evento.participantes` (`ManyToManyField`) y la consulta de participantes únicos por evento.

## Decision 5: Eliminación segura en Django 4.2+ (`DeleteView.form_valid`)

- **Decision**: En `InscripcionDeleteView` (y en cualquier acción POST de desinscripción desde el detalle de evento), ejecutar `InscripcionService.eliminar(...)` dentro de `form_valid()` (o `post()` en vista de acción específica) capturando `ValidationError` y mostrando `messages.error`.
- **Rationale**: En Django 4.2, `DeleteView.post()` invoca `form_valid()` en lugar de `delete()`. Esto asegura el cumplimiento del Principio II de la Constitución impidiendo eliminaciones directas por ORM que omitan la regla de bloqueo sobre eventos pasados.
- **Alternatives considered**:
  - Sobrescribir `delete()` como en las vistas antiguas: rechazado explícitamente por la Constitución (Principio II) porque Django 4.2 no invoca `delete()` durante `POST`.

## Decision 6: Entorno local de ejecución y pruebas en Linux

- **Decision**: Documentar y utilizar `PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py ...` como comando de respaldo cuando el `venv/` del repositorio tenga el symlink original de macOS, además del comando estándar `python manage.py ...` en entornos con virtualenv Linux activo o dentro del contenedor Docker.
- **Rationale**: Se verificó que `venv/bin/python3` apunta a `/Library/Developer/CommandLineTools/usr/bin/python3` (heredado del repositorio base), mientras que los paquetes pure-Python en `venv/lib/python3.9/site-packages` (`Django 4.2.27`, `asgiref`, `sqlparse`) ejecutan `manage.py check` y pruebas sin errores con el intérprete `python3` del sistema.
- **Alternatives considered**:
  - Sobrescribir o eliminar `venv/` del usuario automáticamente: rechazado para no modificar infraestructura local no versionada fuera del alcance de la rama.
