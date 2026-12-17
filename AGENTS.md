# Instrucciones para asistentes de IA y colaboradores

Proyecto universitario en Django: sistema de eventos deportivos con arquitectura en 4 capas, desarrollado por 4 personas. Detalle de la arquitectura en [Arquitectura.md](Arquitectura.md) y ejemplo paso a paso en [GuiaEstudiante.md](GuiaEstudiante.md).

## Commits: sin coautoría de IA

**Ninguna IA puede aparecer como autora o coautora.** No agregues líneas `Co-Authored-By`, "Generated with" ni similares en commits o pull requests. El autor es únicamente la persona responsable, aunque tu herramienta las agregue por defecto.

## Requisitos del Taller #3 (entrega: 17/12/2026 18:00)

1. Repositorio en GitHub con el código funcionando y los módulos implementados.
2. Video de 3 minutos que muestre el programa corriendo desde Docker.
3. Cada integrante representa una capa; 2 minutos más de video simulando el trabajo del equipo en 3 nodos.
4. Informe de auditoría de ADRs.

Funcionalidades: las 6 de la tabla de reparto. El punto 3 (nodos y quién presenta cada capa) y el responsable del punto 4 están **por definir** por el equipo.

## Antes de empezar

Identifica con quién trabajas (por `git config user.name` o su usuario de GitHub; si no está claro, pregunta). Desarrolla **solo las funcionalidades de esa persona**.

## Reparto

| Responsable | Funcionalidad | Rama | Nombre para los archivos |
|---|---|---|---|
| Nicolay (`nicolay404`) | Sedes / escenarios deportivos | `feature/sedes` | `sedes` |
| Nicolay (`nicolay404`) | Equipos / clubes | `feature/equipos` | `equipos` |
| Rafaella (`rafapalacios5`) | Calendario y programación de encuentros | `Calendario-y-programación-de-encuentros` | `calendario` |
| María Paula (`mpguallo`) | Control de asistencia y acreditación (check-in) | `Control-de-asistencia-y-acreditación-(Check-in)` | `asistencia` |
| Hugo (`Ado0104`) | Gestión de sanciones e incidencias | `feature/sanciones` | `sanciones` |
| Hugo (`Ado0104`) | Reportes y estadísticas del evento | `feature/reportes` | `reportes` |

El alcance detallado de cada funcionalidad lo define su responsable. No lo inventes: pregúntalo.

## Reglas de trabajo

- Una funcionalidad por rama, creada desde `main` actualizado. No se trabaja directo en `main`.
- Cada funcionalidad incluye las 4 capas y sus pruebas.
- No modifiques el código de la funcionalidad de otra persona. Si necesitas un cambio, pídeselo.
- No añadas `venv/` a los commits (está en el repositorio por error).

## Arquitectura

`Presentación → Negocio → Lógica → Acceso a Datos`. Cada capa solo importa de la que está justo debajo; `eventos/tests.py` lo comprueba.

- **Presentación:** peticiones, formularios y páginas. Solo llama a Negocio.
- **Negocio:** decide si algo se permite y lanza `ReglaNegocioError`.
- **Lógica:** limpia datos, busca y ejecuta operaciones.
- **Acceso a Datos:** modelos y consultas.

## Archivos de cada funcionalidad

Para evitar conflictos, cada funcionalidad usa archivos propios (ejemplo con `sedes`):

| Capa | Archivos |
|---|---|
| Acceso a Datos | `eventos/datos/modelos_sedes.py`, `eventos/datos/repositorio_sedes.py` |
| Lógica | `eventos/logica/sedes.py` |
| Negocio | `eventos/negocio/sedes.py` |
| Presentación | `eventos/presentacion/vistas_sedes.py`, `eventos/presentacion/formularios_sedes.py`, `eventos/presentacion/templates/eventos/sedes/` |
| Pruebas | `eventos/test_sedes.py` |

Las vistas base (`ListaView`, `DetalleView`, `FormularioView`, `EliminarView`) se importan desde `.views`.

En los archivos compartidos solo agrega las líneas necesarias, sin reordenar lo que ya hay:

- `eventos/models.py`: importar los modelos nuevos (sin esto Django no los detecta).
- `eventos/presentacion/urls.py`: las rutas.
- `eventos/presentacion/templates/eventos/base.html`: el enlace del menú.
- `eventos/admin.py`: el registro en el panel.

## Dependencias y orden

1. **Sedes y Equipos** van primero: el calendario los necesita.
2. **Calendario**: define el modelo de encuentro.
3. **Check-in y Sanciones**: se apoyan en los encuentros.
4. **Reportes**: usa los datos de todo lo anterior.

Para no bloquearse, cada responsable publica pronto en `main` sus modelos y los métodos de Negocio que otros van a usar. Cómo consume una funcionalidad a otra: desde Negocio, llamando a la clase de Lógica de la otra.

Pendiente de acordar entre Nicolay y Rafaella: hoy `Evento.lugar` es texto libre; falta decidir si pasa a referirse a una sede.

## Migraciones

Antes de crear una migración, trae lo último de `main`. Si dos ramas crearon migraciones con el mismo número, ejecuta `python manage.py makemigrations --merge`.

## Antes de subir cambios

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test eventos
```
