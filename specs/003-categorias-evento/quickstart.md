# Quickstart & Validation Guide: Gestión de Categorías por Evento

**Feature**: `003-categorias-evento`  
**References**: [spec.md](spec.md) | [data-model.md](data-model.md) | [contracts/routes-and-services.md](contracts/routes-and-services.md)

## Comandos de Verificación Automatizada

```bash
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py check
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py makemigrations --check --dry-run
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py migrate
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py test eventos --verbosity=2
```

## Escenarios End-to-End (Manuales)

1. **US1 — CRUD de Categorías y validaciones base**:
   - Abrir un evento futuro y hacer clic en `+ Agregar Categoría` → crea "Sub-18 Masculino" (Masculino, edad 14–17, cupo 6).
   - Intentar crear "sub-18 masculino" en el mismo evento → error por duplicado; crear "Sub-18 Masculino" en otro evento → éxito.
   - Intentar crear categoría con edad mínima 25 y máxima 18 → error de rango invertido.
2. **US2 — Coherencia de cupos Categoría ↔ Evento**:
   - En un evento con `cupo_maximo = 10` y una categoría con `cupo_maximo = 6`, intentar crear otra categoría con `cupo_maximo = 6` → error porque suma 12 > 10; crear con `cupo_maximo = 4` → éxito.
   - Intentar reducir el `cupo_maximo` del evento a 8 → error porque las categorías suman 10.
3. **US3 — Inscripciones con categoría y control de cupo de categoría**:
   - Inscribir 2 participantes en una categoría de cupo 2 → éxito; intentar un 3.º → error de cupo lleno en categoría.
   - Intentar eliminar esa categoría → error porque tiene inscripciones; desinscribir y luego eliminar categoría sin inscripciones → éxito.
4. **US4 — Listado centralizado y detalle**:
   - Abrir **Categorías → Listar** (`/categorias/`) y filtrar por evento y género.
   - Abrir detalle de la categoría (`/categorias/<id>/`) y verificar tabla de inscritos.
