"""Operaciones sobre participantes"""
from ..datos.repositories import ParticipanteRepository
from .utilidades import limpiar


class ParticipanteLogica:

    @staticmethod
    def preparar(nombre=None, apellido=None, email=None, telefono=None) -> dict:
        email = limpiar(email)
        return {
            'nombre': limpiar(nombre),
            'apellido': limpiar(apellido),
            'email': email.lower() if email is not None else None,
            'telefono': limpiar(telefono),
        }

    @staticmethod
    def listar():
        return ParticipanteRepository.get_all()

    @staticmethod
    def buscar(participante_id):
        return ParticipanteRepository.get_by_id(participante_id)

    @staticmethod
    def email_en_uso(email, excluir_id=None) -> bool:
        participante = ParticipanteRepository.get_by_email(email)
        return participante is not None and participante.id != excluir_id

    @staticmethod
    def crear(datos: dict):
        return ParticipanteRepository.create(**datos)

    @staticmethod
    def actualizar(participante, datos: dict):
        return ParticipanteRepository.update(participante, **datos)

    @staticmethod
    def eliminar(participante_id) -> bool:
        return ParticipanteRepository.delete(participante_id)
