# Research & Technical Decisions: Gestión de Árbitros / Jueces

**Feature**: `005-arbitros-jueces`  
**Date**: 2026-12-15

## Decisiones Técnicas

1. **Integridad referencial con `on_delete=PROTECT` y `on_delete=CASCADE`**:
   - `Arbitro.deporte` (`Deporte → Arbitro`) y `EventoArbitro.arbitro` (`Arbitro → EventoArbitro`) usan `on_delete=models.PROTECT`.
   - `EventoArbitro.evento` (`Evento → EventoArbitro`) usa `on_delete=models.CASCADE` de modo que, si un evento se elimina, su cuerpo arbitral se limpie sin dejar registros huérfanos, igual que `EventoParticipante.evento` y `CategoriaEvento.evento`.
   - En la capa de negocio, `DeporteService.eliminar()` valida `ArbitroRepository.get_by_deporte(deporte_id).exists()` y `ArbitroService.eliminar()` valida `AsignacionArbitroRepository.get_by_arbitro(arbitro_id).exists()`.

2. **Unicidad insensible a mayúsculas de `email` y `licencia`**:
   - `ArbitroForm` sobrescribe `validate_unique(self)` como no-op (siguiendo el patrón de `SedeForm`, `CategoriaEventoForm` y `EquipoForm`) para que `ArbitroService` realice la verificación `iexact` mediante `get_by_email_ci` y `get_by_licencia_ci`, devolviendo mensajes de dominio uniformes en español.
   - `email` se normaliza en minúsculas y `licencia` en mayúsculas.

3. **Regla de único `Árbitro Principal` y no duplicación en el evento**:
   - La restricción `unique_together = ['evento', 'arbitro']` en `EventoArbitro` y la verificación en `AsignacionArbitroService.asignar()` impiden asignar dos veces al mismo árbitro en un evento.
   - Si `rol == EventoArbitro.ROL_PRINCIPAL`, `AsignacionArbitroRepository.existe_principal_en_evento(evento_id)` garantiza que exista como máximo un `Árbitro Principal` por evento.

4. **Detección de conflicto horario por fecha/hora exacta y conflicto árbitro-participante**:
   - `AsignacionArbitroRepository.existe_conflicto_horario(arbitro_id, fecha, exclude_evento_id=evento_id)` replica el mismo criterio de coincidencia exacta empleado en `EventoRepository.existe_conflicto_sede_fecha`.
   - Para evitar conflicto de imparcialidad, `AsignacionArbitroService.asignar()` revisa las inscripciones activas del evento (`InscripcionRepository.get_by_evento(evento_id)`) y rechaza la asignación si alguna inscripción activa pertenece a un participante cuyo `email.strip().lower()` coincide con `arbitro.email.strip().lower()`. Las inscripciones `CANCELADA` no generan conflicto.

5. **Eliminación segura vía `ArbitroDeleteView.form_valid()` y consultas optimizadas**:
   - `ArbitroDeleteView` sobrescribe `form_valid(self, form)` invocando `ArbitroService.eliminar()`.
   - `ArbitroRepository._base_queryset()` aplica `select_related('deporte').prefetch_related('asignaciones')` para calcular `arbitro.total_asignaciones` sin consultas N+1, y `AsignacionArbitroRepository._base_queryset()` aplica `select_related('evento', 'evento__deporte', 'arbitro', 'arbitro__deporte')`.
