"""Reglas de negocio de participantes"""
from ..logica.participantes import ParticipanteLogica
from .errores import ReglaNegocioError


class ParticipanteNegocio:

    @staticmethod
    def obtener_todos():
        return ParticipanteLogica.listar()

    @staticmethod
    def obtener_por_id(participante_id):
        return ParticipanteLogica.buscar(participante_id)

    @staticmethod
    def _existente(participante_id):
        participante = ParticipanteLogica.buscar(participante_id)
        if not participante:
            raise ReglaNegocioError(f"No se encontró el participante con ID {participante_id}")
        return participante

    @staticmethod
    def _validar_email(email, excluir_id=None):
        if '@' not in email:
            raise ReglaNegocioError("El email no tiene un formato válido")
        if ParticipanteLogica.email_en_uso(email, excluir_id=excluir_id):
            raise ReglaNegocioError(f"Ya existe un participante con el email '{email}'")

    @classmethod
    def crear(cls, nombre, apellido, email, telefono=None):
        datos = ParticipanteLogica.preparar(nombre, apellido, email, telefono)
        for campo in ('nombre', 'apellido', 'email'):
            if not datos[campo]:
                raise ReglaNegocioError(f"El {campo} es obligatorio")
        cls._validar_email(datos['email'])
        return ParticipanteLogica.crear(datos)

    @classmethod
    def actualizar(cls, participante_id, nombre=None, apellido=None, email=None, telefono=None):
        participante = cls._existente(participante_id)
        datos = ParticipanteLogica.preparar(nombre, apellido, email, telefono)
        for campo in ('nombre', 'apellido', 'email'):
            if datos[campo] == '':
                raise ReglaNegocioError(f"El {campo} no puede estar vacío")
        if datos['email']:
            cls._validar_email(datos['email'], excluir_id=participante.id)
        return ParticipanteLogica.actualizar(participante, datos)

    @classmethod
    def eliminar(cls, participante_id):
        cls._existente(participante_id)
        return ParticipanteLogica.eliminar(participante_id)
