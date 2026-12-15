from django.contrib import admin
from .models import Deporte, Evento, Participante, EventoParticipante, Sede


@admin.register(Deporte)
class DeporteAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'fecha_creacion')
    list_filter = ('fecha_creacion',)
    search_fields = ('nombre', 'descripcion')
    ordering = ('nombre',)


@admin.register(Participante)
class ParticipanteAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'apellido', 'email', 'telefono', 'fecha_creacion')
    list_filter = ('fecha_creacion',)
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


@admin.register(EventoParticipante)
class EventoParticipanteAdmin(admin.ModelAdmin):
    list_display = ('id', 'evento', 'participante', 'numero_inscripcion', 'estado', 'fecha_inscripcion')
    list_filter = ('estado', 'fecha_inscripcion', 'evento')
    search_fields = (
        'evento__nombre',
        'participante__nombre',
        'participante__apellido',
        'numero_inscripcion',
        'observaciones',
    )
    ordering = ('-fecha_inscripcion',)
