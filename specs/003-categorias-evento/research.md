# Research: Gestión de Categorías por Evento

**Feature**: `003-categorias-evento`  
**Date**: 2026-12-15

## Decision 1: Modelo `CategoriaEvento` y relación opcional `EventoParticipante.categoria`

- **Decision**: Crear el modelo `CategoriaEvento` con `evento = ForeignKey(Evento, on_delete=CASCADE, related_name='categorias')`, `nombre`, `genero`, `edad_minima`, `edad_maxima`, `cupo_maximo`, `descripcion`, `fecha_creacion`; y agregar `EventoParticipante.categoria = ForeignKey(CategoriaEvento, on_delete=models.PROTECT, related_name='inscripciones', blank=True, null=True)`.
- **Rationale**: Mantiene 100% de compatibilidad con inscripciones previas y eventos sin categorías. `on_delete=PROTECT` en `EventoParticipante.categoria` respalda FR-005 (impedir borrar una categoría con inscripciones), mientras que `on_delete=CASCADE` en `CategoriaEvento.evento` permite eliminar eventos completos sin dejar categorías huérfanas.
- **Alternatives considered**:
  - Catálogo global de categorías independientes del evento: rechazado porque el requerimiento especifica "Categorías por evento", donde cada evento define sus divisiones, edades y cupos propios.

## Decision 2: Unicidad `(evento, nombre)` insensible a mayúsculas en Capa de Negocio

- **Decision**: Mantener `unique_together = ['evento', 'nombre']` en `CategoriaEvento.Meta`, sobrescribir `CategoriaEventoForm.validate_unique()` como no-op, y validar unicidad `iexact` dentro del mismo evento en `CategoriaEventoService` mediante `CategoriaEventoRepository.get_by_evento_y_nombre_ci(evento_id, nombre, exclude_id=...)`.
- **Rationale**: Garantiza uniformidad entre SQLite y PostgreSQL y centraliza los mensajes de error en español en `eventos/services.py` (Principios I y III).
- **Alternatives considered**:
  - Confiar únicamente en `unique_together` de BD: rechazado porque permitiría "Sub-18" y "sub-18" en el mismo evento bajo PostgreSQL.

## Decision 3: Coherencia bidireccional de cupos (`CategoriaEvento` ↔ `Evento`)

- **Decision**: En `CategoriaEventoService.crear` y `actualizar`, si `evento.cupo_maximo` está definido, validar que la suma de `cupo_maximo` de todas las categorías del evento (con cupo no nulo) no supere `evento.cupo_maximo`. En `EventoService.actualizar`, al modificar `cupo_maximo`, validar que el nuevo valor no sea menor que `CategoriaEventoRepository.sum_cupos_por_evento(evento_id)`. Además, en `CategoriaEventoService.actualizar`, validar que el nuevo `cupo_maximo` de la categoría no sea menor que `InscripcionRepository.count_activas_por_categoria(categoria_id)`.
- **Rationale**: Garantiza FR-006, FR-007 y FR-008 desde cualquier punto de entrada (creación/edición de categoría o edición de evento).
- **Alternatives considered**:
  - Validar solo al crear categoría: rechazado porque reducir posteriormente `evento.cupo_maximo` rompería la invariante.

## Decision 4: Integración en `InscripcionService` sin conteo duplicado en ediciones

- **Decision**: Al crear, reactivar desde `CANCELADA`, o actualizar una inscripción hacia una `categoria_id` en estado activo (`PENDIENTE` o `CONFIRMADA`), `InscripcionService` valida: (1) `categoria.evento_id == evento_id`, y (2) si `categoria.cupo_maximo is not None`, que `count_activas_por_categoria(categoria_id, exclude_inscripcion_id=...) < categoria.cupo_maximo`.
- **Rationale**: Excluir la propia inscripción permite editar observaciones o número de inscripción de un participante ya activo dentro de una categoría llena sin provocar un falso rechazo de cupo.
- **Alternatives considered**:
  - Bloquear cualquier edición de una inscripción cuya categoría esté llena: rechazado porque impediría corregir observaciones o código de inscripción sin cambiar de categoría ni estado.

## Decision 5: Eliminación segura y consultas optimizadas sin N+1

- **Decision**: `CategoriaEventoDeleteView` ejecuta `CategoriaEventoService.eliminar()` dentro de `form_valid()` (Principio II). `CategoriaEventoRepository` aplica `select_related('evento', 'evento__deporte')` y `prefetch_related('inscripciones')`; `InscripcionRepository` añade `'categoria'` a `select_related('evento', 'evento__deporte', 'participante', 'categoria')`.
- **Rationale**: Evita consultas N+1 en `lista_categorias.html`, `detalle_evento.html` y `lista_inscripciones.html`.
