# Data Model: Gestión de Categorías por Evento

**Feature**: `003-categorias-evento`  
**Date**: 2026-12-15

## Entidad Nueva: `CategoriaEvento` (`eventos/models.py`)

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `evento` | `ForeignKey(Evento)` | `on_delete=CASCADE, related_name='categorias'`, obligatorio | Evento deportivo al que pertenece la categoría. |
| `nombre` | `CharField(max_length=100)` | obligatorio, único por `evento` insensible a mayúsculas en servicio (`unique_together = ['evento', 'nombre']`) | Nombre de la categoría (ej. "Sub-18 Masculino"). |
| `genero` | `CharField(max_length=20)` | `choices=GENEROS`, `default='MIXTO'` | Género habilitado: `MIXTO`, `MASCULINO`, `FEMENINO`. |
| `edad_minima` | `PositiveIntegerField` | `blank=True, null=True`, validado `>= 1` | Edad mínima opcional. |
| `edad_maxima` | `PositiveIntegerField` | `blank=True, null=True`, validado `>= 1` y `>= edad_minima` | Edad máxima opcional. |
| `cupo_maximo` | `PositiveIntegerField` | `blank=True, null=True`, validado `>= 1` y `>= inscritos_activos` | Cupo máximo opcional dentro de la categoría. |
| `descripcion` | `TextField` | `blank=True, null=True` | Descripción opcional de reglas o criterios de la categoría. |
| `fecha_creacion` | `DateTimeField` | `auto_now_add=True` | Marca temporal de registro. |

**Constantes de `CategoriaEvento`**:
- `GENERO_MIXTO = 'MIXTO'` ("Mixto")
- `GENERO_MASCULINO = 'MASCULINO'` ("Masculino")
- `GENERO_FEMENINO = 'FEMENINO'` ("Femenino")
- `GENEROS = [(GENERO_MIXTO, 'Mixto'), (GENERO_MASCULINO, 'Masculino'), (GENERO_FEMENINO, 'Femenino')]`

**Propiedades derivadas de lectura (aprovechan `prefetch_related('inscripciones')` sin N+1)**:
- `inscritos_activos`: `sum(1 for i in self.inscripciones.all() if i.estado in EventoParticipante.ESTADOS_ACTIVOS)`.
- `cupos_disponibles`: `None` si `cupo_maximo is None`, si no `max(cupo_maximo - inscritos_activos, 0)`.
- `esta_llena`: `bool` (`cupo_maximo is not None and inscritos_activos >= cupo_maximo`).
- `rango_edad_display`: texto legible (`"{min} - {max} años"`, `"Desde {min} años"`, `"Hasta {max} años"` o `"Libre"`).

**Meta**:
- `verbose_name = "Categoría de Evento"`, `verbose_name_plural = "Categorías de Evento"`, `unique_together = ['evento', 'nombre']`, `ordering = ['evento', 'nombre']`.

---

## Entidad Modificada: `EventoParticipante` (`eventos/models.py`)

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `categoria` | `ForeignKey(CategoriaEvento)` | `on_delete=models.PROTECT`, `related_name='inscripciones'`, `blank=True, null=True` | Categoría competitiva opcional dentro del mismo evento. |

**Invariantes de Dominio (Capa de Negocio)**:
1. `CategoriaEvento.nombre` único case-insensitive dentro de `evento` (`get_by_evento_y_nombre_ci`).
2. `CategoriaEvento.edad_minima >= 1`, `CategoriaEvento.edad_maxima >= 1`, y si ambos existen `edad_maxima >= edad_minima`.
3. Prohibido crear, editar o eliminar categorías si `evento.fecha < timezone.now()`.
4. Prohibido eliminar una `CategoriaEvento` si `InscripcionRepository.get_by_categoria(categoria_id).exists()`.
5. Si `evento.cupo_maximo is not None`, la suma de `cupo_maximo` de las categorías del evento con cupo definido DEBE ser `<= evento.cupo_maximo`.
6. Si `categoria.cupo_maximo is not None`, al editarla DEBE cumplirse `cupo_maximo >= inscritos_activos` de esa categoría.
7. En `EventoParticipante`: si `categoria_id is not None`, DEBE cumplirse `categoria.evento_id == evento_id` y, si queda activa (`PENDIENTE`/`CONFIRMADA`) y `categoria.cupo_maximo is not None`, los inscritos activos en esa categoría (excluyendo la propia inscripción) deben ser `< categoria.cupo_maximo`.

## Migración esperada

- `eventos/migrations/0004_categoria_evento_y_inscripcion.py`:
  - CreateModel `CategoriaEvento`
  - AddField `EventoParticipante.categoria` (`ForeignKey(CategoriaEvento, on_delete=PROTECT, null=True, blank=True, related_name='inscripciones')`)
