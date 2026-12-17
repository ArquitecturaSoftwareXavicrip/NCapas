# Arquitectura del Sistema de Eventos Deportivos

## Las 4 capas

```
┌──────────────────────────────────────────────┐
│ 1. PRESENTACIÓN                              │
│    Vistas, formularios, plantillas, rutas    │
└──────────────────────────────────────────────┘
                      ↓
┌──────────────────────────────────────────────┐
│ 2. NEGOCIO                                   │
│    Reglas: decide si algo se permite         │
└──────────────────────────────────────────────┘
                      ↓
┌──────────────────────────────────────────────┐
│ 3. LÓGICA                                    │
│    Operaciones: limpia, busca y guarda       │
└──────────────────────────────────────────────┘
                      ↓
┌──────────────────────────────────────────────┐
│ 4. ACCESO A DATOS                            │
│    Modelos (ORM) y repositorios              │
└──────────────────────────────────────────────┘
```

La regla principal: **cada capa solo llama a la que está justo debajo**. No se salta capas ni llama hacia arriba. `eventos/tests.py` revisa esta regla en las importaciones.

| Capa | Carpeta | Hace | No hace | Puede importar |
|---|---|---|---|---|
| Presentación | `eventos/presentacion/` | Recibir peticiones, validar el formato, mostrar páginas | Reglas de negocio, consultas | Negocio |
| Negocio | `eventos/negocio/` | Aplicar las reglas y lanzar `ReglaNegocioError` | HTTP, consultas directas | Lógica |
| Lógica | `eventos/logica/` | Limpiar datos, buscar y ejecutar operaciones | Decidir si algo se permite | Acceso a Datos |
| Acceso a Datos | `eventos/datos/` | Modelos y consultas | Reglas | Nada de las otras capas |

## Negocio y Lógica: cuál es la diferencia

- **Negocio** responde "¿se puede?". Ejemplo: no se elimina un deporte que tiene eventos.
- **Lógica** responde "¿cómo se hace?". Ejemplo: consultar si tiene eventos, o eliminarlo.

Si escribes un `if` que expresa una regla del sistema, va en Negocio. Si preparas un dato o llamas a un repositorio, va en Lógica.

## Estructura

```
eventos/
├── presentacion/        # Capa 1
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   └── templates/eventos/
├── negocio/             # Capa 2
│   ├── deportes.py
│   ├── eventos.py
│   ├── participantes.py
│   └── errores.py
├── logica/              # Capa 3
│   ├── deportes.py
│   ├── eventos.py
│   ├── participantes.py
│   └── utilidades.py
├── datos/               # Capa 4
│   ├── models.py
│   └── repositories.py
├── models.py            # Django busca aquí los modelos; los toma de datos/
├── admin.py             # Panel de Django: usa los modelos directamente, sin pasar por las capas
├── migrations/
└── tests.py             # Reglas, páginas y dependencias entre capas
```

## Ejemplo: eliminar un deporte

```
DeporteDeleteView.post()                     Presentación
  └─ DeporteNegocio.eliminar(id)             Negocio: ¿existe? ¿tiene eventos?
       └─ DeporteLogica.tiene_eventos(id)    Lógica
            └─ EventoRepository.get_by_deporte(id)   Datos
       └─ DeporteLogica.eliminar(id)         Lógica (solo si la regla lo permite)
            └─ DeporteRepository.delete(id)  Datos
```

Si la regla no se cumple, Negocio lanza `ReglaNegocioError` y la vista muestra el mensaje.

## Reglas de negocio

- El nombre de un deporte es obligatorio y único.
- No se elimina un deporte con eventos asociados.
- Nombre, apellido y email de un participante son obligatorios; el email es único.
- No se crean eventos en el pasado ni se mueve su fecha al pasado.
- No se inscribe dos veces al mismo participante, ni a un evento pasado.

## Patrón MVC

- **Modelo:** `eventos/datos/models.py`
- **Vista:** `eventos/presentacion/templates/`
- **Controlador:** `eventos/presentacion/views.py`

## Límites actuales

- Las capas superiores reciben objetos del ORM, y las plantillas recorren sus relaciones.
- El panel de administración (`eventos/admin.py`) escribe en la base sin pasar por las reglas.
- La inscripción de participantes tiene reglas pero todavía no tiene pantalla.

---

**Documento original creado por**: @xavicrip
