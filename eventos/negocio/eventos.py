"""Reglas de negocio de eventos e inscripciones"""
from django.utils import timezone

from ..logica.deportes import DeporteLogica
from ..logica.eventos import EventoLogica
from ..logica.participantes import ParticipanteLogica
from .errores import ReglaNegocioError


class EventoNegocio:

    @staticmethod
    def obtener_todos():
        return EventoLogica.listar()

    @staticmethod
    def obtener_por_id(evento_id):
        return EventoLogica.buscar(evento_id)

    @staticmethod
    def obtener_futuros():
        return EventoLogica.listar_futuros()

    @staticmethod
    def obtener_pasados():
        return EventoLogica.listar_pasados()

    @staticmethod
    def obtener_por_deporte(deporte_id):
        return EventoLogica.listar_por_deporte(deporte_id)

    @staticmethod
    def obtener_por_participante(participante_id):
        return EventoLogica.listar_por_participante(participante_id)

    @staticmethod
    def _existente(evento_id):
        evento = EventoLogica.buscar(evento_id)
        if not evento:
            raise ReglaNegocioError(f"No se encontró el evento con ID {evento_id}")
        return evento

    @staticmethod
    def _validar_deporte(deporte_id):
        if not DeporteLogica.buscar(deporte_id):
            raise ReglaNegocioError(f"No se encontró el deporte con ID {deporte_id}")

    @classmethod
    def crear(cls, nombre, deporte_id, fecha, lugar, descripcion=None):
        datos = EventoLogica.preparar(nombre, deporte_id, fecha, lugar, descripcion)
        if not datos['nombre']:
            raise ReglaNegocioError("El nombre del evento es obligatorio")
        if not datos['lugar']:
            raise ReglaNegocioError("El lugar del evento es obligatorio")
        cls._validar_deporte(deporte_id)
        if fecha and fecha < timezone.now():
            raise ReglaNegocioError("No se pueden crear eventos en el pasado")
        return EventoLogica.crear(datos)

    @classmethod
    def actualizar(cls, evento_id, nombre=None, deporte_id=None, fecha=None, lugar=None, descripcion=None):
        evento = cls._existente(evento_id)
        datos = EventoLogica.preparar(nombre, deporte_id, fecha, lugar, descripcion)
        if datos['nombre'] == '':
            raise ReglaNegocioError("El nombre del evento no puede estar vacío")
        if datos['lugar'] == '':
            raise ReglaNegocioError("El lugar del evento no puede estar vacío")
        if deporte_id:
            cls._validar_deporte(deporte_id)
        if fecha and fecha < timezone.now():
            raise ReglaNegocioError("No se puede cambiar la fecha del evento al pasado")
        return EventoLogica.actualizar(evento, datos)

    @classmethod
    def eliminar(cls, evento_id):
        cls._existente(evento_id)
        return EventoLogica.eliminar(evento_id)

    @classmethod
    def inscribir_participante(cls, evento_id, participante_id, numero_inscripcion=None):
        evento = cls._existente(evento_id)
        participante = ParticipanteLogica.buscar(participante_id)
        if not participante:
            raise ReglaNegocioError(f"No se encontró el participante con ID {participante_id}")
        if EventoLogica.esta_inscrito(evento_id, participante_id):
            raise ReglaNegocioError(
                f"El participante '{participante.nombre_completo}' ya está inscrito en este evento"
            )
        if evento.fecha < timezone.now():
            raise ReglaNegocioError("No se pueden inscribir participantes a eventos pasados")
        EventoLogica.inscribir(evento_id, participante_id, numero_inscripcion)
        return True

    @classmethod
    def desinscribir_participante(cls, evento_id, participante_id):
        cls._existente(evento_id)
        if not ParticipanteLogica.buscar(participante_id):
            raise ReglaNegocioError(f"No se encontró el participante con ID {participante_id}")
        return EventoLogica.desinscribir(evento_id, participante_id)
