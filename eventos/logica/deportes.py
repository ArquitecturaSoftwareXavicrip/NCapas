"""Operaciones sobre deportes"""
from ..datos.repositories import DeporteRepository, EventoRepository
from .utilidades import limpiar


class DeporteLogica:

    @staticmethod
    def preparar(nombre=None, descripcion=None) -> dict:
        return {'nombre': limpiar(nombre), 'descripcion': limpiar(descripcion)}

    @staticmethod
    def listar():
        return DeporteRepository.get_all()

    @staticmethod
    def buscar(deporte_id):
        return DeporteRepository.get_by_id(deporte_id)

    @staticmethod
    def nombre_en_uso(nombre, excluir_id=None) -> bool:
        deporte = DeporteRepository.get_by_nombre(nombre)
        return deporte is not None and deporte.id != excluir_id

    @staticmethod
    def tiene_eventos(deporte_id) -> bool:
        return EventoRepository.get_by_deporte(deporte_id).exists()

    @staticmethod
    def crear(datos: dict):
        return DeporteRepository.create(**datos)

    @staticmethod
    def actualizar(deporte, datos: dict):
        return DeporteRepository.update(deporte, **datos)

    @staticmethod
    def eliminar(deporte_id) -> bool:
        return DeporteRepository.delete(deporte_id)
