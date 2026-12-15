# Contracts: Rutas Web, Formularios, Servicios y Repositorios

**Feature**: `004-equipos-clubes`  
**Date**: 2026-12-15

## 1. Contrato de Rutas HTTP (`eventos/urls.py`, `app_name = 'eventos'`)

| Nombre de URL | Patrón | Métodos | Vista | Propósito y Redirección |
|---------------|--------|---------|-------|-------------------------|
| `lista_equipos` | `equipos/` | GET | `EquipoListView` | Listado centralizado con filtros `?deporte=<id>&ciudad=<txt>&activo=<1\|0>` |
| `crear_equipo` | `equipos/crear/` | GET, POST | `EquipoCreateView` | Crear equipo; tras éxito redirige a `eventos:lista_equipos` |
| `detalle_equipo` | `equipos/<int:pk>/` | GET | `EquipoDetailView` | Detalle de equipo + formulario rápido de miembros + tabla de miembros e inscripciones |
| `editar_equipo` | `equipos/<int:pk>/editar/` | GET, POST | `EquipoUpdateView` | Editar equipo; tras éxito redirige a `eventos:detalle_equipo` |
| `eliminar_equipo` | `equipos/<int:pk>/eliminar/` | GET, POST | `EquipoDeleteView` | Confirmación y eliminación vía `form_valid()` -> `EquipoService.eliminar()`; redirige a `eventos:lista_equipos` (o `eventos:detalle_equipo` ante error) |
| `agregar_miembro_equipo` | `equipos/<int:pk>/miembros/agregar/` | POST | `equipo_agregar_miembro` | Afilia un participante al equipo vía `EquipoService.agregar_miembro()`; redirige a `eventos:detalle_equipo` |
| `remover_miembro_equipo` | `equipos/<int:pk>/miembros/<int:participante_id>/remover/` | POST | `equipo_remover_miembro` | Desvincula un participante del equipo vía `EquipoService.remover_miembro()`; redirige a `eventos:detalle_equipo` |

## 2. Contrato de Capa de Presentación (`eventos/forms.py` y Templates)

### Formularios
- **`EquipoForm`** (`ModelForm` sobre `Equipo`):
  - Campos: `['nombre', 'sigla', 'deporte', 'ciudad', 'entrenador', 'activo', 'descripcion']`.
  - Sobrescribe `validate_unique(self)` como no-op (unicidad validada en `EquipoService`).
  - Limpieza: `.strip()` en textos obligatorios (`nombre`, `ciudad` no vacíos) y opcionales (`entrenador`, `descripcion`); `sigla` limpia y convertida a `.upper()`.
- **`EquipoMiembroForm`** (`Form`):
  - Campo `participante` (`ModelChoiceField` de participantes sin equipo asignado `Participante.objects.filter(equipo__isnull=True).order_by('apellido', 'nombre')`, `empty_label='Seleccione un participante'`).
- **`ParticipanteForm`** (actualizado):
  - Añade campo opcional `equipo` (`empty_label='Sin equipo'`, `required=False`). En creación filtra `Equipo.objects.filter(activo=True)`; en edición incluye `Q(activo=True) | Q(pk=self.instance.equipo_id)` si ya tenía equipo.
- **`InscripcionForm`** (actualizado):
  - Añade campo opcional `equipo` (`empty_label='Sin equipo (Individual)'`, `required=False`). En creación filtra `Equipo.objects.filter(activo=True)`; en edición filtra equipos del deporte del evento que estén activos o correspondan al equipo actual de la inscripción.
- **`InscripcionRapidaForm`** (actualizado):
  - Acepta parámetros opcionales `evento_id=None, deporte_id=None` en `__init__`; añade campo opcional `equipo` (`empty_label='Sin equipo (Individual)'`, `required=False`) filtrado a `Equipo.objects.filter(activo=True, deporte_id=deporte_id).order_by('nombre')` (o queryset vacío cuando `deporte_id` es `None`).

### Templates nuevos (4) y actualizados (10) (`eventos/templates/eventos/`)
- **Nuevos (4)**:
  - `lista_equipos.html`: filtros GET (`deporte`, `ciudad`, `activo`), tabla con Nombre/Sigla (link), Deporte, Ciudad, Entrenador, Estado (`Activo`/`Inactivo`), Miembros, Inscripciones y Acciones (`Ver`, `Editar`, `Eliminar`).
  - `crear_equipo.html`: formulario para crear/editar equipo.
  - `detalle_equipo.html`: tarjeta de información, acciones (`Editar`, `Eliminar`, `Volver a Equipos`), formulario rápido `Agregar Miembro` (si el equipo está activo), tabla de **Miembros del Equipo** con botón `Remover`, y tabla de **Inscripciones del Equipo**.
  - `eliminar_equipo.html`: pantalla de confirmación con total de miembros e inscripciones asociadas.
- **Actualizados (10)**:
  - `base.html`: agrega dropdown **Equipos** (`Listar`, `Crear`) en la barra de navegación.
  - `home.html`: agrega tarjeta resumen **Equipos Activos** (`total_equipos_activos`) con enlace a `eventos:lista_equipos`.
  - `crear_participante.html`: renderiza el campo opcional `equipo`.
  - `lista_participantes.html`: añade columna **Equipo** con enlace al equipo cuando exista.
  - `detalle_participante.html`: muestra **Equipo** en la tarjeta del participante y columna **Equipo** en su tabla de inscripciones.
  - `crear_inscripcion.html`: renderiza el campo opcional `equipo`.
  - `detalle_evento.html`: añade selector `equipo` en el formulario rápido de inscripción y columna **Equipo** en la tabla de inscripciones.
  - `lista_inscripciones.html`: muestra columna **Equipo**.
  - `detalle_inscripcion.html`: muestra **Equipo** asignado (con enlace a `detalle_equipo`) si existe.
  - `detalle_categoria.html`: muestra columna **Equipo** en la tabla de inscripciones de la categoría.

## 3. Contrato de Capa de Lógica de Negocio (`eventos/services.py`)

### `EquipoService`
- `obtener_todos() -> QuerySet[Equipo]`
- `obtener_activos() -> QuerySet[Equipo]`
- `obtener_activos_por_deporte(deporte_id: int) -> QuerySet[Equipo]`
- `obtener_filtrados(deporte_id: int = None, ciudad: str = None, activo: Optional[bool] = None) -> QuerySet[Equipo]`
- `obtener_por_id(equipo_id: int) -> Optional[Equipo]`
- `contar_activos() -> int`
- `crear(nombre, deporte_id, ciudad, sigla=None, entrenador=None, activo=True, descripcion=None) -> Equipo`
- `actualizar(equipo_id, nombre=None, sigla=None, actualizar_sigla=False, deporte_id=None, ciudad=None, entrenador=None, actualizar_entrenador=False, activo=None, descripcion=None, actualizar_descripcion=False) -> Equipo`
- `eliminar(equipo_id: int) -> bool`
- `agregar_miembro(equipo_id: int, participante_id: int) -> Participante`
- `remover_miembro(equipo_id: int, participante_id: int) -> Participante`

### Ampliaciones a `DeporteService`, `ParticipanteService` e `InscripcionService`
- `DeporteService.eliminar(deporte_id)`: valida además `not EquipoRepository.get_by_deporte(deporte_id).exists()`.
- `ParticipanteService`: añade `obtener_por_equipo(equipo_id)`; `crear(..., equipo_id=None)` y `actualizar(..., equipo_id=None, actualizar_equipo=False)` validan existencia y estado activo si se asigna o cambia el equipo.
- `InscripcionService`: añade `obtener_por_equipo(equipo_id)`; `crear(..., equipo_id=None)` y `actualizar(..., equipo_id=None, actualizar_equipo=False)` validan existencia, `equipo.deporte_id == evento.deporte_id` y `equipo.activo` al asignar o cambiar equipo (o reactivar desde `CANCELADA`).

## 4. Contrato de Capa de Acceso a Datos (`eventos/repositories.py`)

### `EquipoRepository`
- `get_all()`, `get_activos()`, `get_activos_por_deporte(deporte_id)`, `get_by_deporte(deporte_id)`, `get_filtrados(deporte_id=None, ciudad=None, activo=None)`, `get_by_id(equipo_id)`, `get_by_nombre_ci(nombre, exclude_id=None)`, `count_activos() -> int`, `create(...)`, `update(...)`, `delete(equipo_id) -> bool`.

### Ampliaciones a `ParticipanteRepository` e `InscripcionRepository`
- `ParticipanteRepository`: añadir `_base_queryset()` con `select_related('equipo')`, `get_by_equipo(equipo_id)` y soporte `equipo_id`/`actualizar_equipo` en `create(...)` y `update(...)`.
- `InscripcionRepository`: añadir `'equipo'` en `select_related(...)`, `get_by_equipo(equipo_id)` y soporte `equipo_id`/`actualizar_equipo` en `create(...)` y `update(...)`.
