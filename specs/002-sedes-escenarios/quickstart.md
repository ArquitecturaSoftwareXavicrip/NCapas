# Quickstart & Validation Guide: Gestión de Sedes y Escenarios Deportivos

**Feature**: `002-sedes-escenarios`  
**References**: [spec.md](spec.md) | [data-model.md](data-model.md) | [contracts/routes-and-services.md](contracts/routes-and-services.md)

## Comandos de Verificación Automatizada

```bash
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py check
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py makemigrations --check --dry-run
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py migrate
PYTHONPATH=venv/lib/python3.9/site-packages python3 manage.py test eventos --verbosity=2
```

## Escenarios End-to-End (Manuales)

1. **US1 — CRUD de Sedes y protección de eliminación**:
   - Crear "Estadio Olímpico" (Estadio, Quito, Av. 6 de Diciembre, capacidad 100, disponible).
   - Intentar crear "estadio olímpico" → error por nombre duplicado.
   - Crear una segunda sede sin eventos y eliminarla → eliminación exitosa.
2. **US2 — Asociación a eventos y coherencia de aforo**:
   - Crear evento futuro seleccionando "Estadio Olímpico", `cupo_maximo = 80` y dejando `lugar` vacío → guarda `lugar = "Estadio Olímpico"` y muestra enlace a la sede.
   - Intentar editar el evento con `cupo_maximo = 120` → error porque supera capacidad de sede (100).
   - Intentar reducir capacidad de "Estadio Olímpico" a 50 → error por conflicto con evento futuro de cupo 80.
   - Intentar eliminar "Estadio Olímpico" → error porque tiene eventos asociados.
   - Marcar una sede como no disponible e intentar asignarla a un evento nuevo → error de sede no disponible.
3. **US3 — Conflicto de horario y agenda de sede**:
   - Intentar crear un segundo evento en "Estadio Olímpico" exactamente en la misma fecha y hora → error de conflicto horario.
   - Editar la descripción del primer evento manteniendo su sede y horario → guarda correctamente sin falso conflicto.
   - Abrir detalle de "Estadio Olímpico" → muestra los eventos programados.
4. **US4 — Filtros y Home**:
   - Filtrar `/sedes/` por ciudad, tipo y disponibilidad.
   - Abrir `/` y verificar la tarjeta **Sedes Disponibles**.
