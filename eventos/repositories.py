from typing import Optional
from django.db.models import QuerySet, Sum
from .models import (
    Deporte,
    Evento,
    Participante,
    EventoParticipante,
    Sede,
    CategoriaEvento,
    Equipo,
    Arbitro,
    EventoArbitro,
)


class DeporteRepository:
    """Repositorio para operaciones de acceso a datos de Deporte"""

    @staticmethod
    def get_all() -> QuerySet[Deporte]:
        """Obtener todos los deportes"""
        return Deporte.objects.all()

    @staticmethod
    def get_by_id(deporte_id: int) -> Optional[Deporte]:
        """Obtener un deporte por su ID"""
        try:
            return Deporte.objects.get(pk=deporte_id)
        except Deporte.DoesNotExist:
            return None

    @staticmethod
    def get_by_nombre(nombre: str) -> Optional[Deporte]:
        """Obtener un deporte por su nombre"""
        try:
            return Deporte.objects.get(nombre=nombre)
        except Deporte.DoesNotExist:
            return None

    @staticmethod
    def create(nombre: str, descripcion: str = None) -> Deporte:
        """Crear un nuevo deporte"""
        return Deporte.objects.create(nombre=nombre, descripcion=descripcion)

    @staticmethod
    def update(deporte: Deporte, nombre: str = None, descripcion: str = None) -> Deporte:
        """Actualizar un deporte existente"""
        if nombre:
            deporte.nombre = nombre
        if descripcion is not None:
            deporte.descripcion = descripcion
        deporte.save()
        return deporte

    @staticmethod
    def delete(deporte_id: int) -> bool:
        """Eliminar un deporte por su ID"""
        try:
            deporte = Deporte.objects.get(pk=deporte_id)
            deporte.delete()
            return True
        except Deporte.DoesNotExist:
            return False


class ParticipanteRepository:
    """Repositorio para operaciones de acceso a datos de Participante"""

    @staticmethod
    def _base_queryset() -> QuerySet[Participante]:
        return Participante.objects.select_related('equipo')

    @staticmethod
    def get_all() -> QuerySet[Participante]:
        """Obtener todos los participantes"""
        return ParticipanteRepository._base_queryset().all()

    @staticmethod
    def get_by_id(participante_id: int) -> Optional[Participante]:
        """Obtener un participante por su ID"""
        try:
            return ParticipanteRepository._base_queryset().get(pk=participante_id)
        except Participante.DoesNotExist:
            return None

    @staticmethod
    def get_by_email(email: str) -> Optional[Participante]:
        """Obtener un participante por su email"""
        try:
            return ParticipanteRepository._base_queryset().get(email=email)
        except Participante.DoesNotExist:
            return None

    @staticmethod
    def get_by_equipo(equipo_id: int) -> QuerySet[Participante]:
        """Obtener participantes afiliados a un equipo"""
        return ParticipanteRepository._base_queryset().filter(equipo_id=equipo_id)

    @staticmethod
    def create(nombre: str, apellido: str, email: str,
               telefono: str = None, equipo_id: int = None) -> Participante:
        """Crear un nuevo participante"""
        return Participante.objects.create(
            nombre=nombre,
            apellido=apellido,
            email=email,
            telefono=telefono,
            equipo_id=equipo_id,
        )

    @staticmethod
    def update(participante: Participante, nombre: str = None, apellido: str = None,
               email: str = None, telefono: str = None,
               equipo_id: int = None, actualizar_equipo: bool = False) -> Participante:
        """Actualizar un participante existente"""
        if nombre:
            participante.nombre = nombre
        if apellido:
            participante.apellido = apellido
        if email:
            participante.email = email
        if telefono is not None:
            participante.telefono = telefono
        if actualizar_equipo or equipo_id is not None:
            participante.equipo_id = equipo_id
        participante.save()
        return participante

    @staticmethod
    def delete(participante_id: int) -> bool:
        """Eliminar un participante por su ID"""
        try:
            participante = Participante.objects.get(pk=participante_id)
            participante.delete()
            return True
        except Participante.DoesNotExist:
            return False


class EventoRepository:
    """Repositorio para operaciones de acceso a datos de Evento"""

    @staticmethod
    def get_all() -> QuerySet[Evento]:
        """Obtener todos los eventos"""
        return Evento.objects.select_related('deporte', 'sede').prefetch_related(
            'participantes',
            'inscripciones__participante',
        ).all()

    @staticmethod
    def get_by_id(evento_id: int) -> Optional[Evento]:
        """Obtener un evento por su ID"""
        try:
            return Evento.objects.select_related('deporte', 'sede').prefetch_related(
                'participantes',
                'inscripciones__participante',
            ).get(pk=evento_id)
        except Evento.DoesNotExist:
            return None

    @staticmethod
    def get_by_deporte(deporte_id: int) -> QuerySet[Evento]:
        """Obtener eventos filtrados por deporte"""
        return Evento.objects.filter(deporte_id=deporte_id).select_related('deporte', 'sede')

    @staticmethod
    def get_by_sede(sede_id: int) -> QuerySet[Evento]:
        """Obtener eventos asociados a una sede"""
        return Evento.objects.filter(sede_id=sede_id).select_related('deporte', 'sede').prefetch_related(
            'inscripciones__participante',
        )

    @staticmethod
    def get_futuros_by_sede(sede_id: int) -> QuerySet[Evento]:
        """Obtener eventos futuros asociados a una sede"""
        from django.utils import timezone
        return Evento.objects.filter(
            sede_id=sede_id,
            fecha__gte=timezone.now(),
        ).select_related('deporte', 'sede').prefetch_related('inscripciones')

    @staticmethod
    def existe_conflicto_sede_fecha(sede_id: int, fecha, exclude_id: int = None) -> bool:
        """Verificar si existe otro evento en la misma sede y fecha exacta"""
        qs = Evento.objects.filter(sede_id=sede_id, fecha=fecha)
        if exclude_id is not None:
            qs = qs.exclude(pk=exclude_id)
        return qs.exists()

    @staticmethod
    def get_futuros() -> QuerySet[Evento]:
        """Obtener eventos futuros"""
        from django.utils import timezone
        return Evento.objects.filter(fecha__gte=timezone.now()).select_related('deporte', 'sede')

    @staticmethod
    def get_pasados() -> QuerySet[Evento]:
        """Obtener eventos pasados"""
        from django.utils import timezone
        return Evento.objects.filter(fecha__lt=timezone.now()).select_related('deporte', 'sede')

    @staticmethod
    def create(nombre: str, deporte_id: int, fecha, lugar: str,
               descripcion: str = None, cupo_maximo: int = None,
               sede_id: int = None) -> Evento:
        """Crear un nuevo evento"""
        return Evento.objects.create(
            nombre=nombre,
            deporte_id=deporte_id,
            sede_id=sede_id,
            fecha=fecha,
            lugar=lugar,
            descripcion=descripcion,
            cupo_maximo=cupo_maximo
        )

    @staticmethod
    def update(evento: Evento, nombre: str = None, deporte_id: int = None,
               fecha=None, lugar: str = None, descripcion: str = None,
               cupo_maximo: int = None, actualizar_cupo: bool = False,
               sede_id: int = None, actualizar_sede: bool = False) -> Evento:
        """Actualizar un evento existente"""
        if nombre:
            evento.nombre = nombre
        if deporte_id:
            evento.deporte_id = deporte_id
        if actualizar_sede or sede_id is not None:
            evento.sede_id = sede_id
        if fecha:
            evento.fecha = fecha
        if lugar:
            evento.lugar = lugar
        if descripcion is not None:
            evento.descripcion = descripcion
        if actualizar_cupo or cupo_maximo is not None:
            evento.cupo_maximo = cupo_maximo
        evento.save()
        return evento

    @staticmethod
    def delete(evento_id: int) -> bool:
        """Eliminar un evento por su ID"""
        try:
            evento = Evento.objects.get(pk=evento_id)
            evento.delete()
            return True
        except Evento.DoesNotExist:
            return False

    @staticmethod
    def agregar_participante(evento_id: int, participante_id: int, numero_inscripcion: str = None) -> EventoParticipante:
        """Agregar un participante a un evento"""
        return InscripcionRepository.create(
            evento_id=evento_id,
            participante_id=participante_id,
            numero_inscripcion=numero_inscripcion
        )

    @staticmethod
    def remover_participante(evento_id: int, participante_id: int) -> bool:
        """Remover un participante de un evento"""
        try:
            inscripcion = EventoParticipante.objects.get(evento_id=evento_id, participante_id=participante_id)
            inscripcion.delete()
            return True
        except EventoParticipante.DoesNotExist:
            return False


class InscripcionRepository:
    """Repositorio para operaciones de acceso a datos de EventoParticipante (Inscripción)"""

    @staticmethod
    def _base_queryset() -> QuerySet[EventoParticipante]:
        return EventoParticipante.objects.select_related(
            'evento',
            'evento__deporte',
            'participante',
            'categoria',
            'equipo',
        )

    @staticmethod
    def get_all() -> QuerySet[EventoParticipante]:
        """Obtener todas las inscripciones"""
        return InscripcionRepository._base_queryset().all()

    @staticmethod
    def get_filtradas(evento_id: int = None, participante_id: int = None,
                      estado: str = None) -> QuerySet[EventoParticipante]:
        """Obtener inscripciones filtradas por evento, participante y/o estado"""
        qs = InscripcionRepository._base_queryset().all()
        if evento_id:
            qs = qs.filter(evento_id=evento_id)
        if participante_id:
            qs = qs.filter(participante_id=participante_id)
        if estado:
            qs = qs.filter(estado=estado)
        return qs

    @staticmethod
    def get_by_id(inscripcion_id: int) -> Optional[EventoParticipante]:
        """Obtener una inscripción por su ID"""
        try:
            return InscripcionRepository._base_queryset().get(pk=inscripcion_id)
        except EventoParticipante.DoesNotExist:
            return None

    @staticmethod
    def get_by_evento(evento_id: int) -> QuerySet[EventoParticipante]:
        """Obtener inscripciones de un evento"""
        return InscripcionRepository._base_queryset().filter(evento_id=evento_id)

    @staticmethod
    def get_by_participante(participante_id: int) -> QuerySet[EventoParticipante]:
        """Obtener inscripciones de un participante"""
        return InscripcionRepository._base_queryset().filter(participante_id=participante_id)

    @staticmethod
    def get_by_categoria(categoria_id: int) -> QuerySet[EventoParticipante]:
        """Obtener inscripciones asociadas a una categoría"""
        return InscripcionRepository._base_queryset().filter(categoria_id=categoria_id)

    @staticmethod
    def get_by_equipo(equipo_id: int) -> QuerySet[EventoParticipante]:
        """Obtener inscripciones asociadas a un equipo"""
        return InscripcionRepository._base_queryset().filter(equipo_id=equipo_id)

    @staticmethod
    def get_by_evento_y_participante(evento_id: int, participante_id: int) -> Optional[EventoParticipante]:
        """Obtener la inscripción por par evento-participante"""
        return InscripcionRepository._base_queryset().filter(
            evento_id=evento_id,
            participante_id=participante_id,
        ).first()

    @staticmethod
    def get_by_evento_y_numero(evento_id: int, numero_inscripcion: str,
                               exclude_id: int = None) -> Optional[EventoParticipante]:
        """Buscar inscripción por número dentro de un evento"""
        qs = EventoParticipante.objects.filter(
            evento_id=evento_id,
            numero_inscripcion=numero_inscripcion,
        )
        if exclude_id is not None:
            qs = qs.exclude(pk=exclude_id)
        return qs.first()

    @staticmethod
    def get_numeros_por_evento(evento_id: int) -> set:
        """Obtener el conjunto de números de inscripción ya asignados en un evento"""
        return set(
            EventoParticipante.objects.filter(evento_id=evento_id)
            .exclude(numero_inscripcion__isnull=True)
            .exclude(numero_inscripcion='')
            .values_list('numero_inscripcion', flat=True)
        )

    @staticmethod
    def count_activas_por_evento(evento_id: int) -> int:
        """Contar inscripciones activas (Pendiente/Confirmada) en un evento"""
        return EventoParticipante.objects.filter(
            evento_id=evento_id,
            estado__in=EventoParticipante.ESTADOS_ACTIVOS,
        ).count()

    @staticmethod
    def count_activas_por_categoria(categoria_id: int, exclude_id: int = None) -> int:
        """Contar inscripciones activas (Pendiente/Confirmada) en una categoría"""
        qs = EventoParticipante.objects.filter(
            categoria_id=categoria_id,
            estado__in=EventoParticipante.ESTADOS_ACTIVOS,
        )
        if exclude_id is not None:
            qs = qs.exclude(pk=exclude_id)
        return qs.count()

    @staticmethod
    def count_activas_totales() -> int:
        """Contar total de inscripciones activas en el sistema"""
        return EventoParticipante.objects.filter(
            estado__in=EventoParticipante.ESTADOS_ACTIVOS,
        ).count()

    @staticmethod
    def create(evento_id: int, participante_id: int, numero_inscripcion: str = None,
               estado: str = EventoParticipante.ESTADO_CONFIRMADA,
               observaciones: str = None, categoria_id: int = None,
               equipo_id: int = None) -> EventoParticipante:
        """Crear una nueva inscripción"""
        return EventoParticipante.objects.create(
            evento_id=evento_id,
            participante_id=participante_id,
            categoria_id=categoria_id,
            equipo_id=equipo_id,
            numero_inscripcion=numero_inscripcion,
            estado=estado,
            observaciones=observaciones,
        )

    @staticmethod
    def update(inscripcion: EventoParticipante, numero_inscripcion: str = None,
               estado: str = None, observaciones: str = None,
               actualizar_observaciones: bool = False,
               categoria_id: int = None,
               actualizar_categoria: bool = False,
               equipo_id: int = None,
               actualizar_equipo: bool = False) -> EventoParticipante:
        """Actualizar una inscripción existente"""
        if numero_inscripcion is not None:
            inscripcion.numero_inscripcion = numero_inscripcion
        if estado is not None:
            inscripcion.estado = estado
        if actualizar_observaciones or observaciones is not None:
            inscripcion.observaciones = observaciones
        if actualizar_categoria or categoria_id is not None:
            inscripcion.categoria_id = categoria_id
        if actualizar_equipo or equipo_id is not None:
            inscripcion.equipo_id = equipo_id
        inscripcion.save()
        return inscripcion

    @staticmethod
    def delete(inscripcion_id: int) -> bool:
        """Eliminar una inscripción por su ID"""
        try:
            inscripcion = EventoParticipante.objects.get(pk=inscripcion_id)
            inscripcion.delete()
            return True
        except EventoParticipante.DoesNotExist:
            return False


class SedeRepository:
    """Repositorio para operaciones de acceso a datos de Sede"""

    @staticmethod
    def get_all() -> QuerySet[Sede]:
        """Obtener todas las sedes con prefetch de eventos"""
        return Sede.objects.prefetch_related('eventos').all()

    @staticmethod
    def get_disponibles() -> QuerySet[Sede]:
        """Obtener únicamente las sedes disponibles"""
        return Sede.objects.filter(disponible=True).order_by('nombre')

    @staticmethod
    def get_filtradas(ciudad: str = None, tipo: str = None,
                      disponible: Optional[bool] = None) -> QuerySet[Sede]:
        """Obtener sedes filtradas por ciudad, tipo y/o disponibilidad"""
        qs = SedeRepository.get_all()
        if ciudad:
            qs = qs.filter(ciudad__icontains=ciudad)
        if tipo:
            qs = qs.filter(tipo=tipo)
        if disponible is not None:
            qs = qs.filter(disponible=disponible)
        return qs

    @staticmethod
    def get_by_id(sede_id: int) -> Optional[Sede]:
        """Obtener una sede por su ID"""
        try:
            return Sede.objects.prefetch_related('eventos__deporte').get(pk=sede_id)
        except Sede.DoesNotExist:
            return None

    @staticmethod
    def get_by_nombre_ci(nombre: str, exclude_id: int = None) -> Optional[Sede]:
        """Buscar una sede por nombre sin distinguir mayúsculas/minúsculas"""
        qs = Sede.objects.filter(nombre__iexact=nombre)
        if exclude_id is not None:
            qs = qs.exclude(pk=exclude_id)
        return qs.first()

    @staticmethod
    def count_disponibles() -> int:
        """Contar sedes marcadas como disponibles"""
        return Sede.objects.filter(disponible=True).count()

    @staticmethod
    def create(nombre: str, tipo: str, ciudad: str, direccion: str,
               capacidad: int = None, disponible: bool = True,
               observaciones: str = None) -> Sede:
        """Crear una nueva sede"""
        return Sede.objects.create(
            nombre=nombre,
            tipo=tipo,
            ciudad=ciudad,
            direccion=direccion,
            capacidad=capacidad,
            disponible=disponible,
            observaciones=observaciones,
        )

    @staticmethod
    def update(sede: Sede, nombre: str = None, tipo: str = None,
               ciudad: str = None, direccion: str = None,
               capacidad: int = None, actualizar_capacidad: bool = False,
               disponible: bool = None, observaciones: str = None,
               actualizar_observaciones: bool = False) -> Sede:
        """Actualizar una sede existente"""
        if nombre:
            sede.nombre = nombre
        if tipo:
            sede.tipo = tipo
        if ciudad:
            sede.ciudad = ciudad
        if direccion:
            sede.direccion = direccion
        if actualizar_capacidad or capacidad is not None:
            sede.capacidad = capacidad
        if disponible is not None:
            sede.disponible = disponible
        if actualizar_observaciones or observaciones is not None:
            sede.observaciones = observaciones
        sede.save()
        return sede

    @staticmethod
    def delete(sede_id: int) -> bool:
        """Eliminar una sede por su ID"""
        try:
            sede = Sede.objects.get(pk=sede_id)
            sede.delete()
            return True
        except Sede.DoesNotExist:
            return False


class CategoriaEventoRepository:
    """Repositorio para operaciones de acceso a datos de CategoriaEvento"""

    @staticmethod
    def _base_queryset() -> QuerySet[CategoriaEvento]:
        return CategoriaEvento.objects.select_related(
            'evento',
            'evento__deporte',
        ).prefetch_related('inscripciones')

    @staticmethod
    def get_all() -> QuerySet[CategoriaEvento]:
        """Obtener todas las categorías con sus eventos e inscripciones precargadas"""
        return CategoriaEventoRepository._base_queryset().all()

    @staticmethod
    def get_filtradas(evento_id: int = None, genero: str = None) -> QuerySet[CategoriaEvento]:
        """Obtener categorías filtradas por evento y/o género"""
        qs = CategoriaEventoRepository.get_all()
        if evento_id:
            qs = qs.filter(evento_id=evento_id)
        if genero:
            qs = qs.filter(genero=genero)
        return qs

    @staticmethod
    def get_by_id(categoria_id: int) -> Optional[CategoriaEvento]:
        """Obtener una categoría por su ID"""
        try:
            return CategoriaEventoRepository._base_queryset().get(pk=categoria_id)
        except CategoriaEvento.DoesNotExist:
            return None

    @staticmethod
    def get_by_evento(evento_id: int) -> QuerySet[CategoriaEvento]:
        """Obtener categorías pertenecientes a un evento"""
        return CategoriaEventoRepository._base_queryset().filter(evento_id=evento_id)

    @staticmethod
    def get_by_evento_y_nombre_ci(evento_id: int, nombre: str,
                                  exclude_id: int = None) -> Optional[CategoriaEvento]:
        """Buscar categoría por evento y nombre sin distinguir mayúsculas/minúsculas"""
        qs = CategoriaEvento.objects.filter(evento_id=evento_id, nombre__iexact=nombre)
        if exclude_id is not None:
            qs = qs.exclude(pk=exclude_id)
        return qs.first()

    @staticmethod
    def sum_cupos_por_evento(evento_id: int, exclude_id: int = None) -> int:
        """Sumar el cupo máximo definido de las categorías de un evento"""
        qs = CategoriaEvento.objects.filter(
            evento_id=evento_id,
            cupo_maximo__isnull=False,
        )
        if exclude_id is not None:
            qs = qs.exclude(pk=exclude_id)
        return qs.aggregate(total=Sum('cupo_maximo'))['total'] or 0

    @staticmethod
    def create(evento_id: int, nombre: str,
               genero: str = CategoriaEvento.GENERO_MIXTO,
               edad_minima: int = None, edad_maxima: int = None,
               cupo_maximo: int = None, descripcion: str = None) -> CategoriaEvento:
        """Crear una nueva categoría de evento"""
        return CategoriaEvento.objects.create(
            evento_id=evento_id,
            nombre=nombre,
            genero=genero,
            edad_minima=edad_minima,
            edad_maxima=edad_maxima,
            cupo_maximo=cupo_maximo,
            descripcion=descripcion,
        )

    @staticmethod
    def update(categoria: CategoriaEvento, nombre: str = None,
               genero: str = None, edad_minima: int = None,
               actualizar_edad_minima: bool = False, edad_maxima: int = None,
               actualizar_edad_maxima: bool = False, cupo_maximo: int = None,
               actualizar_cupo: bool = False, descripcion: str = None,
               actualizar_descripcion: bool = False) -> CategoriaEvento:
        """Actualizar una categoría de evento existente"""
        if nombre is not None:
            categoria.nombre = nombre
        if genero is not None:
            categoria.genero = genero
        if actualizar_edad_minima or edad_minima is not None:
            categoria.edad_minima = edad_minima
        if actualizar_edad_maxima or edad_maxima is not None:
            categoria.edad_maxima = edad_maxima
        if actualizar_cupo or cupo_maximo is not None:
            categoria.cupo_maximo = cupo_maximo
        if actualizar_descripcion or descripcion is not None:
            categoria.descripcion = descripcion
        categoria.save()
        return categoria

    @staticmethod
    def delete(categoria_id: int) -> bool:
        """Eliminar una categoría por su ID"""
        try:
            categoria = CategoriaEvento.objects.get(pk=categoria_id)
            categoria.delete()
            return True
        except CategoriaEvento.DoesNotExist:
            return False


class EquipoRepository:
    """Repositorio para operaciones de acceso a datos de Equipo / Club"""

    @staticmethod
    def _base_queryset() -> QuerySet[Equipo]:
        return Equipo.objects.select_related('deporte').prefetch_related(
            'miembros',
            'inscripciones',
        )

    @staticmethod
    def get_all() -> QuerySet[Equipo]:
        """Obtener todos los equipos con deporte, miembros e inscripciones"""
        return EquipoRepository._base_queryset().all()

    @staticmethod
    def get_activos() -> QuerySet[Equipo]:
        """Obtener únicamente los equipos activos ordenados por nombre"""
        return Equipo.objects.filter(activo=True).select_related('deporte').order_by('nombre')

    @staticmethod
    def get_activos_por_deporte(deporte_id: int) -> QuerySet[Equipo]:
        """Obtener equipos activos pertenecientes a un deporte"""
        return Equipo.objects.filter(
            activo=True,
            deporte_id=deporte_id,
        ).select_related('deporte').order_by('nombre')

    @staticmethod
    def get_by_deporte(deporte_id: int) -> QuerySet[Equipo]:
        """Obtener todos los equipos pertenecientes a un deporte"""
        return EquipoRepository._base_queryset().filter(deporte_id=deporte_id)

    @staticmethod
    def get_filtrados(deporte_id: int = None, ciudad: str = None,
                      activo: Optional[bool] = None) -> QuerySet[Equipo]:
        """Obtener equipos filtrados por deporte, ciudad y/o estado activo"""
        qs = EquipoRepository.get_all()
        if deporte_id:
            qs = qs.filter(deporte_id=deporte_id)
        if ciudad:
            qs = qs.filter(ciudad__icontains=ciudad)
        if activo is not None:
            qs = qs.filter(activo=activo)
        return qs

    @staticmethod
    def get_by_id(equipo_id: int) -> Optional[Equipo]:
        """Obtener un equipo por su ID"""
        try:
            return EquipoRepository._base_queryset().get(pk=equipo_id)
        except Equipo.DoesNotExist:
            return None

    @staticmethod
    def get_by_nombre_ci(nombre: str, exclude_id: int = None) -> Optional[Equipo]:
        """Buscar un equipo por nombre sin distinguir mayúsculas/minúsculas"""
        qs = Equipo.objects.filter(nombre__iexact=nombre)
        if exclude_id is not None:
            qs = qs.exclude(pk=exclude_id)
        return qs.first()

    @staticmethod
    def count_activos() -> int:
        """Contar equipos activos"""
        return Equipo.objects.filter(activo=True).count()

    @staticmethod
    def create(nombre: str, deporte_id: int, ciudad: str,
               sigla: str = None, entrenador: str = None,
               activo: bool = True, descripcion: str = None) -> Equipo:
        """Crear un nuevo equipo"""
        return Equipo.objects.create(
            nombre=nombre,
            sigla=sigla,
            deporte_id=deporte_id,
            ciudad=ciudad,
            entrenador=entrenador,
            activo=activo,
            descripcion=descripcion,
        )

    @staticmethod
    def update(equipo: Equipo, nombre: str = None,
               sigla: str = None, actualizar_sigla: bool = False,
               deporte_id: int = None, ciudad: str = None,
               entrenador: str = None, actualizar_entrenador: bool = False,
               activo: bool = None,
               descripcion: str = None, actualizar_descripcion: bool = False) -> Equipo:
        """Actualizar un equipo existente"""
        if nombre is not None:
            equipo.nombre = nombre
        if actualizar_sigla or sigla is not None:
            equipo.sigla = sigla
        if deporte_id is not None:
            equipo.deporte_id = deporte_id
        if ciudad is not None:
            equipo.ciudad = ciudad
        if actualizar_entrenador or entrenador is not None:
            equipo.entrenador = entrenador
        if activo is not None:
            equipo.activo = activo
        if actualizar_descripcion or descripcion is not None:
            equipo.descripcion = descripcion
        equipo.save()
        return equipo

    @staticmethod
    def delete(equipo_id: int) -> bool:
        """Eliminar un equipo por su ID"""
        try:
            equipo = Equipo.objects.get(pk=equipo_id)
            equipo.delete()
            return True
        except Equipo.DoesNotExist:
            return False


class ArbitroRepository:
    """Repositorio para operaciones de acceso a datos de Arbitro"""

    @staticmethod
    def _base_queryset() -> QuerySet[Arbitro]:
        return Arbitro.objects.select_related('deporte').prefetch_related('asignaciones')

    @staticmethod
    def get_all() -> QuerySet[Arbitro]:
        """Obtener todos los árbitros con deporte y asignaciones precargadas"""
        return ArbitroRepository._base_queryset().all()

    @staticmethod
    def get_disponibles() -> QuerySet[Arbitro]:
        """Obtener únicamente los árbitros disponibles"""
        return Arbitro.objects.filter(disponible=True).select_related('deporte').order_by(
            'apellido', 'nombre'
        )

    @staticmethod
    def get_disponibles_por_deporte(deporte_id: int) -> QuerySet[Arbitro]:
        """Obtener árbitros disponibles pertenecientes a un deporte"""
        return Arbitro.objects.filter(
            disponible=True,
            deporte_id=deporte_id,
        ).select_related('deporte').order_by('apellido', 'nombre')

    @staticmethod
    def get_by_deporte(deporte_id: int) -> QuerySet[Arbitro]:
        """Obtener todos los árbitros asociados a un deporte"""
        return ArbitroRepository._base_queryset().filter(deporte_id=deporte_id)

    @staticmethod
    def get_filtrados(deporte_id: int = None, nivel: str = None,
                      disponible: Optional[bool] = None) -> QuerySet[Arbitro]:
        """Obtener árbitros filtrados por deporte, nivel y/o disponibilidad"""
        qs = ArbitroRepository.get_all()
        if deporte_id:
            qs = qs.filter(deporte_id=deporte_id)
        if nivel:
            qs = qs.filter(nivel=nivel)
        if disponible is not None:
            qs = qs.filter(disponible=disponible)
        return qs

    @staticmethod
    def get_by_id(arbitro_id: int) -> Optional[Arbitro]:
        """Obtener un árbitro por su ID"""
        try:
            return ArbitroRepository._base_queryset().get(pk=arbitro_id)
        except Arbitro.DoesNotExist:
            return None

    @staticmethod
    def get_by_email_ci(email: str, exclude_id: int = None) -> Optional[Arbitro]:
        """Buscar un árbitro por email sin distinguir mayúsculas/minúsculas"""
        qs = Arbitro.objects.filter(email__iexact=email)
        if exclude_id is not None:
            qs = qs.exclude(pk=exclude_id)
        return qs.first()

    @staticmethod
    def get_by_licencia_ci(licencia: str, exclude_id: int = None) -> Optional[Arbitro]:
        """Buscar un árbitro por licencia sin distinguir mayúsculas/minúsculas"""
        qs = Arbitro.objects.filter(licencia__iexact=licencia)
        if exclude_id is not None:
            qs = qs.exclude(pk=exclude_id)
        return qs.first()

    @staticmethod
    def count_disponibles() -> int:
        """Contar árbitros disponibles"""
        return Arbitro.objects.filter(disponible=True).count()

    @staticmethod
    def create(nombre: str, apellido: str, email: str, licencia: str,
               deporte_id: int, nivel: str = Arbitro.NIVEL_LOCAL,
               telefono: str = None, disponible: bool = True,
               observaciones: str = None) -> Arbitro:
        """Crear un nuevo árbitro"""
        return Arbitro.objects.create(
            nombre=nombre,
            apellido=apellido,
            email=email,
            telefono=telefono,
            licencia=licencia,
            nivel=nivel,
            deporte_id=deporte_id,
            disponible=disponible,
            observaciones=observaciones,
        )

    @staticmethod
    def update(arbitro: Arbitro, nombre: str = None, apellido: str = None,
               email: str = None, telefono: str = None,
               actualizar_telefono: bool = False, licencia: str = None,
               nivel: str = None, deporte_id: int = None,
               disponible: bool = None, observaciones: str = None,
               actualizar_observaciones: bool = False) -> Arbitro:
        """Actualizar un árbitro existente"""
        if nombre is not None:
            arbitro.nombre = nombre
        if apellido is not None:
            arbitro.apellido = apellido
        if email is not None:
            arbitro.email = email
        if actualizar_telefono or telefono is not None:
            arbitro.telefono = telefono
        if licencia is not None:
            arbitro.licencia = licencia
        if nivel is not None:
            arbitro.nivel = nivel
        if deporte_id is not None:
            arbitro.deporte_id = deporte_id
        if disponible is not None:
            arbitro.disponible = disponible
        if actualizar_observaciones or observaciones is not None:
            arbitro.observaciones = observaciones
        arbitro.save()
        return arbitro

    @staticmethod
    def delete(arbitro_id: int) -> bool:
        """Eliminar un árbitro por su ID"""
        try:
            arbitro = Arbitro.objects.get(pk=arbitro_id)
            arbitro.delete()
            return True
        except Arbitro.DoesNotExist:
            return False


class AsignacionArbitroRepository:
    """Repositorio para operaciones de acceso a datos de EventoArbitro"""

    @staticmethod
    def _base_queryset() -> QuerySet[EventoArbitro]:
        return EventoArbitro.objects.select_related(
            'evento',
            'evento__deporte',
            'arbitro',
            'arbitro__deporte',
        )

    @staticmethod
    def get_by_id(asignacion_id: int) -> Optional[EventoArbitro]:
        """Obtener una asignación arbitral por su ID"""
        try:
            return AsignacionArbitroRepository._base_queryset().get(pk=asignacion_id)
        except EventoArbitro.DoesNotExist:
            return None

    @staticmethod
    def get_by_evento(evento_id: int) -> QuerySet[EventoArbitro]:
        """Obtener asignaciones arbitrales de un evento"""
        return AsignacionArbitroRepository._base_queryset().filter(evento_id=evento_id)

    @staticmethod
    def get_by_arbitro(arbitro_id: int) -> QuerySet[EventoArbitro]:
        """Obtener asignaciones arbitrales de un árbitro"""
        return AsignacionArbitroRepository._base_queryset().filter(arbitro_id=arbitro_id)

    @staticmethod
    def get_by_evento_y_arbitro(evento_id: int, arbitro_id: int) -> Optional[EventoArbitro]:
        """Buscar asignación de un árbitro en un evento"""
        return AsignacionArbitroRepository._base_queryset().filter(
            evento_id=evento_id,
            arbitro_id=arbitro_id,
        ).first()

    @staticmethod
    def existe_principal_en_evento(evento_id: int) -> bool:
        """Verificar si el evento ya tiene un Árbitro Principal asignado"""
        return EventoArbitro.objects.filter(
            evento_id=evento_id,
            rol=EventoArbitro.ROL_PRINCIPAL,
        ).exists()

    @staticmethod
    def existe_conflicto_horario(arbitro_id: int, fecha, exclude_evento_id: int = None) -> bool:
        """Verificar si el árbitro ya está asignado a otro evento en la misma fecha y hora"""
        qs = EventoArbitro.objects.filter(arbitro_id=arbitro_id, evento__fecha=fecha)
        if exclude_evento_id is not None:
            qs = qs.exclude(evento_id=exclude_evento_id)
        return qs.exists()

    @staticmethod
    def create(evento_id: int, arbitro_id: int,
               rol: str = EventoArbitro.ROL_PRINCIPAL,
               observaciones: str = None) -> EventoArbitro:
        """Crear una nueva asignación arbitral en un evento"""
        return EventoArbitro.objects.create(
            evento_id=evento_id,
            arbitro_id=arbitro_id,
            rol=rol,
            observaciones=observaciones,
        )

    @staticmethod
    def delete(asignacion_id: int) -> bool:
        """Eliminar una asignación arbitral por su ID"""
        try:
            asignacion = EventoArbitro.objects.get(pk=asignacion_id)
            asignacion.delete()
            return True
        except EventoArbitro.DoesNotExist:
            return False

