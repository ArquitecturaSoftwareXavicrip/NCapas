# Quickstart & Validation Guide: Gestión de Inscripciones a Eventos

**Feature**: `001-gestion-inscripciones`  
**References**: [spec.md](spec.md) | [data-model.md](data-model.md) | [contracts/routes-and-services.md](contracts/routes-and-services.md)

## Prerrequisitos

- Rama activa: `001-gestion-inscripciones`
- Python 3.9+ con Django 4.2.27 instalado (o en este host Linux: prefijo `PYTHONPATH=venv/lib/python3.9/site-packages python3` si `venv/bin/python` conserva el symlink original de macOS).

## Comandos de Preparación y Verificación Automatizada

```bash
# 1. Verificar que no haya migraciones pendientes ni errores de configuración
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py check
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py makemigrations --check --dry-run

# 2. Aplicar migraciones en base de datos local (SQLite)
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py migrate

# 3. Ejecutar suite completa de pruebas (Repository, Service y Views)
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py test eventos --verbosity=2

# 4. Verificar estilo (si flake8 está disponible en el entorno)
flake8 eventos/ eventos_deportivos/ --count --select=E9,F63,F7,F82 --show-source --statistics
flake8 eventos/ eventos_deportivos/ --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics
```

## Escenarios de Validación End-to-End (Manuales en Navegador)

Iniciar el servidor local:
```bash
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py runserver
```

1. **US1 — Inscripción rápida y número autogenerado**:
   - Crear un deporte, un evento futuro con `cupo_maximo = 2` y tres participantes.
   - Abrir el detalle del evento (`/eventos/<id>/`) e inscribir al Participante 1 dejando el número vacío.
   - **Resultado esperado**: aparece mensaje de éxito, código autogenerado `INS-<id>-001`, estado `Confirmada` y cupo `1 / 2`.
   - Intentar inscribir nuevamente al Participante 1 → mensaje de error indicando que ya está inscrito.

2. **US3 — Control de cupo máximo y protección de edición**:
   - Inscribir al Participante 2 en el mismo evento → cupo `2 / 2` y etiqueta `Cupo lleno`.
   - Intentar inscribir al Participante 3 (desde `/inscripciones/crear/`) → mensaje de error por falta de cupos.
   - Intentar editar el evento para fijar `cupo_maximo = 1` → mensaje de error indicando que el cupo no puede ser menor a 2 inscritos activos.

3. **US2 — Cambio de estado, liberación de cupo y reactivación**:
   - Cancelar la inscripción del Participante 2 → cupo baja a `1 / 2`, permitiendo inscribir al Participante 3.
   - Cancelar al Participante 3 y luego reactivar al Participante 2 → se reactiva el mismo registro sin duplicados.
   - Eliminar (desinscribir) al Participante 1 desde `/inscripciones/<id>/eliminar/` → solicita confirmación y ejecuta `InscripcionService.eliminar()`.

4. **US2/FR-006 — Protección de eventos pasados**:
   - Para un evento con fecha pasada, intentar inscribir, editar estado o eliminar una inscripción → todas las acciones se bloquean con mensaje claro en español.

5. **US4 — Listado centralizado, filtros, detalle de participante y Home**:
   - Abrir **Inscripciones → Listar** (`/inscripciones/`) y filtrar por evento, participante y estado.
   - Abrir el detalle de un participante (`/participantes/<id>/`) y verificar que cada evento muestra su número de inscripción y estado.
   - Abrir Inicio (`/`) y confirmar la tarjeta de **Inscripciones Activas**.
