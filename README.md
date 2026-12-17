# Sistema de Eventos Deportivos

Sistema web desarrollado con Django que implementa una arquitectura en 4 capas y el patrón MVC para la gestión de eventos deportivos, deportes y participantes.

## Trabajo en equipo

El reparto de funcionalidades, las ramas y las reglas de trabajo están en [AGENTS.md](AGENTS.md).

## Arquitectura del Sistema

El proyecto tiene 4 capas. Cada una solo llama a la que está justo debajo.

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

| Capa | Carpeta | Hace | No hace | Puede importar |
|---|---|---|---|---|
| Presentación | `eventos/presentacion/` | Recibir peticiones, validar el formato, mostrar páginas | Reglas de negocio, consultas | Negocio |
| Negocio | `eventos/negocio/` | Aplicar las reglas y lanzar `ReglaNegocioError` | HTTP, consultas directas | Lógica |
| Lógica | `eventos/logica/` | Limpiar datos, buscar y ejecutar operaciones | Decidir si algo se permite | Acceso a Datos |
| Acceso a Datos | `eventos/datos/` | Modelos y consultas | Reglas | Nada de las otras capas |

## Características

- ✅ CRUD completo para Deportes, Eventos y Participantes
- ✅ Relaciones entre entidades (Evento-Deporte, Evento-Participantes)
- ✅ Validaciones de negocio en la capa de Negocio
- ✅ Separación clara de responsabilidades entre capas
- ✅ Interfaz web funcional con navegación entre páginas
- ✅ Admin de Django configurado para gestión rápida
- ✅ Pipeline CI/CD con GitHub Actions

## Modelos de Datos

### Deporte
- `id`: Identificador único
- `nombre`: Nombre del deporte (único)
- `descripcion`: Descripción del deporte
- `fecha_creacion`: Fecha de creación del registro

### Evento
- `id`: Identificador único
- `nombre`: Nombre del evento
- `deporte`: Relación ForeignKey con Deporte
- `fecha`: Fecha y hora del evento
- `lugar`: Lugar donde se realiza el evento
- `descripcion`: Descripción del evento
- `participantes`: Relación Many-to-Many con Participante (a través de EventoParticipante)
- `fecha_creacion`: Fecha de creación del registro

### Participante
- `id`: Identificador único
- `nombre`: Nombre del participante
- `apellido`: Apellido del participante
- `email`: Email del participante (único)
- `telefono`: Teléfono del participante (opcional)
- `fecha_creacion`: Fecha de creación del registro

### EventoParticipante
- Tabla intermedia para la relación Many-to-Many entre Evento y Participante
- `evento`: Relación ForeignKey con Evento
- `participante`: Relación ForeignKey con Participante
- `fecha_inscripcion`: Fecha de inscripción
- `numero_inscripcion`: Número de inscripción (opcional)

## Requisitos

- Python 3.9 o superior
- Django 4.2.27
- SQLite (incluido en Python)

## Instalación

1. Clonar el repositorio:
```bash
git clone <url-del-repositorio>
cd arquitecturaCapas
```

2. Crear un entorno virtual:
```bash
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. Instalar dependencias:
```bash
pip install -r requirements.txt
```

4. Ejecutar migraciones:
```bash
python manage.py migrate
```

5. Crear un superusuario (opcional):
```bash
python manage.py createsuperuser
```

6. Ejecutar el servidor de desarrollo:
```bash
python manage.py runserver
```

7. Acceder a la aplicación:
   - Aplicación web: http://127.0.0.1:8000/
   - Panel de administración: http://127.0.0.1:8000/admin/

## Estructura del Proyecto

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

## Reglas de Negocio Implementadas

### Deportes
- El nombre del deporte debe ser único
- No se puede eliminar un deporte que tenga eventos asociados

### Participantes
- El email debe ser único
- El email debe tener un formato válido
- Nombre y apellido son obligatorios

### Eventos
- No se pueden crear eventos en el pasado
- No se puede cambiar la fecha de un evento al pasado
- No se pueden inscribir participantes a eventos pasados
- Un participante no puede estar inscrito dos veces en el mismo evento

## Flujo de Datos

```
Usuario → Vista → Negocio → Lógica → Repositorio → Modelo (base de datos)
            ↓
        Plantilla → Respuesta
```

## CI/CD

El proyecto incluye un pipeline de GitHub Actions (`.github/workflows/ci.yml`) que ejecuta:

- **Lint**: Verificación de código Python con flake8
- **Tests**: Ejecución de tests de Django (`python manage.py test eventos`)
- **Migrations Check**: Verificación de migraciones
- **Security Scan**: Escaneo de vulnerabilidades en dependencias
- **Build**: Verificación de construcción exitosa

## Tecnologías Utilizadas

- **Backend**: Django 4.2.27
- **Base de Datos**: SQLite
- **Frontend**: HTML5, CSS3, Bootstrap 5.3
- **CI/CD**: GitHub Actions
- **Python**: 3.9+

## Autor

@xavicrip

## Licencia

Este proyecto es de uso educativo.

