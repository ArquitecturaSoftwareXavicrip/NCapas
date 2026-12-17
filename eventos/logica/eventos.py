"""Operaciones sobre eventos e inscripciones"""
from ..datos.repositories import EventoRepository
from .utilidades import limpiar


class EventoLogica:

    @staticmethod
    def preparar(nombre=None, deporte_id=None, fecha=None, lugar=None, descripcion=None) -> dict:
        return {
            'nombre': limpiar(nombre),
            'deporte_id': deporte_id,
            'fecha': fecha,
            'lugar': limpiar(lugar),
            'descripcion': limpiar(descripcion),
        }

    @staticmethod
    def listar():
        return EventoRepository.get_all()

    @staticmethod
    def buscar(evento_id):
        return EventoRepository.get_by_id(evento_id)

    @staticmethod
    def listar_futuros():
        return EventoRepository.get_futuros()

    @staticmethod
    def listar_pasados():
        return EventoRepository.get_pasados()

    @staticmethod
    def listar_por_deporte(deporte_id):
        return EventoRepository.get_by_deporte(deporte_id)

    @staticmethod
    def listar_por_participante(participante_id):
        return EventoRepository.get_by_participante(participante_id)

    @staticmethod
    def crear(datos: dict):
        return EventoRepository.create(**datos)

    @staticmethod
    def actualizar(evento, datos: dict):
        return EventoRepository.update(evento, **datos)

    @staticmethod
    def eliminar(evento_id) -> bool:
        return EventoRepository.delete(evento_id)

    @staticmethod
    def esta_inscrito(evento_id, participante_id) -> bool:
        return EventoRepository.existe_inscripcion(evento_id, participante_id)

    @staticmethod
    def inscribir(evento_id, participante_id, numero_inscripcion=None):
        return EventoRepository.agregar_participante(evento_id, participante_id, limpiar(numero_inscripcion))

    @staticmethod
    def desinscribir(evento_id, participante_id) -> bool:
        return EventoRepository.remover_participante(evento_id, participante_id)
