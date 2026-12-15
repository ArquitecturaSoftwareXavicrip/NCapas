# Data Model: Gestión de Árbitros / Jueces

**Feature**: `005-arbitros-jueces`  
**Date**: 2026-12-15

## Entidad Nueva 1: `Arbitro` (`eventos/models.py`)

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `nombre` | `CharField(max_length=100)` | obligatorio | Nombres del árbitro o juez. |
| `apellido` | `CharField(max_length=100)` | obligatorio | Apellidos del árbitro o juez. |
| `email` | `EmailField` | `unique=True`, obligatorio, único CI en minúsculas en servicio | Correo electrónico de contacto. |
| `telefono` | `CharField(max_length=20)` | `blank=True, null=True` | Teléfono opcional de contacto. |
| `licencia` | `CharField(max_length=50)` | `unique=True`, obligatorio, único CI en mayúsculas en servicio | Número de licencia o credencial arbitral. |
| `nivel` | `CharField(max_length=20)` | `choices=NIVELES`, `default='LOCAL'` | Certificación: `LOCAL`, `REGIONAL`, `NACIONAL`, `INTERNACIONAL`. |
| `deporte` | `ForeignKey(Deporte)` | `on_delete=models.PROTECT, related_name='arbitros'`, obligatorio | Deporte de especialidad del árbitro. |
| `disponible` | `BooleanField` | `default=True` | Indica si el árbitro puede recibir nuevas asignaciones. |
| `observaciones` | `TextField` | `blank=True, null=True` | Notas o certificaciones adicionales opcionales. |
| `fecha_creacion` | `DateTimeField` | `auto_now_add=True` | Marca temporal de registro. |

**Constantes de `Arbitro`**:
- `NIVEL_LOCAL = 'LOCAL'` ("Local")
- `NIVEL_REGIONAL = 'REGIONAL'` ("Regional")
- `NIVEL_NACIONAL = 'NACIONAL'` ("Nacional")
- `NIVEL_INTERNACIONAL = 'INTERNACIONAL'` ("Internacional")
- `NIVELES = [(NIVEL_LOCAL, 'Local'), (NIVEL_REGIONAL, 'Regional'), (NIVEL_NACIONAL, 'Nacional'), (NIVEL_INTERNACIONAL, 'Internacional')]`

**Propiedades derivadas de lectura**:
- `nombre_completo`: `f"{self.nombre} {self.apellido}"`.
- `total_asignaciones`: `len(self.asignaciones.all())` (`int`).

**Meta**:
- `verbose_name = "Árbitro"`, `verbose_name_plural = "Árbitros"`, `ordering = ['apellido', 'nombre']`.

---

## Entidad Nueva 2: `EventoArbitro` (`eventos/models.py`)

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `evento` | `ForeignKey(Evento)` | `on_delete=models.CASCADE, related_name='asignaciones_arbitros'`, obligatorio | Evento deportivo dirigido. |
| `arbitro` | `ForeignKey(Arbitro)` | `on_delete=models.PROTECT, related_name='asignaciones'`, obligatorio | Árbitro o juez designado. |
| `rol` | `CharField(max_length=20)` | `choices=ROLES`, `default='PRINCIPAL'` | Rol desempeñado: `PRINCIPAL`, `ASISTENTE`, `CRONOMETRADOR`, `JUEZ_LINEA`. |
| `observaciones` | `TextField` | `blank=True, null=True` | Indicaciones o zona asignada opcional. |
| `fecha_asignacion` | `DateTimeField` | `auto_now_add=True` | Marca temporal de asignación. |

**Constantes de `EventoArbitro`**:
- `ROL_PRINCIPAL = 'PRINCIPAL'` ("Árbitro Principal")
- `ROL_ASISTENTE = 'ASISTENTE'` ("Árbitro Asistente")
- `ROL_CRONOMETRADOR = 'CRONOMETRADOR'` ("Cronometrador / Mesa")
- `ROL_JUEZ_LINEA = 'JUEZ_LINEA'` ("Juez de Línea")
- `ROLES = [(ROL_PRINCIPAL, 'Árbitro Principal'), (ROL_ASISTENTE, 'Árbitro Asistente'), (ROL_CRONOMETRADOR, 'Cronometrador / Mesa'), (ROL_JUEZ_LINEA, 'Juez de Línea')]`

**Meta**:
- `verbose_name = "Asignación de Árbitro"`, `verbose_name_plural = "Asignaciones de Árbitros"`, `unique_together = ['evento', 'arbitro']`, `ordering = ['evento', 'rol', 'arbitro__apellido']`.

---

**Invariantes de Dominio (Capa de Negocio)**:
1. `Arbitro.email` y `Arbitro.licencia` únicos insensibles a mayúsculas (`get_by_email_ci`, `get_by_licencia_ci`); `email` normalizado en minúsculas y `licencia` en mayúsculas.
2. Prohibido eliminar un `Deporte` si `ArbitroRepository.get_by_deporte(deporte_id).exists()`.
3. Prohibido eliminar un `Arbitro` si `AsignacionArbitroRepository.get_by_arbitro(arbitro_id).exists()`.
4. Al editar un `Arbitro`, prohibido cambiar `deporte_id` si existen asignaciones en eventos cuyo `evento.deporte_id != nuevo_deporte_id`.
5. Prohibido asignar o remover árbitros cuando `evento.fecha < timezone.now()`.
6. Al asignar un árbitro a un evento, el árbitro debe existir, cumplir `arbitro.disponible is True` y `arbitro.deporte_id == evento.deporte_id`.
7. Prohibido asignar dos veces al mismo árbitro en el mismo evento (`get_by_evento_y_arbitro`), ni asignar más de un `ROL_PRINCIPAL` por evento (`existe_principal_en_evento`).
8. Prohibido asignar a un árbitro si ya está asignado a otro evento distinto en exactamente la misma fecha y hora (`existe_conflicto_horario`).
9. Prohibido asignar a un árbitro en un evento si su `email` (CI) coincide con el de un participante con inscripción activa (`PENDIENTE`/`CONFIRMADA`) en ese mismo evento.

## Migración esperada

- `eventos/migrations/0006_arbitro_y_asignacion_evento.py`:
  - CreateModel `Arbitro`
  - CreateModel `EventoArbitro` (con `unique_together = {('evento', 'arbitro')}`)
