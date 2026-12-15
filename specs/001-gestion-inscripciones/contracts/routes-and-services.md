# Contracts: Rutas Web, Formularios, Servicios y Repositorios

**Feature**: `001-gestion-inscripciones`  
**Date**: 2026-12-15

## 1. Contrato de Rutas HTTP (`eventos/urls.py`, `app_name = 'eventos'`)

| Nombre de URL | Patrón | Métodos | Vista (CBV/FBV) | Propósito |
|---------------|--------|---------|-----------------|-----------|
| `lista_inscripciones` | `inscripciones/` | GET | `InscripcionListView` | Listado centralizado con filtros query `?evento=<id>&participante=<id>&estado=<ESTADO>` |
| `crear_inscripcion` | `inscripciones/crear/` | GET, POST | `InscripcionCreateView` | Formulario completo para inscribir un participante en un evento futuro; tras éxito redirige a `eventos:detalle_evento` |
| `detalle_inscripcion` | `inscripciones/<int:pk>/` | GET | `InscripcionDetailView` | Detalle completo de la inscripción y acciones disponibles |
| `editar_inscripcion` | `inscripciones/<int:pk>/editar/` | GET, POST | `InscripcionUpdateView` | Editar estado, número de inscripción y observaciones (evento futuro); tras éxito redirige a `eventos:detalle_inscripcion` |
| `eliminar_inscripcion` | `inscripciones/<int:pk>/eliminar/` | GET, POST | `InscripcionDeleteView` | Confirmación y desinscripción vía `form_valid()` -> `InscripcionService.eliminar()`; tras éxito redirige a `eventos:detalle_evento` |
| `cambiar_estado_inscripcion` | `inscripciones/<int:pk>/estado/` | POST | `inscripcion_cambiar_estado` | Acción rápida para cambiar estado (`PENDIENTE`/`CONFIRMADA`/`CANCELADA`) y redirigir a `next` validado con `url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()})` o a `eventos:detalle_evento` como fallback |
| `inscribir_en_evento` | `eventos/<int:pk>/inscribir/` | POST | `evento_inscribir_participante` | Inscripción rápida desde `detalle_evento.html`; redirige a `eventos:detalle_evento` |
| `desinscribir_de_evento` | `eventos/<int:pk>/desinscribir/<int:participante_id>/` | POST | `evento_desinscribir_participante` | Desinscripción rápida desde `detalle_evento.html`; redirige a `eventos:detalle_evento` |

## 2. Contrato de Capa de Presentación (`eventos/forms.py` y Templates)

### Formularios
- **`EventoForm`** (actualizado): añade campo `cupo_maximo` (`NumberInput`, `min=1`, opcional) con `clean_cupo_maximo()` validando `>= 1` si se envía.
- **`InscripcionForm`** (`ModelForm` sobre `EventoParticipante`):
  - Creación: campos `['evento', 'participante', 'numero_inscripcion', 'estado', 'observaciones']`.
    - `evento`: queryset de eventos futuros ordenados por fecha (si es creación); en edición incluye `instance.evento` y deshabilita (`disabled = True`) tanto `evento` como `participante` para renderizado y validación limpios.
    - `estado`: en creación ofrece `PENDIENTE` y `CONFIRMADA` (default `CONFIRMADA`); en edición ofrece `PENDIENTE`, `CONFIRMADA` y `CANCELADA`.
  - Sobrescribe `validate_unique(self)` como operación nula (no-op) para evitar que la validación automática del `ModelForm` bloquee la reactivación de inscripciones en estado `CANCELADA` (FR-005) o eluda las reglas de dominio de `InscripcionService` (Principios I y III).
  - Validación de formato únicamente (`strip()` en `numero_inscripcion` y `observaciones`).
- **`InscripcionRapidaForm`** (`Form`): campos `participante` (ModelChoiceField), `numero_inscripcion` (opcional), `observaciones` (opcional) para inscripción rápida desde `detalle_evento.html`.

### Templates nuevos y actualizados (`eventos/templates/eventos/`)
- **Nuevos**:
  - `lista_inscripciones.html`: tabla con número, participante, evento, deporte, fecha inscripción, estado (badge Bootstrap), filtros GET (`evento`, `participante`, `estado`) y acciones (`Ver`, `Editar`, `Eliminar`).
  - `crear_inscripcion.html`: formulario para crear o editar inscripción (muestra contexto de evento/participante como solo lectura cuando está en modo edición).
  - `detalle_inscripcion.html`: tarjeta de información + acciones rápidas (Confirmar / Cancelar / Editar / Eliminar) cuando el evento no ha pasado.
  - `eliminar_inscripcion.html`: pantalla de confirmación de desinscripción.
- **Actualizados**:
  - `base.html`: agrega dropdown **Inscripciones** (`Listar`, `Crear`).
  - `home.html`: agrega tarjeta de resumen **Inscripciones Activas** (`total_inscripciones_activas`) ajustando la grilla a 4 columnas (`col-md-3`).
  - `crear_evento.html`: añade campo `cupo_maximo`.
  - `lista_eventos.html`: muestra inscritos activos y cupo (`X / Y` o `X / Sin límite` y badge `Cupo lleno` si corresponde).
  - `detalle_evento.html`: muestra cupo/disponibilidad, formulario rápido de inscripción (cuando el evento está vigente y con cupo) y tabla de inscripciones (`inscripciones`) con número, fecha, estado, cambio rápido de estado y desinscripción.
  - `detalle_participante.html`: muestra `inscripciones` del participante con número de inscripción, fecha y estado.

## 3. Contrato de Capa de Lógica de Negocio (`eventos/services.py`)

### `InscripcionService`
- `obtener_todas() -> QuerySet[EventoParticipante]`
- `obtener_filtradas(evento_id=None, participante_id=None, estado=None) -> QuerySet[EventoParticipante]`
- `obtener_por_id(inscripcion_id: int) -> Optional[EventoParticipante]`
- `obtener_por_evento(evento_id: int) -> QuerySet[EventoParticipante]`
- `obtener_por_participante(participante_id: int) -> QuerySet[EventoParticipante]`
- `contar_activas_totales() -> int`
- `contar_activas_por_evento(evento_id: int) -> int`
- `generar_numero_inscripcion(evento_id: int) -> str`
- `crear(evento_id: int, participante_id: int, numero_inscripcion: str = None, estado: str = EventoParticipante.ESTADO_CONFIRMADA, observaciones: str = None) -> EventoParticipante`
  - Valida existencia de `evento` y `participante`.
  - Valida `evento.fecha >= timezone.now()`.
  - Valida `estado` válido (`PENDIENTE` o `CONFIRMADA` en alta/reactivación).
  - Si ya existe registro `(evento, participante)`:
    - Si está en `ESTADOS_ACTIVOS` → `ValidationError` (duplicado activo).
    - Si está `CANCELADA` → valida cupo disponible, valida/asigna número único y reactiva registro.
  - Si no existe: valida cupo disponible (`cupo_maximo is None or activas < cupo_maximo`), normaliza o autogenera `numero_inscripcion`, valida unicidad en el evento y crea el registro.
- `actualizar(inscripcion_id: int, numero_inscripcion: str = None, estado: str = None, observaciones: str = None) -> EventoParticipante`
  - Valida existencia de inscripción y `evento.fecha >= timezone.now()`.
  - Si transiciona de `CANCELADA` a un estado activo → valida cupo disponible.
  - Valida `estado` dentro de las opciones permitidas.
  - Si cambia `numero_inscripcion`: si viene vacío/espacios mantiene o genera uno válido; valida unicidad excluyendo la propia inscripción.
- `cambiar_estado(inscripcion_id: int, nuevo_estado: str) -> EventoParticipante`
  - Delega validaciones de negocio (evento vigente, estado válido, cupo si reactiva) y actualiza estado.
- `eliminar(inscripcion_id: int) -> bool`
  - Valida existencia y `evento.fecha >= timezone.now()` antes de eliminar.
- `eliminar_por_evento_y_participante(evento_id: int, participante_id: int) -> bool`
  - Localiza la inscripción por `(evento_id, participante_id)`, valida existencia y evento vigente, y elimina.

### Ampliaciones a `EventoService`
- `crear(..., cupo_maximo: int = None) -> Evento`: valida que si `cupo_maximo is not None`, sea entero `>= 1`.
- `actualizar(..., cupo_maximo: int = None, actualizar_cupo: bool = False) -> Evento`: si se actualiza `cupo_maximo` y no es `None`, valida `>= 1` y `>= InscripcionRepository.count_activas_por_evento(evento_id)`. (Permite limpiar a `None` / "Sin límite" cuando viene explícitamente desde el formulario.)
- `inscribir_participante(evento_id, participante_id, numero_inscripcion=None)`: delega en `InscripcionService.crear(...)` y retorna `True`.
- `desinscribir_participante(evento_id, participante_id)`: delega en `InscripcionService.eliminar_por_evento_y_participante(...)`.

## 4. Contrato de Capa de Acceso a Datos (`eventos/repositories.py`)

### `InscripcionRepository`
- `get_all() -> QuerySet[EventoParticipante]` (`select_related('evento', 'evento__deporte', 'participante')`)
- `get_filtradas(evento_id=None, participante_id=None, estado=None) -> QuerySet[EventoParticipante]`
- `get_by_id(inscripcion_id: int) -> Optional[EventoParticipante]`
- `get_by_evento(evento_id: int) -> QuerySet[EventoParticipante]`
- `get_by_participante(participante_id: int) -> QuerySet[EventoParticipante]`
- `get_by_evento_y_participante(evento_id: int, participante_id: int) -> Optional[EventoParticipante]`
- `get_by_evento_y_numero(evento_id: int, numero_inscripcion: str, exclude_id: int = None) -> Optional[EventoParticipante]`
- `get_numeros_por_evento(evento_id: int) -> set[str]`
- `count_activas_por_evento(evento_id: int) -> int`
- `count_activas_totales() -> int`
- `create(evento_id, participante_id, numero_inscripcion=None, estado=..., observaciones=None) -> EventoParticipante`
- `update(inscripcion, numero_inscripcion=None, estado=None, observaciones=None) -> EventoParticipante`
- `delete(inscripcion_id: int) -> bool`

### Ampliaciones a `EventoRepository`
- `create(..., cupo_maximo: int = None)` y `update(..., cupo_maximo=..., actualizar_cupo=False)` persisten `cupo_maximo`.
- `get_all()` y `get_by_id()` mantienen optimizaciones con `select_related('deporte')` y `prefetch_related('participantes', 'inscripciones__participante')`.
