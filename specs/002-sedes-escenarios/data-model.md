# Data Model: Gestión de Sedes y Escenarios Deportivos

**Feature**: `002-sedes-escenarios`  
**Date**: 2026-12-15

## Entidad Nueva: `Sede` (`eventos/models.py`)

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `nombre` | `CharField(max_length=150)` | `unique=True`, obligatorio, único insensible a mayúsculas en servicio | Nombre identificador del escenario deportivo. |
| `tipo` | `CharField(max_length=30)` | `choices=TIPOS_ESCENARIO`, `default='CANCHA'` | Tipo de recinto (`ESTADIO`, `COLISEO`, `CANCHA`, `PISCINA`, `PISTA`, `COMPLEJO`, `OTRO`). |
| `ciudad` | `CharField(max_length=100)` | obligatorio, normalizado con `.strip()` | Ciudad donde se ubica la sede. |
| `direccion` | `CharField(max_length=250)` | obligatorio, normalizado con `.strip()` | Dirección física del escenario. |
| `capacidad` | `PositiveIntegerField` | `blank=True, null=True`, validado `>= 1` en servicio y formulario | Aforo máximo opcional del recinto (`None` = sin límite). |
| `disponible` | `BooleanField` | `default=True` | Indica si la sede puede asignarse a nuevos eventos. |
| `observaciones` | `TextField` | `blank=True, null=True` | Notas operativas opcionales sobre el escenario. |
| `fecha_creacion` | `DateTimeField` | `auto_now_add=True` | Marca temporal de registro. |

**Constantes de `Sede`**:
- `TIPO_ESTADIO = 'ESTADIO'` ("Estadio")
- `TIPO_COLISEO = 'COLISEO'` ("Coliseo")
- `TIPO_CANCHA = 'CANCHA'` ("Cancha")
- `TIPO_PISCINA = 'PISCINA'` ("Piscina")
- `TIPO_PISTA = 'PISTA'` ("Pista")
- `TIPO_COMPLEJO = 'COMPLEJO'` ("Complejo Deportivo")
- `TIPO_OTRO = 'OTRO'` ("Otro")

**Propiedad derivada de lectura**:
- `total_eventos`: `len(self.eventos.all())` (aprovecha `prefetch_related('eventos')` en `SedeRepository` evitando consultas N+1).

**Meta**:
- `verbose_name = "Sede"`, `verbose_name_plural = "Sedes"`, `ordering = ['nombre']`.

---

## Entidad Modificada: `Evento` (`eventos/models.py`)

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `sede` | `ForeignKey(Sede)` | `on_delete=models.PROTECT`, `related_name='eventos'`, `blank=True, null=True` | Escenario deportivo opcional donde se realiza el evento. |

**Invariantes entre `Evento` y `Sede` (Capa de Negocio)**:
1. `Sede.nombre` único case-insensitive (`nombre__iexact`) excluyendo la propia sede al editar.
2. `Sede.capacidad` si no es `None`: entero `>= 1` y, al actualizar, `>= max(evento.cupo_maximo o 0, evento.inscritos_activos)` para todo evento futuro de la sede.
3. No se puede eliminar una `Sede` si `EventoRepository.get_by_sede(sede_id).exists()` (respaldado por `on_delete=PROTECT`).
4. Al asignar `Evento.sede` en alta o al cambiar de sede en edición, `sede.disponible` DEBE ser `True`.
5. Si `sede.capacidad is not None` y `evento.cupo_maximo is not None`, DEBE cumplirse `evento.cupo_maximo <= sede.capacidad`.
6. No pueden existir dos eventos distintos con el mismo par `(sede_id, fecha)` cuando `sede_id is not None`.
7. Si `sede_id is not None` y `lugar` llega vacío/espacios, `lugar` se autocompleta con `sede.nombre`.

## Migración esperada

- `eventos/migrations/0003_sede_y_relacion_evento.py`:
  - CreateModel `Sede`
  - AddField `Evento.sede` (`ForeignKey(Sede, on_delete=PROTECT, null=True, blank=True, related_name='eventos')`)
