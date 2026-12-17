from typing import Optional

from django.db.models import QuerySet

from .modelos_calendario import Encuentro


class EncuentroRepository:
    """Repositorio para operaciones de acceso a datos de Encuentro"""

    @staticmethod
    def get_all() -> QuerySet[Encuentro]:
        """Obtener todos los encuentros ordenados por fecha y hora"""
        return Encuentro.objects.select_related('evento', 'evento__deporte').order_by('fecha', 'hora')

    @staticmethod
    def get_by_id(encuentro_id: int) -> Optional[Encuentro]:
        """Obtener un encuentro por su ID"""
        return (
            Encuentro.objects.select_related('evento', 'evento__deporte')
            .filter(pk=encuentro_id)
            .first()
        )

    @staticmethod
    def get_by_evento(evento_id: int) -> QuerySet[Encuentro]:
        """Obtener los encuentros de un evento ordenados por fecha y hora"""
        return (
            Encuentro.objects.filter(evento_id=evento_id)
            .select_related('evento', 'evento__deporte')
            .order_by('fecha', 'hora')
        )

    @staticmethod
    def get_by_fecha(fecha) -> QuerySet[Encuentro]:
        """Obtener los encuentros programados en una fecha específica"""
        return (
            Encuentro.objects.filter(fecha=fecha)
            .select_related('evento', 'evento__deporte')
            .order_by('fecha', 'hora')
        )

    @staticmethod
    def existe_en_horario(fecha, hora, lugar: str, excluir_id: int = None) -> bool:
        """Indicar si ya existe un encuentro en el mismo lugar, fecha y hora"""
        consulta = Encuentro.objects.filter(fecha=fecha, hora=hora, lugar__iexact=lugar)
        if excluir_id is not None:
            consulta = consulta.exclude(pk=excluir_id)
        return consulta.exists()

    @staticmethod
    def create(evento_id: int, fecha, hora, lugar: str, descripcion: str = None) -> Encuentro:
        """Crear un nuevo encuentro"""
        return Encuentro.objects.create(
            evento_id=evento_id,
            fecha=fecha,
            hora=hora,
            lugar=lugar,
            descripcion=descripcion,
        )

    @staticmethod
    def update(
        encuentro: Encuentro,
        evento_id: int = None,
        fecha=None,
        hora=None,
        lugar: str = None,
        descripcion: str = None,
    ) -> Encuentro:
        """Actualizar un encuentro existente"""
        if evento_id is not None:
            encuentro.evento_id = evento_id
        if fecha is not None:
            encuentro.fecha = fecha
        if hora is not None:
            encuentro.hora = hora
        if lugar is not None:
            encuentro.lugar = lugar
        if descripcion is not None:
            encuentro.descripcion = descripcion
        encuentro.save()
        return encuentro

    @staticmethod
    def delete(encuentro_id: int) -> bool:
        """Eliminar un encuentro por su ID"""
        eliminados, _ = Encuentro.objects.filter(pk=encuentro_id).delete()
        return eliminados > 0
