# Quickstart & Verificación: Gestión de Árbitros / Jueces

**Feature**: `005-arbitros-jueces`

## 1. Preparar entorno y migración

```bash
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py makemigrations --name arbitro_y_asignacion_evento
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py migrate
```

## 2. Verificación automática

```bash
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py check
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py makemigrations --check --dry-run
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py test eventos --verbosity=2
```

## 3. Flujo manual de humo (UI)

1. Abrir **Inicio** (`/`): comprobar tarjeta **Árbitros Disponibles**.
2. Ir a **Árbitros → Crear** (`/arbitros/crear/`) y registrar un árbitro disponible (ej. `"Carlos Mendoza"`, licencia `"ARB-2026-001"`, nivel `"Nacional"`, deporte `"Atletismo"`).
3. Abrir un evento futuro de `"Atletismo"` (`/eventos/<pk>/`): en la sección **Cuerpo Arbitral**, asignar a `"Carlos Mendoza"` como `Árbitro Principal`.
4. Verificar que aparece en el detalle del evento y en la ficha del árbitro (`/arbitros/<pk>/`).
5. Intentar asignar un segundo `Árbitro Principal` o asignar un árbitro de otro deporte: comprobar rechazo con mensaje en español.
6. Remover la asignación desde el detalle del evento y verificar que el árbitro ya puede eliminarse si no tiene otras asignaciones.
