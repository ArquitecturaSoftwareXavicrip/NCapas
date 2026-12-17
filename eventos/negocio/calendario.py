"""Reglas de negocio de calendario y programación de encuentros"""
import datetime

from django.utils import timezone

from ..logica.calendario import EncuentroLogica
from ..logica.eventos import EventoLogica
from .errores import ReglaNegocioError


class EncuentroNegocio:

    @staticmethod
    def obtener_todos():
        return EncuentroLogica.listar()

    @staticmethod
    def obtener_por_id(encuentro_id):
        return EncuentroLogica.buscar(encuentro_id)

    @staticmethod
    def obtener_por_evento(evento_id):
        return EncuentroLogica.listar_por_evento(evento_id)

    @staticmethod
    def obtener_por_fecha(fecha):
        return EncuentroLogica.listar_por_fecha(fecha)

    @staticmethod
    def _existente(encuentro_id):
        encuentro = EncuentroLogica.buscar(encuentro_id)
        if not encuentro:
            raise ReglaNegocioError(f"No se encontró el encuentro con ID {encuentro_id}")
        return encuentro

    @staticmethod
    def _validar_evento(evento_id):
        if not EventoLogica.buscar(evento_id):
            raise ReglaNegocioError(f"No se encontró el evento con ID {evento_id}")

    @staticmethod
    def _combinar_fecha_hora(fecha, hora):
        combinada = datetime.datetime.combine(fecha, hora)
        if timezone.is_naive(combinada):
            return timezone.make_aware(combinada, timezone.get_current_timezone())
        return combinada

    @classmethod
    def _validar_horario(cls, fecha, hora, lugar, excluir_id=None, es_actualizacion=False):
        if cls._combinar_fecha_hora(fecha, hora) < timezone.now():
            mensaje = (
                "No se puede reprogramar un encuentro al pasado"
                if es_actualizacion
                else "No se pueden programar encuentros en el pasado"
            )
            raise ReglaNegocioError(mensaje)
        if EncuentroLogica.existe_conflicto(fecha, hora, lugar, excluir_id=excluir_id):
            raise ReglaNegocioError(
                f"Ya existe un encuentro programado en '{lugar}' el {fecha:%d/%m/%Y} a las {hora:%H:%M}"
            )

    @classmethod
    def crear(cls, evento_id, fecha, hora, lugar, descripcion=None):
        datos = EncuentroLogica.preparar(evento_id, fecha, hora, lugar, descripcion)
        if not datos['evento_id']:
            raise ReglaNegocioError("El evento es obligatorio")
        cls._validar_evento(datos['evento_id'])
        if not datos['fecha']:
            raise ReglaNegocioError("La fecha del encuentro es obligatoria")
        if not datos['hora']:
            raise ReglaNegocioError("La hora del encuentro es obligatoria")
        if not datos['lugar']:
            raise ReglaNegocioError("El lugar del encuentro es obligatorio")
        cls._validar_horario(datos['fecha'], datos['hora'], datos['lugar'])
        return EncuentroLogica.crear(datos)

    @classmethod
    def actualizar(cls, encuentro_id, evento_id=None, fecha=None, hora=None, lugar=None, descripcion=None):
        encuentro = cls._existente(encuentro_id)
        datos = EncuentroLogica.preparar(evento_id, fecha, hora, lugar, descripcion)
        if datos['lugar'] == '':
            raise ReglaNegocioError("El lugar del encuentro no puede estar vacío")
        if datos['evento_id'] is not None:
            cls._validar_evento(datos['evento_id'])
        fecha_efectiva = datos['fecha'] if datos['fecha'] is not None else encuentro.fecha
        hora_efectiva = datos['hora'] if datos['hora'] is not None else encuentro.hora
        lugar_efectivo = datos['lugar'] if datos['lugar'] is not None else encuentro.lugar
        cls._validar_horario(
            fecha_efectiva,
            hora_efectiva,
            lugar_efectivo,
            excluir_id=encuentro_id,
            es_actualizacion=True,
        )
        return EncuentroLogica.actualizar(encuentro, datos)

    @classmethod
    def eliminar(cls, encuentro_id):
        cls._existente(encuentro_id)
        return EncuentroLogica.eliminar(encuentro_id)
