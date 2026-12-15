# Research & Technical Decisions: Gestión de Equipos / Clubes

**Feature**: `004-equipos-clubes`  
**Date**: 2026-12-15

## Decisiones Técnicas

1. **Integridad referencial con `on_delete=PROTECT` en todas las relaciones de `Equipo`**:
   - Tanto `Equipo.deporte` (`Deporte → Equipo`), como `Participante.equipo` (`Equipo → Participante`) y `EventoParticipante.equipo` (`Equipo → EventoParticipante`) usan `on_delete=models.PROTECT`.
   - En la capa de negocio, `DeporteService.eliminar()` valida `EquipoRepository.get_by_deporte(deporte_id).exists()` y `EquipoService.eliminar()` valida tanto `ParticipanteRepository.get_by_equipo(equipo_id).exists()` como `InscripcionRepository.get_by_equipo(equipo_id).exists()`, emitiendo mensajes de dominio claros en español antes de tocar la base de datos.

2. **Conservación de equipo inactivo al editar sin bloquear otros campos**:
   - Cuando un equipo pasa a `activo=False` después de haber afiliado participantes o participado en inscripciones, el sistema bloquea asignar ese equipo inactivo a nuevos participantes/inscripciones o cambiar otro registro hacia ese equipo inactivo.
   - Sin embargo, si un participante ya tenía `equipo_id == X` o una inscripción ya tenía `equipo_id == X` y se edita sin cambiar `equipo_id`, `ParticipanteService.actualizar()` e `InscripcionService.actualizar()` (salvo reactivación desde `CANCELADA`) permiten guardar los cambios del perfil o de la inscripción sin obligar a borrar el historial del club.
   - En los formularios (`ParticipanteForm`, `InscripcionForm`), al editar una instancia existente cuyo equipo actual está inactivo, el queryset del campo `equipo` incluye `Q(activo=True) | Q(pk=self.instance.equipo_id)` para que el valor actual siga seleccionable en el `<select>`.

3. **Coherencia de deporte entre `Equipo` y `EventoParticipante`**:
   - En `InscripcionService`, siempre que se asigne un equipo (`crear` o `actualizar`), debe cumplirse `equipo.deporte_id == evento.deporte_id`.
   - Adicionalmente, en `EquipoService.actualizar()`, si se intenta cambiar el `deporte_id` de un equipo existente que ya tiene inscripciones en eventos cuyo deporte es diferente al nuevo `deporte_id`, se rechaza la operación para mantener la consistencia histórica.
   - En `InscripcionRapidaForm`, se pasa `deporte_id=self.object.deporte_id` (y `evento_id=self.object.id`) desde `EventoDetailView` y `evento_inscribir_participante` para que el selector muestre únicamente los equipos activos compatibles con el deporte del evento.

4. **Eliminación segura vía `EquipoDeleteView.form_valid()`**:
   - Siguiendo Django 4.2 `DeleteView` y la Constitución (Principio II), `EquipoDeleteView` sobrescribe `form_valid(self, form)` para invocar `EquipoService.eliminar(equipo.pk)`, capturando `ValidationError` y redirigiendo con mensaje de error a `eventos:detalle_equipo`.

5. **Consultas optimizadas sin N+1**:
   - `EquipoRepository._base_queryset()` aplica `select_related('deporte').prefetch_related('miembros', 'inscripciones')`, de modo que `equipo.total_miembros` y `equipo.total_inscripciones` usen `len(self.miembros.all())` y `len(self.inscripciones.all())` sin consultas extra por fila en `lista_equipos.html`.
   - `ParticipanteRepository._base_queryset()` añade `select_related('equipo')`, e `InscripcionRepository._base_queryset()` añade `'equipo'` en su `select_related(...)`.
