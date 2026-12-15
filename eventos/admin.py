from django.contrib import admin
from .models import (
    Deporte,
    Evento,
    Participante,
    EventoParticipante,
    Sede,
    CategoriaEvento,
    Equipo,
    Arbitro,
    EventoArbitro,
)


@admin.register(Deporte)
class DeporteAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'fecha_creacion')
    list_filter = ('fecha_creacion',)
    search_fields = ('nombre', 'descripcion')
    ordering = ('nombre',)


@admin.register(Equipo)
class EquipoAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'nombre',
        'sigla',
        'deporte',
        'ciudad',
        'entrenador',
        'activo',
        'fecha_creacion',
    )
    list_filter = ('deporte', 'ciudad', 'activo')
    search_fields = ('nombre', 'sigla', 'ciudad', 'entrenador', 'descripcion')
    ordering = ('nombre',)


@admin.register(Participante)
class ParticipanteAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'apellido', 'email', 'telefono', 'equipo', 'fecha_creacion')
    list_filter = ('equipo', 'fecha_creacion')
    search_fields = ('nombre', 'apellido', 'email')
    ordering = ('apellido', 'nombre')


@admin.register(Sede)
class SedeAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'tipo', 'ciudad', 'capacidad', 'disponible', 'fecha_creacion')
    list_filter = ('tipo', 'ciudad', 'disponible')
    search_fields = ('nombre', 'ciudad', 'direccion', 'observaciones')
    ordering = ('nombre',)


@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'deporte', 'sede', 'fecha', 'lugar', 'cupo_maximo', 'fecha_creacion')
    list_filter = ('deporte', 'sede', 'fecha', 'fecha_creacion')
    search_fields = ('nombre', 'lugar', 'descripcion')
    ordering = ('-fecha',)
    filter_horizontal = ('participantes',)
    date_hierarchy = 'fecha'


@admin.register(CategoriaEvento)
class CategoriaEventoAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'nombre',
        'evento',
        'genero',
        'edad_minima',
        'edad_maxima',
        'cupo_maximo',
        'fecha_creacion',
    )
    list_filter = ('genero', 'evento', 'fecha_creacion')
    search_fields = ('nombre', 'evento__nombre', 'descripcion')
    ordering = ('evento', 'nombre')


@admin.register(EventoParticipante)
class EventoParticipanteAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'evento',
        'participante',
        'categoria',
        'equipo',
        'numero_inscripcion',
        'estado',
        'fecha_inscripcion',
    )
    list_filter = ('estado', 'categoria', 'equipo', 'fecha_inscripcion', 'evento')
    search_fields = (
        'evento__nombre',
        'participante__nombre',
        'participante__apellido',
        'numero_inscripcion',
        'observaciones',
    )
    ordering = ('-fecha_inscripcion',)


@admin.register(Arbitro)
class ArbitroAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'nombre',
        'apellido',
        'licencia',
        'nivel',
        'deporte',
        'email',
        'disponible',
        'fecha_creacion',
    )
    list_filter = ('nivel', 'deporte', 'disponible', 'fecha_creacion')
    search_fields = ('nombre', 'apellido', 'email', 'licencia', 'observaciones')
    ordering = ('apellido', 'nombre')


@admin.register(EventoArbitro)
class EventoArbitroAdmin(admin.ModelAdmin):
    list_display = ('id', 'evento', 'arbitro', 'rol', 'fecha_asignacion')
    list_filter = ('rol', 'evento', 'fecha_asignacion')
    search_fields = (
        'evento__nombre',
        'arbitro__nombre',
        'arbitro__apellido',
        'arbitro__licencia',
        'observaciones',
    )
    ordering = ('-fecha_asignacion',)
