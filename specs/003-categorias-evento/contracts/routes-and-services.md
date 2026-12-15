# Contracts: Rutas Web, Formularios, Servicios y Repositorios

**Feature**: `003-categorias-evento`  
**Date**: 2026-12-15

## 1. Contrato de Rutas HTTP (`eventos/urls.py`, `app_name = 'eventos'`)

| Nombre de URL | Patrón | Métodos | Vista (CBV) | Propósito y Redirección |
|---------------|--------|---------|-------------|-------------------------|
| `lista_categorias` | `categorias/` | GET | `CategoriaEventoListView` | Listado centralizado con filtros `?evento=<id>&genero=<GENERO>` |
| `crear_categoria` | `categorias/crear/` | GET, POST | `CategoriaEventoCreateView` | Crear categoría (acepta `?evento=<id>` inicial); tras éxito redirige a `eventos:detalle_evento` |
| `detalle_categoria` | `categorias/<int:pk>/` | GET | `CategoriaEventoDetailView` | Detalle de categoría + tabla de inscripciones asociadas |
| `editar_categoria` | `categorias/<int:pk>/editar/` | GET, POST | `CategoriaEventoUpdateView` | Editar categoría; tras éxito redirige a `eventos:detalle_categoria` |
| `eliminar_categoria` | `categorias/<int:pk>/eliminar/` | GET, POST | `CategoriaEventoDeleteView` | Confirmación y eliminación vía `form_valid()` -> `CategoriaEventoService.eliminar()`; tras éxito redirige a `eventos:detalle_evento` (o `eventos:detalle_categoria` ante error) |

## 2. Contrato de Capa de Presentación (`eventos/forms.py` y Templates)

### Formularios
- **`CategoriaEventoForm`** (`ModelForm` sobre `CategoriaEvento`):
  - Campos: `['evento', 'nombre', 'genero', 'edad_minima', 'edad_maxima', 'cupo_maximo', 'descripcion']`.
  - Creación: `evento` queryset de eventos futuros ordenados por fecha (si se recibe `initial['evento']` o query `?evento=<id>`, queda preseleccionado).
  - Edición: `evento` incluye `instance.evento` y queda deshabilitado (`disabled = True`).
  - Sobrescribe `validate_unique(self)` como no-op (unicidad validada en `CategoriaEventoService`).
  - Validación de formato: `strip()` en textos, enteros `>= 1` y `edad_maxima >= edad_minima` si ambas se envían.
- **`InscripcionForm`** (actualizado):
  - Añade campo opcional `categoria` (`empty_label='Sin categoría'`, `required=False`).
  - En creación incluye categorías de eventos futuros (ordenadas por evento y nombre); en edición filtra por `evento_id=self.instance.evento_id`.
- **`InscripcionRapidaForm`** (actualizado):
  - Acepta parámetro opcional `evento_id=None` en `__init__`; añade campo opcional `categoria` (`empty_label='Sin categoría'`, `required=False`) filtrado a `CategoriaEvento.objects.filter(evento_id=evento_id).order_by('nombre')` (o queryset vacío cuando `evento_id` es `None`).

### Templates nuevos (4) y actualizados (6) (`eventos/templates/eventos/`)
- **Nuevos (4)**:
  - `lista_categorias.html`: filtros GET (`evento`, `genero`), tabla con Nombre, Evento (link), Género, Rango de Edad, Inscritos / Cupo y Acciones (`Ver`, `Editar`, `Eliminar`).
  - `crear_categoria.html`: formulario para crear/editar categoría (muestra el evento como referencia en edición).
  - `detalle_categoria.html`: tarjeta de información, acciones (`Editar`, `Eliminar`, `Ir al Evento`, `Volver a Categorías`) y tabla de inscripciones pertenecientes a la categoría.
  - `eliminar_categoria.html`: pantalla de confirmación con total de inscripciones asociadas.
- **Actualizados (6)**:
  - `base.html`: agrega dropdown **Categorías** (`Listar`, `Crear`) en la barra de navegación.
  - `detalle_evento.html`: añade sección **Categorías del Evento** con botón `+ Agregar Categoría` (`?evento={{ evento.pk }}`) cuando el evento no es pasado; añade selector `categoria` en el formulario rápido de inscripción y columna **Categoría** en la tabla de inscripciones.
  - `crear_inscripcion.html`: renderiza el campo opcional `categoria`.
  - `lista_inscripciones.html`: muestra columna **Categoría** en la tabla de inscripciones.
  - `detalle_inscripcion.html`: muestra la **Categoría** asignada (con enlace a `detalle_categoria`) si existe.
  - `detalle_participante.html`: muestra columna **Categoría** en la tabla de inscripciones del participante.

## 3. Contrato de Capa de Lógica de Negocio (`eventos/services.py`)

### `CategoriaEventoService`
- `obtener_todas() -> QuerySet[CategoriaEvento]`
- `obtener_filtradas(evento_id: int = None, genero: str = None) -> QuerySet[CategoriaEvento]`
- `obtener_por_id(categoria_id: int) -> Optional[CategoriaEvento]`
- `obtener_por_evento(evento_id: int) -> QuerySet[CategoriaEvento]`
- `crear(evento_id, nombre, genero=..., edad_minima=None, edad_maxima=None, cupo_maximo=None, descripcion=None) -> CategoriaEvento`
- `actualizar(categoria_id, nombre=None, genero=None, edad_minima=None, actualizar_edad_minima=False, edad_maxima=None, actualizar_edad_maxima=False, cupo_maximo=None, actualizar_cupo=False, descripcion=None, actualizar_descripcion=False) -> CategoriaEvento`
- `eliminar(categoria_id: int) -> bool`

### Ampliaciones a `EventoService` e `InscripcionService`
- `EventoService.actualizar(...)`: si cambia `cupo_maximo` (y no es `None`), valida además `cupo_maximo >= CategoriaEventoRepository.sum_cupos_por_evento(evento_id)`.
- `InscripcionService.crear(..., categoria_id: int = None)` y `InscripcionService.actualizar(..., categoria_id: int = None, actualizar_categoria: bool = False)`:
  - Si se asigna `categoria_id`, valida existencia, `categoria.evento_id == evento_id` y cupo disponible de la categoría cuando la inscripción resultante quede en estado activo (`PENDIENTE`/`CONFIRMADA`).

## 4. Contrato de Capa de Acceso a Datos (`eventos/repositories.py`)

### `CategoriaEventoRepository`
- `get_all()`, `get_filtradas(evento_id=None, genero=None)`, `get_by_id(categoria_id)`, `get_by_evento(evento_id)`, `get_by_evento_y_nombre_ci(evento_id, nombre, exclude_id=None)`, `sum_cupos_por_evento(evento_id, exclude_id=None) -> int`, `create(...)`, `update(...)`, `delete(categoria_id) -> bool`.

### Ampliaciones a `InscripcionRepository`
- Añadir `'categoria'` en `select_related(...)`.
- Añadir `get_by_categoria(categoria_id)`, `count_activas_por_categoria(categoria_id, exclude_id=None) -> int` y soporte `categoria_id` / `actualizar_categoria` en `create(...)` y `update(...)`.
