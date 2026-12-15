# Contracts: Rutas Web, Formularios, Servicios y Repositorios

**Feature**: `002-sedes-escenarios`  
**Date**: 2026-12-15

## 1. Contrato de Rutas HTTP (`eventos/urls.py`, `app_name = 'eventos'`)

| Nombre de URL | Patrón | Métodos | Vista (CBV) | Propósito y Redirección |
|---------------|--------|---------|-------------|-------------------------|
| `lista_sedes` | `sedes/` | GET | `SedeListView` | Listado con filtros `?ciudad=<texto>&tipo=<TIPO>&disponible=<1|0>` |
| `crear_sede` | `sedes/crear/` | GET, POST | `SedeCreateView` | Crear sede; tras éxito redirige a `eventos:lista_sedes` |
| `detalle_sede` | `sedes/<int:pk>/` | GET | `SedeDetailView` | Detalle de sede + tabla de eventos programados en ella |
| `editar_sede` | `sedes/<int:pk>/editar/` | GET, POST | `SedeUpdateView` | Editar sede; tras éxito redirige a `eventos:detalle_sede` |
| `eliminar_sede` | `sedes/<int:pk>/eliminar/` | GET, POST | `SedeDeleteView` | Confirmación y eliminación vía `form_valid()` -> `SedeService.eliminar()`; tras éxito redirige a `eventos:lista_sedes` (o a `eventos:detalle_sede` ante error) |

## 2. Contrato de Capa de Presentación (`eventos/forms.py` y Templates)

### Formularios
- **`SedeForm`** (`ModelForm` sobre `Sede`):
  - Campos: `['nombre', 'tipo', 'ciudad', 'direccion', 'capacidad', 'disponible', 'observaciones']`.
  - Sobrescribe `validate_unique(self)` como no-op para que la unicidad case-insensitive se valide en `SedeService` con mensajes consistentes en español (Principios I y III).
  - Validación de formato únicamente (`strip()` en textos y `capacidad >= 1` si se ingresa).
- **`EventoForm`** (actualizado):
  - Añade campo opcional `sede` (`Select`, `required=False`, `empty_label='Sin sede asignada'`).
  - En creación muestra sedes disponibles (`Sede.objects.filter(disponible=True).order_by('nombre')`); en edición incluye además `instance.sede` si la sede actual fue marcada no disponible (`Q(disponible=True) | Q(pk=instance.sede_id)`).
  - Campo `lugar` pasa a `required=False` a nivel de campo, validando en `clean()` que exista al menos `lugar` (no vacío) o `sede`.

### Templates nuevos (4) y actualizados (5) (`eventos/templates/eventos/`)
- **Nuevos (4)**:
  - `lista_sedes.html`: formulario GET de filtros (`ciudad`, `tipo`, `disponible`), tabla con Nombre, Tipo, Ciudad, Capacidad, Disponibilidad (badge), Total Eventos y Acciones (`Ver`, `Editar`, `Eliminar`).
  - `crear_sede.html`: formulario para crear/editar sede (en edición cancela a `detalle_sede`, en creación a `lista_sedes`).
  - `detalle_sede.html`: tarjeta con información completa, acciones (`Editar`, `Eliminar`, `Volver a Sedes`) y tabla de eventos programados en la sede con enlace a cada evento.
  - `eliminar_sede.html`: confirmación de eliminación con botón Cancelar hacia `detalle_sede`.
- **Actualizados (5)**:
  - `base.html`: agrega dropdown **Sedes** (`Listar`, `Crear`) en la barra de navegación.
  - `home.html`: agrega tarjeta **Sedes Disponibles** (`total_sedes_disponibles`) junto a Deportes, Eventos, Participantes e Inscripciones Activas.
  - `crear_evento.html`: agrega campo `sede` y texto de ayuda en `lugar` indicando que es opcional si se selecciona una sede.
  - `lista_eventos.html`: muestra `Sede` (con enlace a `detalle_sede`) cuando existe junto a `Lugar`.
  - `detalle_evento.html`: muestra ficha resumida de `Sede` (nombre con enlace, tipo, ciudad y capacidad) cuando el evento tiene sede asignada.

## 3. Contrato de Capa de Lógica de Negocio (`eventos/services.py`)

### `SedeService`
- `obtener_todas() -> QuerySet[Sede]`
- `obtener_disponibles() -> QuerySet[Sede]`
- `obtener_filtradas(ciudad: str = None, tipo: str = None, disponible: Optional[bool] = None) -> QuerySet[Sede]`
- `obtener_por_id(sede_id: int) -> Optional[Sede]`
- `contar_disponibles() -> int`
- `crear(nombre: str, tipo: str, ciudad: str, direccion: str, capacidad: int = None, disponible: bool = True, observaciones: str = None) -> Sede`
- `actualizar(sede_id: int, nombre: str = None, tipo: str = None, ciudad: str = None, direccion: str = None, capacidad: int = None, actualizar_capacidad: bool = False, disponible: bool = None, observaciones: str = None, actualizar_observaciones: bool = False) -> Sede`
- `eliminar(sede_id: int) -> bool`

### Ampliaciones a `EventoService`
- `obtener_por_sede(sede_id: int) -> QuerySet[Evento]`
- `crear(..., sede_id: int = None) -> Evento`:
  - Valida sede existente y `disponible == True`, `cupo_maximo <= sede.capacidad` (cuando ambos existen) y ausencia de conflicto `(sede_id, fecha)`.
  - Si `lugar` llega vacío/espacios y hay `sede`, autocompleta `lugar = sede.nombre`.
- `actualizar(..., sede_id: int = None, actualizar_sede: bool = False) -> Evento`:
  - Evalúa sede, fecha y cupo efectivos; exige `sede.disponible == True` si la sede cambió; valida `cupo_maximo <= sede.capacidad` y ausencia de conflicto `(sede_id, fecha)` excluyendo `evento_id`.
  - Si `lugar` llega vacío/espacios y hay sede efectiva, autocompleta `lugar = sede.nombre`.

## 4. Contrato de Capa de Acceso a Datos (`eventos/repositories.py`)

### `SedeRepository`
- `get_all() -> QuerySet[Sede]` (`prefetch_related('eventos')`)
- `get_disponibles() -> QuerySet[Sede]`
- `get_filtradas(ciudad=None, tipo=None, disponible=None) -> QuerySet[Sede]`
- `get_by_id(sede_id: int) -> Optional[Sede]` (`prefetch_related('eventos__deporte')`)
- `get_by_nombre_ci(nombre: str, exclude_id: int = None) -> Optional[Sede]`
- `count_disponibles() -> int`
- `create(...) -> Sede`
- `update(...) -> Sede`
- `delete(sede_id: int) -> bool`

### Ampliaciones a `EventoRepository`
- `select_related('deporte', 'sede')` en consultas de eventos.
- `get_by_sede(sede_id: int) -> QuerySet[Evento]`
- `get_futuros_by_sede(sede_id: int) -> QuerySet[Evento]` (`prefetch_related('inscripciones')`)
- `existe_conflicto_sede_fecha(sede_id: int, fecha, exclude_id: int = None) -> bool`
- `create(..., sede_id: int = None)` y `update(..., sede_id: int = None, actualizar_sede: bool = False)`
