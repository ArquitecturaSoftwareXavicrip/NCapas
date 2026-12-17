# Guía del Estudiante - Sistema de Eventos Deportivos

## Índice

1. [Introducción](#introducción)
2. [¿Cómo Funciona el Proyecto?](#cómo-funciona-el-proyecto)
3. [Estructura del Proyecto](#estructura-del-proyecto)
4. [Flujo de una Petición](#flujo-de-una-petición)
5. [Cómo Agregar un Nuevo Componente](#cómo-agregar-un-nuevo-componente)
6. [Ejemplo Práctico: Agregar "Equipo"](#ejemplo-práctico-agregar-equipo)
7. [Despliegue en Docker](#despliegue-en-docker)
8. [Comandos Útiles](#comandos-útiles)
9. [Solución de Problemas](#solución-de-problemas)

---

## Introducción

Esta guía te ayudará a entender cómo funciona el Sistema de Eventos Deportivos y cómo puedes extenderlo agregando nuevos componentes siguiendo la arquitectura en 4 capas.

### Requisitos Previos

- Conocimientos básicos de Python
- Conocimientos básicos de Django
- Conocimientos básicos de HTML/CSS
- Conocimientos básicos de Docker (opcional, pero recomendado)

---

## ¿Cómo Funciona el Proyecto?

### Arquitectura en 4 Capas

Cada capa solo llama a la que está justo debajo:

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

---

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

---

## Flujo de una Petición

### Ejemplo: Crear un Evento

1. El navegador envía un POST a `/eventos/crear/`.
2. `EventoFormView` (Presentación) valida el formato con `EventoForm`.
3. `EventoNegocio.crear()` (Negocio) comprueba las reglas: nombre, lugar, deporte existente y fecha futura.
4. `EventoLogica.crear()` (Lógica) recibe los datos ya limpios.
5. `EventoRepository.create()` (Acceso a Datos) los guarda.
6. La vista muestra el mensaje de éxito y redirige a la lista.

Si una regla falla, Negocio lanza `ReglaNegocioError` y la vista muestra el mensaje en el formulario.

---

## Cómo Agregar un Nuevo Componente

Para agregar "Equipo", avanza de la capa de abajo hacia la de arriba.

### Paso 1: Modelo (Acceso a Datos)

En `eventos/datos/models.py`:

```python
class Equipo(models.Model):
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre")
    deporte = models.ForeignKey(Deporte, on_delete=models.CASCADE, related_name='equipos')
    ciudad = models.CharField(max_length=100, verbose_name="Ciudad")
    fecha_fundacion = models.DateField(blank=True, null=True, verbose_name="Fecha de Fundación")
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nombre']
```

Agrega `Equipo` a la importación de `eventos/models.py` y ejecuta:

```bash
python manage.py makemigrations
python manage.py migrate
```

### Paso 2: Repositorio (Acceso a Datos)

En `eventos/datos/repositories.py`:

```python
class EquipoRepository:

    @staticmethod
    def get_all():
        return Equipo.objects.select_related('deporte').all()

    @staticmethod
    def get_by_id(equipo_id):
        return Equipo.objects.filter(pk=equipo_id).first()

    @staticmethod
    def existe_nombre(nombre, excluir_id=None):
        return Equipo.objects.filter(nombre=nombre).exclude(pk=excluir_id).exists()

    @staticmethod
    def create(**datos):
        return Equipo.objects.create(**datos)

    @staticmethod
    def update(equipo, **datos):
        for campo, valor in datos.items():
            setattr(equipo, campo, valor)
        equipo.save()
        return equipo

    @staticmethod
    def delete(equipo_id):
        Equipo.objects.filter(pk=equipo_id).delete()
```

### Paso 3: Lógica

Crea `eventos/logica/equipos.py`:

```python
from ..datos.repositories import EquipoRepository
from .utilidades import limpiar


class EquipoLogica:

    @staticmethod
    def preparar(nombre, deporte_id, ciudad, fecha_fundacion=None):
        return {'nombre': limpiar(nombre), 'deporte_id': deporte_id,
                'ciudad': limpiar(ciudad), 'fecha_fundacion': fecha_fundacion}

    @staticmethod
    def listar():
        return EquipoRepository.get_all()

    @staticmethod
    def buscar(equipo_id):
        return EquipoRepository.get_by_id(equipo_id)

    @staticmethod
    def nombre_en_uso(nombre, excluir_id=None):
        return EquipoRepository.existe_nombre(nombre, excluir_id)

    @staticmethod
    def crear(datos):
        return EquipoRepository.create(**datos)

    @staticmethod
    def actualizar(equipo, datos):
        return EquipoRepository.update(equipo, **datos)

    @staticmethod
    def eliminar(equipo_id):
        EquipoRepository.delete(equipo_id)
```

### Paso 4: Negocio

Crea `eventos/negocio/equipos.py`:

```python
from ..logica.equipos import EquipoLogica
from .errores import ReglaNegocioError


class EquipoNegocio:

    @staticmethod
    def obtener_todos():
        return EquipoLogica.listar()

    @staticmethod
    def obtener_por_id(equipo_id):
        return EquipoLogica.buscar(equipo_id)

    @staticmethod
    def _validar(datos, excluir_id=None):
        if not datos['nombre'] or not datos['ciudad']:
            raise ReglaNegocioError("El nombre y la ciudad son obligatorios")
        if EquipoLogica.nombre_en_uso(datos['nombre'], excluir_id):
            raise ReglaNegocioError(f"Ya existe un equipo con el nombre '{datos['nombre']}'")

    @classmethod
    def crear(cls, nombre, deporte_id, ciudad, fecha_fundacion=None):
        datos = EquipoLogica.preparar(nombre, deporte_id, ciudad, fecha_fundacion)
        cls._validar(datos)
        return EquipoLogica.crear(datos)

    @classmethod
    def actualizar(cls, equipo_id, nombre, deporte_id, ciudad, fecha_fundacion=None):
        datos = EquipoLogica.preparar(nombre, deporte_id, ciudad, fecha_fundacion)
        cls._validar(datos, excluir_id=equipo_id)
        return EquipoLogica.actualizar(EquipoLogica.buscar(equipo_id), datos)

    @staticmethod
    def eliminar(equipo_id):
        EquipoLogica.eliminar(equipo_id)
```

### Paso 5: Formulario (Presentación)

En `eventos/presentacion/forms.py`:

```python
class EquipoForm(forms.Form):
    nombre = _texto('Nombre del Equipo', 'Ingrese el nombre', 100)
    deporte = forms.TypedChoiceField(label='Deporte', coerce=int,
                                     widget=forms.Select(attrs={'class': 'form-control'}))
    ciudad = _texto('Ciudad', 'Ingrese la ciudad', 100)
    fecha_fundacion = forms.DateField(
        label='Fecha de Fundación', required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'))

    def __init__(self, *args, deportes=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['deporte'].choices = [('', '---------')] + [(d.pk, d.nombre) for d in deportes]
```

### Paso 6: Vistas (Presentación)

En `eventos/presentacion/views.py`, importa `EquipoNegocio` y `EquipoForm` y hereda de las vistas base:

```python
class EquipoListView(ListaView):
    negocio = EquipoNegocio
    plantilla = 'eventos/lista_equipos.html'
    nombre_contexto = 'equipos'


class EquipoDetailView(DetalleView):
    negocio = EquipoNegocio
    plantilla = 'eventos/detalle_equipo.html'
    nombre_contexto = 'equipo'


class EquipoFormView(FormularioView):
    negocio = EquipoNegocio
    formulario = EquipoForm
    plantilla = 'eventos/crear_equipo.html'
    url_exito = 'eventos:lista_equipos'
    mensaje_creado = 'Equipo creado exitosamente.'
    mensaje_actualizado = 'Equipo actualizado exitosamente.'

    def opciones_formulario(self):
        return {'deportes': DeporteNegocio.obtener_todos()}

    def valores_iniciales(self, equipo):
        return {'nombre': equipo.nombre, 'deporte': equipo.deporte_id,
                'ciudad': equipo.ciudad, 'fecha_fundacion': equipo.fecha_fundacion}

    def datos_para_negocio(self, datos):
        datos['deporte_id'] = datos.pop('deporte')
        return datos


class EquipoDeleteView(EliminarView):
    negocio = EquipoNegocio
    plantilla = 'eventos/eliminar_equipo.html'
    url_exito = 'eventos:lista_equipos'
    mensaje = 'Equipo eliminado exitosamente.'
```

### Paso 7: URLs (Presentación)

En `eventos/presentacion/urls.py`:

```python
path('equipos/', views.EquipoListView.as_view(), name='lista_equipos'),
path('equipos/crear/', views.EquipoFormView.as_view(), name='crear_equipo'),
path('equipos/<int:pk>/', views.EquipoDetailView.as_view(), name='detalle_equipo'),
path('equipos/<int:pk>/editar/', views.EquipoFormView.as_view(), name='editar_equipo'),
path('equipos/<int:pk>/eliminar/', views.EquipoDeleteView.as_view(), name='eliminar_equipo'),
```

### Paso 8: Crear los Templates

**Archivo**: `eventos/presentacion/templates/eventos/lista_equipos.html`

```html
{% extends 'eventos/base.html' %}

{% block title %}Equipos - Sistema de Eventos Deportivos{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-4">
    <h1>Lista de Equipos</h1>
    <a href="{% url 'eventos:crear_equipo' %}" class="btn btn-primary">Crear Equipo</a>
</div>

{% if equipos %}
<div class="table-responsive">
    <table class="table table-striped table-hover">
        <thead class="table-dark">
            <tr>
                <th>ID</th>
                <th>Nombre</th>
                <th>Deporte</th>
                <th>Ciudad</th>
                <th>Fecha de Fundación</th>
                <th>Acciones</th>
            </tr>
        </thead>
        <tbody>
            {% for equipo in equipos %}
            <tr>
                <td>{{ equipo.id }}</td>
                <td><strong>{{ equipo.nombre }}</strong></td>
                <td>{{ equipo.deporte.nombre }}</td>
                <td>{{ equipo.ciudad }}</td>
                <td>{{ equipo.fecha_fundacion|date:"d/m/Y"|default:"-" }}</td>
                <td>
                    <a href="{% url 'eventos:detalle_equipo' equipo.pk %}" class="btn btn-sm btn-info">Ver</a>
                    <a href="{% url 'eventos:editar_equipo' equipo.pk %}" class="btn btn-sm btn-warning">Editar</a>
                    <a href="{% url 'eventos:eliminar_equipo' equipo.pk %}" class="btn btn-sm btn-danger">Eliminar</a>
                </td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
</div>
{% else %}
<div class="alert alert-info">
    No hay equipos registrados. <a href="{% url 'eventos:crear_equipo' %}">Crear el primero</a>
</div>
{% endif %}
{% endblock %}
```

**Archivo**: `eventos/presentacion/templates/eventos/crear_equipo.html`

```html
{% extends 'eventos/base.html' %}

{% block title %}{% if object %}Editar{% else %}Crear{% endif %} Equipo - Sistema de Eventos Deportivos{% endblock %}

{% block content %}
<div class="row">
    <div class="col-md-8 mx-auto">
        <h1>{% if object %}Editar Equipo{% else %}Crear Nuevo Equipo{% endif %}</h1>
        <form method="post" class="mt-4">
            {% csrf_token %}
            <div class="mb-3">
                <label for="{{ form.nombre.id_for_label }}" class="form-label">{{ form.nombre.label }}</label>
                {{ form.nombre }}
                {% if form.nombre.errors %}
                    <div class="text-danger">{{ form.nombre.errors }}</div>
                {% endif %}
            </div>
            <div class="mb-3">
                <label for="{{ form.deporte.id_for_label }}" class="form-label">{{ form.deporte.label }}</label>
                {{ form.deporte }}
                {% if form.deporte.errors %}
                    <div class="text-danger">{{ form.deporte.errors }}</div>
                {% endif %}
            </div>
            <div class="mb-3">
                <label for="{{ form.ciudad.id_for_label }}" class="form-label">{{ form.ciudad.label }}</label>
                {{ form.ciudad }}
                {% if form.ciudad.errors %}
                    <div class="text-danger">{{ form.ciudad.errors }}</div>
                {% endif %}
            </div>
            <div class="mb-3">
                <label for="{{ form.fecha_fundacion.id_for_label }}" class="form-label">{{ form.fecha_fundacion.label }}</label>
                {{ form.fecha_fundacion }}
                {% if form.fecha_fundacion.errors %}
                    <div class="text-danger">{{ form.fecha_fundacion.errors }}</div>
                {% endif %}
            </div>
            <div class="d-grid gap-2 d-md-flex justify-content-md-end">
                <a href="{% url 'eventos:lista_equipos' %}" class="btn btn-secondary">Cancelar</a>
                <button type="submit" class="btn btn-primary">{% if object %}Actualizar{% else %}Crear{% endif %}</button>
            </div>
        </form>
    </div>
</div>
{% endblock %}
```

**Archivo**: `eventos/presentacion/templates/eventos/detalle_equipo.html`

```html
{% extends 'eventos/base.html' %}

{% block title %}Detalle de Equipo - Sistema de Eventos Deportivos{% endblock %}

{% block content %}
{% if equipo %}
<div class="row">
    <div class="col-md-8">
        <h1>{{ equipo.nombre }}</h1>
        <div class="card mt-4">
            <div class="card-body">
                <h5 class="card-title">Información del Equipo</h5>
                <p><strong>Deporte:</strong> {{ equipo.deporte.nombre }}</p>
                <p><strong>Ciudad:</strong> {{ equipo.ciudad }}</p>
                <p><strong>Fecha de Fundación:</strong> {{ equipo.fecha_fundacion|date:"d/m/Y"|default:"No registrada" }}</p>
                <p><strong>Fecha de Creación:</strong> {{ equipo.fecha_creacion|date:"d/m/Y H:i" }}</p>
            </div>
        </div>
    </div>
    <div class="col-md-4">
        <div class="card">
            <div class="card-body">
                <h5 class="card-title">Acciones</h5>
                <a href="{% url 'eventos:editar_equipo' equipo.pk %}" class="btn btn-warning w-100 mb-2">Editar</a>
                <a href="{% url 'eventos:eliminar_equipo' equipo.pk %}" class="btn btn-danger w-100 mb-2">Eliminar</a>
                <a href="{% url 'eventos:lista_equipos' %}" class="btn btn-secondary w-100">Volver a Lista</a>
            </div>
        </div>
    </div>
</div>
{% else %}
<div class="alert alert-warning">
    Equipo no encontrado.
</div>
{% endif %}
{% endblock %}
```

**Archivo**: `eventos/presentacion/templates/eventos/eliminar_equipo.html`

```html
{% extends 'eventos/base.html' %}

{% block title %}Eliminar Equipo - Sistema de Eventos Deportivos{% endblock %}

{% block content %}
<div class="row">
    <div class="col-md-6 mx-auto">
        <div class="card">
            <div class="card-body">
                <h2 class="card-title">¿Está seguro de eliminar este equipo?</h2>
                <p class="card-text">
                    <strong>Nombre:</strong> {{ object.nombre }}<br>
                    <strong>Deporte:</strong> {{ object.deporte.nombre }}<br>
                    <strong>Ciudad:</strong> {{ object.ciudad }}
                </p>
                <form method="post">
                    {% csrf_token %}
                    <div class="d-grid gap-2 d-md-flex justify-content-md-end">
                        <a href="{% url 'eventos:lista_equipos' %}" class="btn btn-secondary">Cancelar</a>
                        <button type="submit" class="btn btn-danger">Eliminar</button>
                    </div>
                </form>
            </div>
        </div>
    </div>
</div>
{% endblock %}
```

### Paso 9: Registrar en el Admin

**Archivo**: `eventos/admin.py`

```python
from .datos.models import Deporte, Evento, Participante, Equipo

@admin.register(Equipo)
class EquipoAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'deporte', 'ciudad', 'fecha_fundacion', 'fecha_creacion')
    list_filter = ('deporte', 'ciudad', 'fecha_creacion')
    search_fields = ('nombre', 'ciudad')
    ordering = ('nombre',)
```

### Paso 10: Actualizar la Navegación

**Archivo**: `eventos/presentacion/templates/eventos/base.html`

Agregar en el menú de navegación:

```html
<li class="nav-item dropdown">
    <a class="nav-link dropdown-toggle" href="#" id="equiposDropdown" role="button" data-bs-toggle="dropdown">
        Equipos
    </a>
    <ul class="dropdown-menu">
        <li><a class="dropdown-item" href="{% url 'eventos:lista_equipos' %}">Listar</a></li>
        <li><a class="dropdown-item" href="{% url 'eventos:crear_equipo' %}">Crear</a></li>
    </ul>
</li>
```

### Resumen del Proceso

1. Modelo → `makemigrations` → `migrate`
2. Repositorio
3. Lógica
4. Negocio
5. Formulario, vistas y URLs
6. Plantillas, admin y navegación
7. Pruebas: `python manage.py test eventos`

---

## Despliegue en Docker

Docker permite ejecutar la aplicación en un contenedor aislado, facilitando el despliegue en cualquier entorno.

### Requisitos

- Docker instalado
- Docker Compose instalado (opcional, pero recomendado)

### Paso 1: Crear el Dockerfile

**Archivo**: `Dockerfile`

```dockerfile
# Usar imagen base de Python
FROM python:3.10-slim

# Establecer directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copiar archivos de requisitos
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código de la aplicación
COPY . .

# Exponer el puerto 8000
EXPOSE 8000

# Comando para ejecutar la aplicación
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

### Paso 2: Crear docker-compose.yml

**Archivo**: `docker-compose.yml`

```yaml
version: '3.8'

services:
  web:
    build: .
    command: python manage.py runserver 0.0.0.0:8000
    volumes:
      - .:/app
      - static_volume:/app/staticfiles
    ports:
      - "8000:8000"
    environment:
      - DEBUG=1
      - SECRET_KEY=django-insecure-change-in-production
    depends_on:
      - db

  db:
    image: postgres:15-alpine
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      - POSTGRES_DB=eventos_db
      - POSTGRES_USER=eventos_user
      - POSTGRES_PASSWORD=eventos_pass
    ports:
      - "5432:5432"

volumes:
  postgres_data:
  static_volume:
```

### Paso 3: Actualizar settings.py para PostgreSQL

Si quieres usar PostgreSQL en Docker, actualiza `settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', 'eventos_db'),
        'USER': os.environ.get('DB_USER', 'eventos_user'),
        'PASSWORD': os.environ.get('DB_PASSWORD', 'eventos_pass'),
        'HOST': os.environ.get('DB_HOST', 'db'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}
```

O mantén SQLite para desarrollo:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

### Paso 4: Crear .dockerignore

**Archivo**: `.dockerignore`

```
venv/
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
*.so
*.egg
*.egg-info
dist/
build/
.git
.gitignore
.env
db.sqlite3
*.log
.DS_Store
```

### Paso 5: Construir y Ejecutar

**Opción A: Usando Docker Compose (Recomendado)**

```bash
# Construir las imágenes
docker-compose build

# Ejecutar los contenedores
docker-compose up

# Ejecutar en segundo plano
docker-compose up -d

# Ver logs
docker-compose logs -f

# Detener los contenedores
docker-compose down

# Detener y eliminar volúmenes
docker-compose down -v
```

**Opción B: Usando Docker directamente**

```bash
# Construir la imagen
docker build -t eventos-deportivos .

# Ejecutar el contenedor
docker run -p 8000:8000 eventos-deportivos

# Ejecutar con volúmenes (para desarrollo)
docker run -p 8000:8000 -v $(pwd):/app eventos-deportivos
```

### Paso 6: Ejecutar Migraciones en Docker

```bash
# Con docker-compose
docker-compose exec web python manage.py migrate

# Con docker
docker exec -it <container_id> python manage.py migrate
```

### Paso 7: Crear Superusuario en Docker

```bash
# Con docker-compose
docker-compose exec web python manage.py createsuperuser

# Con docker
docker exec -it <container_id> python manage.py createsuperuser
```

### Acceder a la Aplicación

Una vez que los contenedores estén corriendo:

- **Aplicación web**: http://localhost:8000
- **Admin**: http://localhost:8000/admin

---

## Comandos Útiles

### Desarrollo Local

```bash
# Activar entorno virtual
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Instalar dependencias
pip install -r requirements.txt

# Crear migraciones
python manage.py makemigrations

# Aplicar migraciones
python manage.py migrate

# Ejecutar servidor de desarrollo
python manage.py runserver

# Crear superusuario
python manage.py createsuperuser

# Recolectar archivos estáticos
python manage.py collectstatic

# Verificar configuración
python manage.py check
```

### Docker

```bash
# Ver contenedores corriendo
docker ps

# Ver todos los contenedores
docker ps -a

# Ver logs
docker logs <container_id>

# Entrar al contenedor
docker exec -it <container_id> /bin/bash

# Limpiar imágenes no usadas
docker system prune -a
```

### Git

```bash
# Ver estado
git status

# Agregar archivos
git add .

# Commit
git commit -m "Descripción del cambio"

# Push
git push origin main
```

---

## Solución de Problemas

### Error: "No module named 'eventos'"

**Solución**: Asegúrate de estar en el directorio raíz del proyecto y que el entorno virtual esté activado.

### Error: "Table doesn't exist"

**Solución**: Ejecuta las migraciones:
```bash
python manage.py migrate
```

### Error: "Port 8000 already in use"

**Solución**: Usa otro puerto:
```bash
python manage.py runserver 8001
```

### Error en Docker: "Cannot connect to database"

**Solución**: Verifica que el contenedor de base de datos esté corriendo:
```bash
docker-compose ps
docker-compose up db
```

### Error: "Static files not found"

**Solución**: Recolecta archivos estáticos:
```bash
python manage.py collectstatic
```

### Error: "TemplateDoesNotExist"

**Solución**: Verifica que el template esté en la ruta correcta:
```
eventos/presentacion/templates/eventos/nombre_template.html
```

---

## Recursos Adicionales

- [Documentación de Django](https://docs.djangoproject.com/)
- [Documentación de Docker](https://docs.docker.com/)
- [Documentación de Docker Compose](https://docs.docker.com/compose/)
- [Arquitectura.md](./Arquitectura.md) - Documentación detallada de la arquitectura

---

## Conclusión

Esta guía te ha mostrado:

1. ✅ Cómo funciona el proyecto y su arquitectura
2. ✅ Cómo agregar nuevos componentes siguiendo las 4 capas
3. ✅ Ejemplo completo de agregar "Equipo"
4. ✅ Cómo desplegar en Docker

Recuerda siempre seguir el orden de las capas:
**Acceso a Datos** → **Lógica** → **Negocio** → **Presentación**

¡Buena suerte con tu desarrollo! 🚀

---

**Creado por**: @xavicrip  
**Fecha**: 2024  
**Versión**: 1.0

