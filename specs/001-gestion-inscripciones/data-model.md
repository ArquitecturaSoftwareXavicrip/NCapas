# Data Model: Gestión de Inscripciones a Eventos

**Feature**: `001-gestion-inscripciones`  
**Date**: 2026-12-15

## Entidades Modificadas

### 1. `Evento` (`eventos/models.py`)

Se agrega un campo opcional para control de aforo sin romper registros existentes:

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `cupo_maximo` | `PositiveIntegerField` | `blank=True, null=True` | Capacidad máxima de inscripciones activas (`PENDIENTE` + `CONFIRMADA`). `None` significa "Sin límite". |

**Reglas de validación (Capa de Servicio y Formulario)**:
- Si `cupo_maximo` se proporciona, DEBE ser un entero `>= 1`.
- Al actualizar un evento, si `cupo_maximo` no es `None`, DEBE cumplirse `cupo_maximo >= inscritos_activos`.

**Propiedades derivadas de lectura (conveniencia para templates, sin mutación)**:
- `inscritos_activos`: evalúa sobre `self.inscripciones.all()` en Python filtrando `estado in EventoParticipante.ESTADOS_ACTIVOS` (evitando consultas N+1 cuando `EventoRepository.get_all()` aplica `prefetch_related('inscripciones__participante')`).
- `cupos_disponibles`: `None` si `cupo_maximo is None`, si no `max(cupo_maximo - inscritos_activos, 0)`.
- `esta_lleno`: `bool` (`cupo_maximo is not None and inscritos_activos >= cupo_maximo`).
- `es_pasado`: `bool` (`fecha < timezone.now()`).

---

### 2. `EventoParticipante` (`eventos/models.py`)

Representa la entidad de dominio **Inscripción**. Se amplía conservando su tabla y relación `ManyToManyField` en `Evento`:

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `evento` | `ForeignKey(Evento)` | `on_delete=CASCADE, related_name='inscripciones'` | Evento deportivo al que pertenece la inscripción. |
| `participante` | `ForeignKey(Participante)` | `on_delete=CASCADE, related_name='inscripciones'` | Participante inscrito. |
| `fecha_inscripcion` | `DateTimeField` | `auto_now_add=True` | Fecha y hora de registro inicial. |
| `numero_inscripcion` | `CharField(max_length=50)` | `blank=True, null=True` | Código único dentro del evento (manual o autogenerado `INS-<evento_id>-<NNN>`). |
| `estado` | `CharField(max_length=20)` | `choices=ESTADOS, default='CONFIRMADA'` | Estado del ciclo de vida: `PENDIENTE`, `CONFIRMADA`, `CANCELADA`. |
| `observaciones` | `TextField` | `blank=True, null=True` | Notas operativas opcionales. |

**Constantes de estado en el modelo**:
- `ESTADO_PENDIENTE = 'PENDIENTE'` ("Pendiente")
- `ESTADO_CONFIRMADA = 'CONFIRMADA'` ("Confirmada")
- `ESTADO_CANCELADA = 'CANCELADA'` ("Cancelada")
- `ESTADOS_ACTIVOS = (ESTADO_PENDIENTE, ESTADO_CONFIRMADA)`

**Restricciones de integridad (`Meta`)**:
- `unique_together = ['evento', 'participante']` (ya existente; garantiza máximo un registro por par evento-participante).
- `constraints`:
  - `UniqueConstraint(fields=['evento', 'numero_inscripcion'], condition=Q(numero_inscripcion__isnull=False) & ~Q(numero_inscripcion=''), name='unique_numero_inscripcion_por_evento')`.
- `ordering = ['-fecha_inscripcion']`.

---

## Diagrama de Transiciones de Estado (`EventoParticipante.estado`)

Solo permitido cuando `evento.fecha >= timezone.now()` (evento vigente):

```text
                ┌──────────────────────────────┐
                │   [Creación de Inscripción]  │
                └──────┬────────────────┬──────┘
                       │                │
         (form completo│                │(acción rápida o
          opc. Pend.)  ▼                ▼ form default)
                 ┌───────────┐    ┌────────────┐
                 │ PENDIENTE │───▶│ CONFIRMADA │
                 └─────┬─────┘◀───┴─────┬──────┘
                       │   ▲       ▲    │
             (cancelar)│   │(react.│    │(cancelar)
                       │   │ si hay│    │
                       ▼   │ cupo) │    ▼
                 ┌─────────┴───────┴────────┐
                 │        CANCELADA         │
                 │   (NO ocupa cupo)        │
                 └──────────────────────────┘
```

**Invariantes de transición**:
1. Ninguna transición ni eliminación está permitida si `evento.fecha < timezone.now()`.
2. Pasar de `CANCELADA` a `PENDIENTE` o `CONFIRMADA` (ya sea mediante edición, cambio de estado o reinscripción) exige validar previamente que `evento.cupo_maximo is None` o `inscritos_activos < evento.cupo_maximo`.
3. Pasar de `PENDIENTE` ↔ `CONFIRMADA` mantiene constante el conteo de cupos ocupados.
4. Pasar de `PENDIENTE` o `CONFIRMADA` → `CANCELADA` (o eliminar la inscripción) libera inmediatamente 1 cupo.

## Migración esperada

- `eventos/migrations/0002_inscripciones_cupo_estado.py` (generada con `python manage.py makemigrations`):
  - AddField `Evento.cupo_maximo`
  - AddField `EventoParticipante.estado` (default `'CONFIRMADA'`)
  - AddField `EventoParticipante.observaciones`
  - AlterField `EventoParticipante.evento` (`related_name='inscripciones'`)
  - AlterField `EventoParticipante.participante` (`related_name='inscripciones'`)
  - AddConstraint `unique_numero_inscripcion_por_evento`
