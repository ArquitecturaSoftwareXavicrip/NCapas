from django.db import models
from django.core.validators import EmailValidator
from django.utils import timezone


class Deporte(models.Model):
    """Modelo para representar un deporte"""
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Deporte"
        verbose_name_plural = "Deportes"
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Equipo(models.Model):
    """Modelo para representar un equipo o club deportivo"""
    nombre = models.CharField(max_length=150, unique=True, verbose_name="Nombre")
    sigla = models.CharField(max_length=15, blank=True, null=True, verbose_name="Sigla")
    deporte = models.ForeignKey(
        Deporte,
        on_delete=models.PROTECT,
        related_name='equipos',
        verbose_name="Deporte"
    )
    ciudad = models.CharField(max_length=100, verbose_name="Ciudad")
    entrenador = models.CharField(
        max_length=150,
        blank=True,
        null=True,
        verbose_name="Entrenador / Representante"
    )
    activo = models.BooleanField(default=True, verbose_name="Activo")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Equipo"
        verbose_name_plural = "Equipos"
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.sigla})" if self.sigla else self.nombre

    @property
    def total_miembros(self) -> int:
        return len(self.miembros.all())

    @property
    def total_inscripciones(self) -> int:
        return len(self.inscripciones.all())


class Participante(models.Model):
    """Modelo para representar un participante"""
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    apellido = models.CharField(max_length=100, verbose_name="Apellido")
    email = models.EmailField(unique=True, validators=[EmailValidator()], verbose_name="Email")
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")
    equipo = models.ForeignKey(
        Equipo,
        on_delete=models.PROTECT,
        related_name='miembros',
        blank=True,
        null=True,
        verbose_name="Equipo / Club"
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Participante"
        verbose_name_plural = "Participantes"
        ordering = ['apellido', 'nombre']

    def __str__(self):
        return f"{self.nombre} {self.apellido}"

    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"


class Sede(models.Model):
    """Modelo para representar una sede o escenario deportivo"""
    TIPO_ESTADIO = 'ESTADIO'
    TIPO_COLISEO = 'COLISEO'
    TIPO_CANCHA = 'CANCHA'
    TIPO_PISCINA = 'PISCINA'
    TIPO_PISTA = 'PISTA'
    TIPO_COMPLEJO = 'COMPLEJO'
    TIPO_OTRO = 'OTRO'
    TIPOS_ESCENARIO = [
        (TIPO_ESTADIO, 'Estadio'),
        (TIPO_COLISEO, 'Coliseo'),
        (TIPO_CANCHA, 'Cancha'),
        (TIPO_PISCINA, 'Piscina'),
        (TIPO_PISTA, 'Pista'),
        (TIPO_COMPLEJO, 'Complejo Deportivo'),
        (TIPO_OTRO, 'Otro'),
    ]

    nombre = models.CharField(max_length=150, unique=True, verbose_name="Nombre")
    tipo = models.CharField(
        max_length=30,
        choices=TIPOS_ESCENARIO,
        default=TIPO_CANCHA,
        verbose_name="Tipo de Escenario"
    )
    ciudad = models.CharField(max_length=100, verbose_name="Ciudad")
    direccion = models.CharField(max_length=250, verbose_name="Dirección")
    capacidad = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Capacidad Máxima"
    )
    disponible = models.BooleanField(default=True, verbose_name="Disponible")
    observaciones = models.TextField(blank=True, null=True, verbose_name="Observaciones")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Sede"
        verbose_name_plural = "Sedes"
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.ciudad})"

    @property
    def total_eventos(self) -> int:
        return len(self.eventos.all())


class Evento(models.Model):
    """Modelo para representar un evento deportivo"""
    nombre = models.CharField(max_length=200, verbose_name="Nombre")
    deporte = models.ForeignKey(
        Deporte,
        on_delete=models.CASCADE,
        related_name='eventos',
        verbose_name="Deporte"
    )
    sede = models.ForeignKey(
        Sede,
        on_delete=models.PROTECT,
        related_name='eventos',
        blank=True,
        null=True,
        verbose_name="Sede / Escenario"
    )
    fecha = models.DateTimeField(verbose_name="Fecha del Evento")
    lugar = models.CharField(max_length=200, verbose_name="Lugar")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    participantes = models.ManyToManyField(
        Participante,
        through='EventoParticipante',
        related_name='eventos',
        verbose_name="Participantes"
    )
    cupo_maximo = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Cupo Máximo"
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Evento"
        verbose_name_plural = "Eventos"
        ordering = ['-fecha']

    def __str__(self):
        return f"{self.nombre} - {self.deporte.nombre}"

    @property
    def inscritos_activos(self) -> int:
        return sum(
            1 for insc in self.inscripciones.all()
            if insc.estado in EventoParticipante.ESTADOS_ACTIVOS
        )

    @property
    def cupos_disponibles(self):
        if self.cupo_maximo is None:
            return None
        return max(self.cupo_maximo - self.inscritos_activos, 0)

    @property
    def esta_lleno(self) -> bool:
        return self.cupo_maximo is not None and self.inscritos_activos >= self.cupo_maximo

    @property
    def es_pasado(self) -> bool:
        return self.fecha < timezone.now()


class CategoriaEvento(models.Model):
    """Categoría competitiva asociada a un evento deportivo."""
    GENERO_MIXTO = 'MIXTO'
    GENERO_MASCULINO = 'MASCULINO'
    GENERO_FEMENINO = 'FEMENINO'
    GENEROS = [
        (GENERO_MIXTO, 'Mixto'),
        (GENERO_MASCULINO, 'Masculino'),
        (GENERO_FEMENINO, 'Femenino'),
    ]

    evento = models.ForeignKey(
        Evento,
        on_delete=models.CASCADE,
        related_name='categorias',
        verbose_name="Evento"
    )
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    genero = models.CharField(
        max_length=20,
        choices=GENEROS,
        default=GENERO_MIXTO,
        verbose_name="Género"
    )
    edad_minima = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Edad Mínima"
    )
    edad_maxima = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Edad Máxima"
    )
    cupo_maximo = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Cupo Máximo"
    )
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Categoría de Evento"
        verbose_name_plural = "Categorías de Evento"
        unique_together = ['evento', 'nombre']
        ordering = ['evento', 'nombre']

    def __str__(self):
        return f"{self.nombre} ({self.evento.nombre})"

    @property
    def inscritos_activos(self) -> int:
        return sum(
            1 for insc in self.inscripciones.all()
            if insc.estado in EventoParticipante.ESTADOS_ACTIVOS
        )

    @property
    def cupos_disponibles(self):
        if self.cupo_maximo is None:
            return None
        return max(self.cupo_maximo - self.inscritos_activos, 0)

    @property
    def esta_llena(self) -> bool:
        return self.cupo_maximo is not None and self.inscritos_activos >= self.cupo_maximo

    @property
    def rango_edad_display(self) -> str:
        if self.edad_minima is not None and self.edad_maxima is not None:
            return f"{self.edad_minima} - {self.edad_maxima} años"
        if self.edad_minima is not None:
            return f"Desde {self.edad_minima} años"
        if self.edad_maxima is not None:
            return f"Hasta {self.edad_maxima} años"
        return "Libre"


class EventoParticipante(models.Model):
    """Modelo intermedio para la relación Many-to-Many entre Evento y Participante"""
    ESTADO_PENDIENTE = 'PENDIENTE'
    ESTADO_CONFIRMADA = 'CONFIRMADA'
    ESTADO_CANCELADA = 'CANCELADA'
    ESTADOS = [
        (ESTADO_PENDIENTE, 'Pendiente'),
        (ESTADO_CONFIRMADA, 'Confirmada'),
        (ESTADO_CANCELADA, 'Cancelada'),
    ]
    ESTADOS_ACTIVOS = (ESTADO_PENDIENTE, ESTADO_CONFIRMADA)

    evento = models.ForeignKey(
        Evento,
        on_delete=models.CASCADE,
        related_name='inscripciones',
        verbose_name="Evento"
    )
    participante = models.ForeignKey(
        Participante,
        on_delete=models.CASCADE,
        related_name='inscripciones',
        verbose_name="Participante"
    )
    categoria = models.ForeignKey(
        CategoriaEvento,
        on_delete=models.PROTECT,
        related_name='inscripciones',
        blank=True,
        null=True,
        verbose_name="Categoría"
    )
    equipo = models.ForeignKey(
        Equipo,
        on_delete=models.PROTECT,
        related_name='inscripciones',
        blank=True,
        null=True,
        verbose_name="Equipo / Club"
    )
    fecha_inscripcion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Inscripción")
    numero_inscripcion = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name="Número de Inscripción"
    )
    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default=ESTADO_CONFIRMADA,
        verbose_name="Estado"
    )
    observaciones = models.TextField(blank=True, null=True, verbose_name="Observaciones")

    class Meta:
        verbose_name = "Inscripción"
        verbose_name_plural = "Inscripciones"
        unique_together = ['evento', 'participante']
        constraints = [
            models.UniqueConstraint(
                fields=['evento', 'numero_inscripcion'],
                condition=models.Q(numero_inscripcion__isnull=False) & ~models.Q(numero_inscripcion=''),
                name='unique_numero_inscripcion_por_evento',
            ),
        ]
        ordering = ['-fecha_inscripcion']

    def __str__(self):
        return f"{self.participante.nombre_completo} - {self.evento.nombre}"

    @property
    def esta_activa(self) -> bool:
        return self.estado in self.ESTADOS_ACTIVOS


class Arbitro(models.Model):
    """Modelo para representar un árbitro o juez deportivo"""
    NIVEL_LOCAL = 'LOCAL'
    NIVEL_REGIONAL = 'REGIONAL'
    NIVEL_NACIONAL = 'NACIONAL'
    NIVEL_INTERNACIONAL = 'INTERNACIONAL'
    NIVELES = [
        (NIVEL_LOCAL, 'Local'),
        (NIVEL_REGIONAL, 'Regional'),
        (NIVEL_NACIONAL, 'Nacional'),
        (NIVEL_INTERNACIONAL, 'Internacional'),
    ]

    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    apellido = models.CharField(max_length=100, verbose_name="Apellido")
    email = models.EmailField(unique=True, validators=[EmailValidator()], verbose_name="Email")
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")
    licencia = models.CharField(max_length=50, unique=True, verbose_name="Número de Licencia")
    nivel = models.CharField(
        max_length=20,
        choices=NIVELES,
        default=NIVEL_LOCAL,
        verbose_name="Nivel de Certificación"
    )
    deporte = models.ForeignKey(
        Deporte,
        on_delete=models.PROTECT,
        related_name='arbitros',
        verbose_name="Deporte"
    )
    disponible = models.BooleanField(default=True, verbose_name="Disponible")
    observaciones = models.TextField(blank=True, null=True, verbose_name="Observaciones")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Árbitro"
        verbose_name_plural = "Árbitros"
        ordering = ['apellido', 'nombre']

    def __str__(self):
        return f"{self.nombre} {self.apellido} ({self.licencia})"

    @property
    def nombre_completo(self) -> str:
        return f"{self.nombre} {self.apellido}"

    @property
    def total_asignaciones(self) -> int:
        return len(self.asignaciones.all())


class EventoArbitro(models.Model):
    """Asignación de un árbitro o juez a un evento deportivo"""
    ROL_PRINCIPAL = 'PRINCIPAL'
    ROL_ASISTENTE = 'ASISTENTE'
    ROL_CRONOMETRADOR = 'CRONOMETRADOR'
    ROL_JUEZ_LINEA = 'JUEZ_LINEA'
    ROLES = [
        (ROL_PRINCIPAL, 'Árbitro Principal'),
        (ROL_ASISTENTE, 'Árbitro Asistente'),
        (ROL_CRONOMETRADOR, 'Cronometrador / Mesa'),
        (ROL_JUEZ_LINEA, 'Juez de Línea'),
    ]

    evento = models.ForeignKey(
        Evento,
        on_delete=models.CASCADE,
        related_name='asignaciones_arbitros',
        verbose_name="Evento"
    )
    arbitro = models.ForeignKey(
        Arbitro,
        on_delete=models.PROTECT,
        related_name='asignaciones',
        verbose_name="Árbitro / Juez"
    )
    rol = models.CharField(
        max_length=20,
        choices=ROLES,
        default=ROL_PRINCIPAL,
        verbose_name="Rol"
    )
    observaciones = models.TextField(blank=True, null=True, verbose_name="Observaciones")
    fecha_asignacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Asignación")

    class Meta:
        verbose_name = "Asignación de Árbitro"
        verbose_name_plural = "Asignaciones de Árbitros"
        unique_together = ['evento', 'arbitro']
        ordering = ['evento', 'rol', 'arbitro__apellido']

    def __str__(self):
        return f"{self.arbitro.nombre_completo} - {self.evento.nombre} ({self.get_rol_display()})"
