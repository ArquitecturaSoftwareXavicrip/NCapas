# Quickstart & Verificación: Gestión de Equipos / Clubes

**Feature**: `004-equipos-clubes`

## 1. Preparar entorno y migración

```bash
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py makemigrations --name equipo_y_relaciones
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py migrate
```

## 2. Verificación automática

```bash
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py check
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py makemigrations --check --dry-run
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py test eventos --verbosity=2
```

## 3. Flujo manual de humo (UI)

1. Abrir **Inicio** (`/`): comprobar tarjeta **Equipos Activos**.
2. Ir a **Equipos → Crear** (`/equipos/crear/`) y crear un equipo activo (ej. "Club Deportivo Los Cóndores", sigla `"LDC"`, deporte "Atletismo", ciudad "Quito").
3. Abrir el detalle del equipo (`/equipos/<pk>/`): usar el formulario rápido **Agregar Miembro** para afiliar un participante y validar que aparezca en la tabla **Miembros del Equipo**.
4. Ir a un evento futuro del mismo deporte (`/eventos/<pk>/`), inscribir al participante seleccionando el equipo recién creado y comprobar que se muestre en evento, categoría, inscripciones, participante y ficha del equipo.
5. Intentar eliminar el equipo con miembros/inscripciones (`/equipos/<pk>/eliminar/`): confirmar que se bloquea con mensaje claro en español; tras remover al miembro y eliminar la inscripción, comprobar que el equipo sí puede eliminarse.
