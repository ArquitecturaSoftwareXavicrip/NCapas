"""Reglas de negocio de deportes"""
from ..logica.deportes import DeporteLogica
from .errores import ReglaNegocioError


class DeporteNegocio:

    @staticmethod
    def obtener_todos():
        return DeporteLogica.listar()

    @staticmethod
    def obtener_por_id(deporte_id):
        return DeporteLogica.buscar(deporte_id)

    @staticmethod
    def _existente(deporte_id):
        deporte = DeporteLogica.buscar(deporte_id)
        if not deporte:
            raise ReglaNegocioError(f"No se encontró el deporte con ID {deporte_id}")
        return deporte

    @staticmethod
    def crear(nombre, descripcion=None):
        datos = DeporteLogica.preparar(nombre, descripcion)
        if not datos['nombre']:
            raise ReglaNegocioError("El nombre del deporte es obligatorio")
        if DeporteLogica.nombre_en_uso(datos['nombre']):
            raise ReglaNegocioError(f"Ya existe un deporte con el nombre '{datos['nombre']}'")
        return DeporteLogica.crear(datos)

    @classmethod
    def actualizar(cls, deporte_id, nombre=None, descripcion=None):
        deporte = cls._existente(deporte_id)
        datos = DeporteLogica.preparar(nombre, descripcion)
        if datos['nombre'] == '':
            raise ReglaNegocioError("El nombre del deporte no puede estar vacío")
        if datos['nombre'] and DeporteLogica.nombre_en_uso(datos['nombre'], excluir_id=deporte.id):
            raise ReglaNegocioError(f"Ya existe otro deporte con el nombre '{datos['nombre']}'")
        return DeporteLogica.actualizar(deporte, datos)

    @classmethod
    def eliminar(cls, deporte_id):
        deporte = cls._existente(deporte_id)
        if DeporteLogica.tiene_eventos(deporte_id):
            raise ReglaNegocioError(
                f"No se puede eliminar el deporte '{deporte.nombre}' porque tiene eventos asociados"
            )
        return DeporteLogica.eliminar(deporte_id)
