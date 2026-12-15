# Research: Gestión de Sedes y Escenarios Deportivos

**Feature**: `002-sedes-escenarios`  
**Date**: 2026-12-15

## Decision 1: Modelo `Sede` y relación opcional `Evento.sede` con `on_delete=PROTECT`

- **Decision**: Crear la entidad `Sede` en `eventos/models.py` (`nombre`, `tipo`, `ciudad`, `direccion`, `capacidad`, `disponible`, `observaciones`, `fecha_creacion`) y agregar `Evento.sede = ForeignKey(Sede, on_delete=models.PROTECT, related_name='eventos', blank=True, null=True)`.
- **Rationale**: `blank=True, null=True` preserva el 100% de retrocompatibilidad con eventos existentes que solo tienen `lugar`. `on_delete=models.PROTECT` refuerza a nivel de base de datos la regla FR-004 (no eliminar sedes con eventos asociados), complementando la validación en `SedeService.eliminar()`.
- **Alternatives considered**:
  - `on_delete=SET_NULL`: rechazado porque permitiría borrar sedes con eventos asociados en contra de FR-004.
  - Reemplazar `Evento.lugar` por `Evento.sede` obligatorio: rechazado porque rompería datos y pruebas existentes de la rama anterior.

## Decision 2: Unicidad insensible a mayúsculas/minúsculas de `Sede.nombre`

- **Decision**: Mantener `unique=True` en `Sede.nombre`, sobrescribir `SedeForm.validate_unique()` como no-op, y validar unicidad insensible a mayúsculas/minúsculas (`nombre__iexact`) en `SedeService.crear` y `SedeService.actualizar` mediante `SedeRepository.get_by_nombre_ci(nombre, exclude_id=...)`.
- **Rationale**: Garantiza uniformidad entre SQLite y PostgreSQL (donde `unique=True` es sensible a mayúsculas) y centraliza los mensajes de error en español en la Capa de Negocio (Principios I y III).
- **Alternatives considered**:
  - Confiar solo en `unique=True` de BD: rechazado porque permitiría "Estadio Olímpico" y "estadio olímpico" como registros distintos.

## Decision 3: Coherencia de aforo (`Evento.cupo_maximo <= Sede.capacidad`) y protección al reducir capacidad

- **Decision**: Validar en `EventoService` que si la sede asignada define `capacidad` y el evento define `cupo_maximo`, se cumpla `cupo_maximo <= sede.capacidad`. Validar en `SedeService.actualizar` contra todos los eventos futuros de la sede que la nueva `capacidad` no sea menor que ningún `evento.cupo_maximo` ni que ningún `evento.inscritos_activos`.
- **Rationale**: Mantiene consistencia bidireccional entre el aforo físico del escenario y los cupos/inscripciones activas de los eventos vigentes (FR-007 y FR-008).
- **Alternatives considered**:
  - Recortar automáticamente el `cupo_maximo` de eventos al reducir la capacidad de una sede: rechazado por provocar cambios silenciosos e inconsistentes con inscripciones ya emitidas.

## Decision 4: Prevención de conflicto horario y edición segura de eventos con sede inactiva

- **Decision**: Validar en `EventoService` mediante `EventoRepository.existe_conflicto_sede_fecha(sede_id, fecha, exclude_id=...)` que no existan dos eventos distintos en la misma sede en exactamente la misma fecha y hora (FR-009). Validar `sede.disponible == True` al crear un evento o al cambiar de sede en una edición, pero permitir editar otros campos de un evento ya vinculado a una sede que fue marcada inactiva posteriormente (manteniendo `instance.sede` en el queryset de `EventoForm` en modo edición).
- **Rationale**: Evita bloqueos operativos cuando una sede se inactiva para nuevos eventos pero un evento ya existente necesita ajustar su descripción o cupo, cumpliendo FR-006 y las suposiciones de `spec.md`.

## Decision 5: Eliminación segura en Django 4.2+ y consultas libres de N+1

- **Decision**: `SedeDeleteView` invoca `SedeService.eliminar()` desde `form_valid()` (Principio II). `SedeRepository.get_all()` y `get_filtradas()` aplican `prefetch_related('eventos')` para que `Sede.total_eventos` evalúe en memoria sin consultas N+1; `EventoRepository` añade `'sede'` a `select_related('deporte', 'sede')`.
- **Rationale**: Cumple los principios I, II y IV de la Constitución y mantiene tiempos de consulta constantes en listados.
