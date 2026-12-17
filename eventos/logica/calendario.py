"""Operaciones sobre el calendario y programación de encuentros"""
from ..datos.repositorio_calendario import EncuentroRepository
from .utilidades import limpiar


class EncuentroLogica:

    @staticmethod
    def preparar(evento_id=None, fecha=None, hora=None, lugar=None, descripcion=None) -> dict:
        return {
            'evento_id': evento_id,
            'fecha': fecha,
            'hora': hora,
            'lugar': limpiar(lugar),
            'descripcion': limpiar(descripcion),
        }

    @staticmethod
    def listar():
        return EncuentroRepository.get_all()

    @staticmethod
    def buscar(encuentro_id):
        return EncuentroRepository.get_by_id(encuentro_id)

    @staticmethod
    def listar_por_evento(evento_id):
        return EncuentroRepository.get_by_evento(evento_id)

    @staticmethod
    def listar_por_fecha(fecha):
        return EncuentroRepository.get_by_fecha(fecha)

    @staticmethod
    def existe_conflicto(fecha, hora, lugar, excluir_id=None) -> bool:
        return EncuentroRepository.existe_en_horario(fecha, hora, lugar, excluir_id)

    @staticmethod
    def crear(datos: dict):
        return EncuentroRepository.create(**datos)

    @staticmethod
    def actualizar(encuentro, datos: dict):
        return EncuentroRepository.update(encuentro, **datos)

    @staticmethod
    def eliminar(encuentro_id) -> bool:
        return EncuentroRepository.delete(encuentro_id)
