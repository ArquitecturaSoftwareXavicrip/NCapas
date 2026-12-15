# Data Model: Gestión de Equipos / Clubes

**Feature**: `004-equipos-clubes`  
**Date**: 2026-12-15

## Entidad Nueva: `Equipo` (`eventos/models.py`)

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `nombre` | `CharField(max_length=150)` | `unique=True`, obligatorio, único insensible a mayúsculas en servicio | Nombre oficial del equipo o club deportivo. |
| `sigla` | `CharField(max_length=15)` | `blank=True, null=True`, normalizado en mayúsculas en servicio | Sigla o abreviatura del club (ej. `"LDC"`). |
| `deporte` | `ForeignKey(Deporte)` | `on_delete=models.PROTECT, related_name='equipos'`, obligatorio | Deporte principal al que pertenece el equipo. |
| `ciudad` | `CharField(max_length=100)` | obligatorio | Ciudad sede del equipo o club. |
| `entrenador` | `CharField(max_length=150)` | `blank=True, null=True` | Nombre del entrenador o delegado responsable. |
| `activo` | `BooleanField` | `default=True` | Indica si el equipo admite nuevas afiliaciones e inscripciones. |
| `descripcion` | `TextField` | `blank=True, null=True` | Descripción o reseña opcional del club. |
| `fecha_creacion` | `DateTimeField` | `auto_now_add=True` | Marca temporal de registro. |

**Propiedades derivadas de lectura (aprovechan `prefetch_related('miembros', 'inscripciones')` sin N+1)**:
- `total_miembros`: `len(self.miembros.all())` (`int`).
- `total_inscripciones`: `len(self.inscripciones.all())` (`int`).

**Meta**:
- `verbose_name = "Equipo"`, `verbose_name_plural = "Equipos"`, `ordering = ['nombre']`.

---

## Entidades Modificadas (`eventos/models.py`)

### 1. `Participante`

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `equipo` | `ForeignKey(Equipo)` | `on_delete=models.PROTECT`, `related_name='miembros'`, `blank=True, null=True` | Equipo o club al que está afiliado el participante (opcional). |

### 2. `EventoParticipante`

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `equipo` | `ForeignKey(Equipo)` | `on_delete=models.PROTECT`, `related_name='inscripciones'`, `blank=True, null=True` | Equipo o club al que representa el participante en el evento (opcional). |

**Invariantes de Dominio (Capa de Negocio)**:
1. `Equipo.nombre` único case-insensitive en el sistema (`get_by_nombre_ci`).
2. `Equipo.nombre` y `Equipo.ciudad` obligatorios (no vacíos tras `.strip()`); `Equipo.sigla` normalizada con `.strip().upper()` (o `None` si queda vacía).
3. Prohibido eliminar un `Deporte` si `EquipoRepository.get_by_deporte(deporte_id).exists()`.
4. Prohibido eliminar un `Equipo` si `ParticipanteRepository.get_by_equipo(equipo_id).exists()` o `InscripcionRepository.get_by_equipo(equipo_id).exists()`.
5. Al editar un `Equipo`, prohibido cambiar `deporte_id` si existen inscripciones en `InscripcionRepository.get_by_equipo(equipo_id)` cuyo `evento.deporte_id != nuevo_deporte_id`.
6. En `Participante`: si se asigna `equipo_id` al crear, o al editar cambiando a un `equipo_id` distinto del actual, el equipo debe existir y cumplir `equipo.activo is True`.
7. En `EquipoService.agregar_miembro`: el equipo debe existir y estar activo, el participante debe existir, no debe pertenecer ya al mismo equipo y no debe pertenecer a otro equipo distinto sin desvinculación previa.
8. En `EventoParticipante`: si `equipo_id is not None`, el equipo debe existir, cumplir `equipo.deporte_id == evento.deporte_id`, y estar activo cuando se crea, reactiva desde `CANCELADA` o cambia respecto al `equipo_id` anterior de la inscripción.

## Migración esperada

- `eventos/migrations/0005_equipo_y_relaciones.py`:
  - CreateModel `Equipo`
  - AddField `Participante.equipo` (`ForeignKey(Equipo, on_delete=PROTECT, null=True, blank=True, related_name='miembros')`)
  - AddField `EventoParticipante.equipo` (`ForeignKey(Equipo, on_delete=PROTECT, null=True, blank=True, related_name='inscripciones')`)
