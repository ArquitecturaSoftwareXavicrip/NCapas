# Contracts: Rutas Web, Formularios, Servicios y Repositorios

**Feature**: `005-arbitros-jueces`  
**Date**: 2026-12-15

## 1. Contrato de Rutas HTTP (`eventos/urls.py`, `app_name = 'eventos'`)

| Nombre de URL | Patrón | Métodos | Vista | Propósito y Redirección |
|---------------|--------|---------|-------|-------------------------|
| `lista_arbitros` | `arbitros/` | GET | `ArbitroListView` | Listado centralizado con filtros `?deporte=<id>&nivel=<NIVEL>&disponible=<1\|0>` |
| `crear_arbitro` | `arbitros/crear/` | GET, POST | `ArbitroCreateView` | Crear árbitro; tras éxito redirige a `eventos:lista_arbitros` |
| `detalle_arbitro` | `arbitros/<int:pk>/` | GET | `ArbitroDetailView` | Detalle de árbitro + tabla de eventos asignados |
| `editar_arbitro` | `arbitros/<int:pk>/editar/` | GET, POST | `ArbitroUpdateView` | Editar árbitro; tras éxito redirige a `eventos:detalle_arbitro` |
| `eliminar_arbitro` | `arbitros/<int:pk>/eliminar/` | GET, POST | `ArbitroDeleteView` | Confirmación y eliminación vía `form_valid()` -> `ArbitroService.eliminar()`; redirige a `eventos:lista_arbitros` (o `eventos:detalle_arbitro` ante error) |
| `asignar_arbitro_evento` | `eventos/<int:pk>/arbitros/asignar/` | POST | `evento_asignar_arbitro` | Asigna un árbitro al evento vía `AsignacionArbitroService.asignar()`; redirige a `eventos:detalle_evento` |
| `remover_arbitro_evento` | `eventos/<int:pk>/arbitros/<int:asignacion_id>/remover/` | POST | `evento_remover_arbitro` | Remueve una asignación arbitral del evento vía `AsignacionArbitroService.remover()`; redirige a `eventos:detalle_evento` |

## 2. Contrato de Capa de Presentación (`eventos/forms.py` y Templates)

### Formularios
- **`ArbitroForm`** (`ModelForm` sobre `Arbitro`):
  - Campos: `['nombre', 'apellido', 'email', 'telefono', 'licencia', 'nivel', 'deporte', 'disponible', 'observaciones']`.
  - Sobrescribe `validate_unique(self)` como no-op (unicidad CI de `email` y `licencia` validada en `ArbitroService`).
  - Limpieza: `.strip()` en textos obligatorios (`nombre`, `apellido`, `email`, `licencia`), `email` a `.lower()`, `licencia` a `.upper()`.
- **`AsignacionArbitroForm`** (`Form`):
  - Acepta parámetro opcional `deporte_id=None` en `__init__`.
  - Campos: `arbitro` (`ModelChoiceField` filtrado a `Arbitro.objects.filter(disponible=True, deporte_id=deporte_id).order_by('apellido', 'nombre')` o queryset vacío si `deporte_id` es `None`), `rol` (`ChoiceField` con `EventoArbitro.ROLES`), `observaciones` (`CharField`, `required=False`).

### Templates nuevos (4) y actualizados (3) (`eventos/templates/eventos/`)
- **Nuevos (4)**:
  - `lista_arbitros.html`: filtros GET (`deporte`, `nivel`, `disponible`), tabla con Nombre Completo (link), Licencia, Nivel, Deporte, Email, Disponibilidad (`Disponible`/`No disponible`), Asignaciones y Acciones (`Ver`, `Editar`, `Eliminar`).
  - `crear_arbitro.html`: formulario para crear/editar árbitro.
  - `detalle_arbitro.html`: tarjeta de información, acciones (`Editar`, `Eliminar`, `Volver a Árbitros`) y tabla de **Eventos Asignados** con rol, fecha y enlace al evento.
  - `eliminar_arbitro.html`: pantalla de confirmación con licencia, deporte y total de asignaciones.
- **Actualizados (3)**:
  - `base.html`: agrega dropdown **Árbitros** (`Listar`, `Crear`) en la barra de navegación.
  - `home.html`: agrega tarjeta resumen **Árbitros Disponibles** (`total_arbitros_disponibles`) con enlace a `eventos:lista_arbitros`.
  - `detalle_evento.html`: añade sección **Cuerpo Arbitral** (`asignaciones_arbitros`) con formulario de asignación (`form_asignacion_arbitro`) cuando el evento no es pasado y botón `Remover` por cada asignación.

## 3. Contrato de Capa de Lógica de Negocio (`eventos/services.py`)

### `ArbitroService`
- `obtener_todos() -> QuerySet[Arbitro]`
- `obtener_disponibles() -> QuerySet[Arbitro]`
- `obtener_disponibles_por_deporte(deporte_id: int) -> QuerySet[Arbitro]`
- `obtener_filtrados(deporte_id: int = None, nivel: str = None, disponible: Optional[bool] = None) -> QuerySet[Arbitro]`
- `obtener_por_id(arbitro_id: int) -> Optional[Arbitro]`
- `contar_disponibles() -> int`
- `crear(nombre, apellido, email, licencia, deporte_id, nivel=..., telefono=None, disponible=True, observaciones=None) -> Arbitro`
- `actualizar(arbitro_id, nombre=None, apellido=None, email=None, telefono=None, actualizar_telefono=False, licencia=None, nivel=None, deporte_id=None, disponible=None, observaciones=None, actualizar_observaciones=False) -> Arbitro`
- `eliminar(arbitro_id: int) -> bool`

### `AsignacionArbitroService`
- `obtener_por_evento(evento_id: int) -> QuerySet[EventoArbitro]`
- `obtener_por_arbitro(arbitro_id: int) -> QuerySet[EventoArbitro]`
- `obtener_por_id(asignacion_id: int) -> Optional[EventoArbitro]`
- `asignar(evento_id: int, arbitro_id: int, rol: str = EventoArbitro.ROL_PRINCIPAL, observaciones: str = None) -> EventoArbitro`
- `remover(evento_id: int, asignacion_id: int) -> bool`

### Ampliación a `DeporteService`
- `DeporteService.eliminar(deporte_id)`: valida además `not ArbitroRepository.get_by_deporte(deporte_id).exists()`.

## 4. Contrato de Capa de Acceso a Datos (`eventos/repositories.py`)

### `ArbitroRepository`
- `get_all()`, `get_disponibles()`, `get_disponibles_por_deporte(deporte_id)`, `get_by_deporte(deporte_id)`, `get_filtrados(deporte_id=None, nivel=None, disponible=None)`, `get_by_id(arbitro_id)`, `get_by_email_ci(email, exclude_id=None)`, `get_by_licencia_ci(licencia, exclude_id=None)`, `count_disponibles() -> int`, `create(...)`, `update(...)`, `delete(arbitro_id) -> bool`.

### `AsignacionArbitroRepository`
- `get_by_id(asignacion_id)`, `get_by_evento(evento_id)`, `get_by_arbitro(arbitro_id)`, `get_by_evento_y_arbitro(evento_id, arbitro_id)`, `existe_principal_en_evento(evento_id) -> bool`, `existe_conflicto_horario(arbitro_id, fecha, exclude_evento_id=None) -> bool`, `create(...)`, `delete(asignacion_id) -> bool`.
