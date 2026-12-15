from typing import Optional
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Deporte, Evento, Participante, EventoParticipante
from .repositories import (
    DeporteRepository,
    EventoRepository,
    ParticipanteRepository,
    InscripcionRepository,
)


class DeporteService:
    """Servicio con lógica de negocio para Deporte"""

    @staticmethod
    def obtener_todos():
        """Obtener todos los deportes"""
        return DeporteRepository.get_all()

    @staticmethod
    def obtener_por_id(deporte_id: int) -> Optional[Deporte]:
        """Obtener un deporte por su ID"""
        return DeporteRepository.get_by_id(deporte_id)

    @staticmethod
    def crear(nombre: str, descripcion: str = None) -> Deporte:
        """Crear un nuevo deporte con validaciones de negocio"""
        # Validar que el nombre no esté vacío
        if not nombre or not nombre.strip():
            raise ValidationError("El nombre del deporte es obligatorio")

        # Validar que no exista un deporte con el mismo nombre
        nombre_limpio = nombre.strip()
        deporte_existente = DeporteRepository.get_by_nombre(nombre_limpio)
        if deporte_existente:
            raise ValidationError(f"Ya existe un deporte con el nombre '{nombre_limpio}'")

        return DeporteRepository.create(nombre=nombre_limpio, descripcion=descripcion)

    @staticmethod
    def actualizar(deporte_id: int, nombre: str = None, descripcion: str = None) -> Deporte:
        """Actualizar un deporte existente con validaciones"""
        deporte = DeporteRepository.get_by_id(deporte_id)
        if not deporte:
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        # Validar nombre si se proporciona
        if nombre:
            nombre_limpio = nombre.strip()
            if not nombre_limpio:
                raise ValidationError("El nombre del deporte no puede estar vacío")

            # Validar que no exista otro deporte con el mismo nombre
            deporte_existente = DeporteRepository.get_by_nombre(nombre_limpio)
            if deporte_existente and deporte_existente.id != deporte_id:
                raise ValidationError(f"Ya existe otro deporte con el nombre '{nombre_limpio}'")
            nombre = nombre_limpio

        return DeporteRepository.update(deporte, nombre=nombre, descripcion=descripcion)

    @staticmethod
    def eliminar(deporte_id: int) -> bool:
        """Eliminar un deporte con validaciones de negocio"""
        deporte = DeporteRepository.get_by_id(deporte_id)
        if not deporte:
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        # Validar que no tenga eventos asociados
        eventos = EventoRepository.get_by_deporte(deporte_id)
        if eventos.exists():
            raise ValidationError(
                f"No se puede eliminar el deporte '{deporte.nombre}' porque tiene eventos asociados"
            )

        return DeporteRepository.delete(deporte_id)


class ParticipanteService:
    """Servicio con lógica de negocio para Participante"""

    @staticmethod
    def obtener_todos():
        """Obtener todos los participantes"""
        return ParticipanteRepository.get_all()

    @staticmethod
    def obtener_por_id(participante_id: int) -> Optional[Participante]:
        """Obtener un participante por su ID"""
        return ParticipanteRepository.get_by_id(participante_id)

    @staticmethod
    def crear(nombre: str, apellido: str, email: str, telefono: str = None) -> Participante:
        """Crear un nuevo participante con validaciones de negocio"""
        # Validar campos obligatorios
        if not nombre or not nombre.strip():
            raise ValidationError("El nombre es obligatorio")
        if not apellido or not apellido.strip():
            raise ValidationError("El apellido es obligatorio")
        if not email or not email.strip():
            raise ValidationError("El email es obligatorio")

        # Validar formato de email
        email_limpio = email.strip().lower()
        if '@' not in email_limpio:
            raise ValidationError("El email no tiene un formato válido")

        # Validar que el email sea único
        participante_existente = ParticipanteRepository.get_by_email(email_limpio)
        if participante_existente:
            raise ValidationError(f"Ya existe un participante con el email '{email_limpio}'")

        return ParticipanteRepository.create(
            nombre=nombre.strip(),
            apellido=apellido.strip(),
            email=email_limpio,
            telefono=telefono.strip() if telefono else None
        )

    @staticmethod
    def actualizar(participante_id: int, nombre: str = None, apellido: str = None,
                   email: str = None, telefono: str = None) -> Participante:
        """Actualizar un participante existente con validaciones"""
        participante = ParticipanteRepository.get_by_id(participante_id)
        if not participante:
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")

        # Validar nombre si se proporciona
        if nombre:
            nombre_limpio = nombre.strip()
            if not nombre_limpio:
                raise ValidationError("El nombre no puede estar vacío")
            nombre = nombre_limpio

        # Validar apellido si se proporciona
        if apellido:
            apellido_limpio = apellido.strip()
            if not apellido_limpio:
                raise ValidationError("El apellido no puede estar vacío")
            apellido = apellido_limpio

        # Validar email si se proporciona
        if email:
            email_limpio = email.strip().lower()
            if not email_limpio:
                raise ValidationError("El email no puede estar vacío")
            if '@' not in email_limpio:
                raise ValidationError("El email no tiene un formato válido")

            # Validar que el email sea único
            participante_existente = ParticipanteRepository.get_by_email(email_limpio)
            if participante_existente and participante_existente.id != participante_id:
                raise ValidationError(f"Ya existe otro participante con el email '{email_limpio}'")
            email = email_limpio

        return ParticipanteRepository.update(
            participante,
            nombre=nombre,
            apellido=apellido,
            email=email,
            telefono=telefono.strip() if telefono else None
        )

    @staticmethod
    def eliminar(participante_id: int) -> bool:
        """Eliminar un participante con validaciones de negocio"""
        participante = ParticipanteRepository.get_by_id(participante_id)
        if not participante:
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")

        return ParticipanteRepository.delete(participante_id)


class EventoService:
    """Servicio con lógica de negocio para Evento"""

    @staticmethod
    def obtener_todos():
        """Obtener todos los eventos"""
        return EventoRepository.get_all()

    @staticmethod
    def obtener_por_id(evento_id: int) -> Optional[Evento]:
        """Obtener un evento por su ID"""
        return EventoRepository.get_by_id(evento_id)

    @staticmethod
    def obtener_futuros():
        """Obtener eventos futuros"""
        return EventoRepository.get_futuros()

    @staticmethod
    def obtener_pasados():
        """Obtener eventos pasados"""
        return EventoRepository.get_pasados()

    @staticmethod
    def obtener_por_deporte(deporte_id: int):
        """Obtener eventos filtrados por deporte"""
        return EventoRepository.get_by_deporte(deporte_id)

    @staticmethod
    def _validar_cupo_maximo(cupo_maximo: Optional[int]):
        if cupo_maximo is None:
            return
        if isinstance(cupo_maximo, bool) or not isinstance(cupo_maximo, int) or cupo_maximo < 1:
            raise ValidationError("El cupo máximo debe ser un número entero mayor o igual a 1")

    @staticmethod
    def crear(nombre: str, deporte_id: int, fecha, lugar: str,
              descripcion: str = None, cupo_maximo: int = None) -> Evento:
        """Crear un nuevo evento con validaciones de negocio"""
        # Validar campos obligatorios
        if not nombre or not nombre.strip():
            raise ValidationError("El nombre del evento es obligatorio")
        if not lugar or not lugar.strip():
            raise ValidationError("El lugar del evento es obligatorio")

        # Validar que el deporte exista
        deporte = DeporteRepository.get_by_id(deporte_id)
        if not deporte:
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        # Validar que la fecha no sea en el pasado (regla de negocio)
        if fecha and fecha < timezone.now():
            raise ValidationError("No se pueden crear eventos en el pasado")

        EventoService._validar_cupo_maximo(cupo_maximo)

        return EventoRepository.create(
            nombre=nombre.strip(),
            deporte_id=deporte_id,
            fecha=fecha,
            lugar=lugar.strip(),
            descripcion=descripcion,
            cupo_maximo=cupo_maximo,
        )

    @staticmethod
    def actualizar(evento_id: int, nombre: str = None, deporte_id: int = None,
                   fecha=None, lugar: str = None, descripcion: str = None,
                   cupo_maximo: int = None, actualizar_cupo: bool = False) -> Evento:
        """Actualizar un evento existente con validaciones"""
        evento = EventoRepository.get_by_id(evento_id)
        if not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        if nombre is not None:
            nombre_limpio = nombre.strip()
            if not nombre_limpio:
                raise ValidationError("El nombre del evento no puede estar vacío")
            nombre = nombre_limpio

        if lugar is not None:
            lugar_limpio = lugar.strip()
            if not lugar_limpio:
                raise ValidationError("El lugar del evento no puede estar vacío")
            lugar = lugar_limpio

        if deporte_id:
            deporte = DeporteRepository.get_by_id(deporte_id)
            if not deporte:
                raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        if fecha and fecha < timezone.now():
            raise ValidationError("No se puede cambiar la fecha del evento al pasado")

        if actualizar_cupo or cupo_maximo is not None:
            EventoService._validar_cupo_maximo(cupo_maximo)
            if cupo_maximo is not None:
                activos = InscripcionRepository.count_activas_por_evento(evento_id)
                if cupo_maximo < activos:
                    raise ValidationError(
                        f"El cupo máximo ({cupo_maximo}) no puede ser menor que los inscritos activos actuales ({activos})"
                    )
            actualizar_cupo = True

        return EventoRepository.update(
            evento,
            nombre=nombre,
            deporte_id=deporte_id,
            fecha=fecha,
            lugar=lugar,
            descripcion=descripcion,
            cupo_maximo=cupo_maximo,
            actualizar_cupo=actualizar_cupo,
        )

    @staticmethod
    def eliminar(evento_id: int) -> bool:
        """Eliminar un evento con validaciones de negocio"""
        evento = EventoRepository.get_by_id(evento_id)
        if not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        return EventoRepository.delete(evento_id)

    @staticmethod
    def inscribir_participante(evento_id: int, participante_id: int, numero_inscripcion: str = None) -> bool:
        """Inscribir un participante a un evento delegando en InscripcionService"""
        InscripcionService.crear(
            evento_id=evento_id,
            participante_id=participante_id,
            numero_inscripcion=numero_inscripcion,
        )
        return True

    @staticmethod
    def desinscribir_participante(evento_id: int, participante_id: int) -> bool:
        """Desinscribir un participante de un evento delegando en InscripcionService"""
        return InscripcionService.eliminar_por_evento_y_participante(evento_id, participante_id)


class InscripcionService:
    """Servicio con lógica de negocio para EventoParticipante (Inscripción)"""

    ESTADOS_VALIDOS = {codigo for codigo, _ in EventoParticipante.ESTADOS}

    @staticmethod
    def obtener_todas():
        """Obtener todas las inscripciones"""
        return InscripcionRepository.get_all()

    @staticmethod
    def obtener_filtradas(evento_id: int = None, participante_id: int = None, estado: str = None):
        """Obtener inscripciones filtradas"""
        return InscripcionRepository.get_filtradas(
            evento_id=evento_id,
            participante_id=participante_id,
            estado=estado,
        )

    @staticmethod
    def obtener_por_id(inscripcion_id: int) -> Optional[EventoParticipante]:
        """Obtener una inscripción por su ID"""
        return InscripcionRepository.get_by_id(inscripcion_id)

    @staticmethod
    def obtener_por_evento(evento_id: int):
        """Obtener inscripciones de un evento"""
        return InscripcionRepository.get_by_evento(evento_id)

    @staticmethod
    def obtener_por_participante(participante_id: int):
        """Obtener inscripciones de un participante"""
        return InscripcionRepository.get_by_participante(participante_id)

    @staticmethod
    def contar_activas_totales() -> int:
        """Contar el total de inscripciones activas"""
        return InscripcionRepository.count_activas_totales()

    @staticmethod
    def contar_activas_por_evento(evento_id: int) -> int:
        """Contar inscripciones activas en un evento"""
        return InscripcionRepository.count_activas_por_evento(evento_id)

    @staticmethod
    def generar_numero_inscripcion(evento_id: int) -> str:
        """Generar un número de inscripción único dentro del evento"""
        existentes = InscripcionRepository.get_numeros_por_evento(evento_id)
        correlativo = 1
        while True:
            candidato = f"INS-{evento_id}-{correlativo:03d}"
            if candidato not in existentes:
                return candidato
            correlativo += 1

    @staticmethod
    def _validar_evento_vigente(evento: Evento):
        if evento.fecha < timezone.now():
            raise ValidationError("No se pueden gestionar inscripciones de eventos pasados")

    @staticmethod
    def _validar_cupo_disponible(evento: Evento):
        if evento.cupo_maximo is None:
            return
        activos = InscripcionRepository.count_activas_por_evento(evento.id)
        if activos >= evento.cupo_maximo:
            raise ValidationError(f"El evento '{evento.nombre}' no tiene cupos disponibles")

    @staticmethod
    def _normalizar_y_validar_numero(evento_id: int, numero_inscripcion: Optional[str],
                                     exclude_id: int = None, fallback_actual: str = None) -> str:
        numero_limpio = numero_inscripcion.strip() if numero_inscripcion else ''
        if not numero_limpio:
            if fallback_actual and fallback_actual.strip():
                numero_limpio = fallback_actual.strip()
            else:
                return InscripcionService.generar_numero_inscripcion(evento_id)

        duplicado = InscripcionRepository.get_by_evento_y_numero(
            evento_id,
            numero_limpio,
            exclude_id=exclude_id,
        )
        if duplicado:
            raise ValidationError(f"Ya existe el número de inscripción '{numero_limpio}' en este evento")
        return numero_limpio

    @staticmethod
    def crear(evento_id: int, participante_id: int, numero_inscripcion: str = None,
              estado: str = EventoParticipante.ESTADO_CONFIRMADA,
              observaciones: str = None) -> EventoParticipante:
        """Crear una nueva inscripción o reactivar una cancelada aplicando reglas de negocio"""
        evento = EventoRepository.get_by_id(evento_id)
        if not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        participante = ParticipanteRepository.get_by_id(participante_id)
        if not participante:
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")

        InscripcionService._validar_evento_vigente(evento)

        if estado not in EventoParticipante.ESTADOS_ACTIVOS:
            raise ValidationError("El estado inicial de la inscripción debe ser Pendiente o Confirmada")

        obs_limpia = observaciones.strip() if observaciones and observaciones.strip() else None
        existente = InscripcionRepository.get_by_evento_y_participante(evento_id, participante_id)

        if existente and existente.esta_activa:
            raise ValidationError(
                f"El participante '{participante.nombre_completo}' ya está inscrito en este evento"
            )

        InscripcionService._validar_cupo_disponible(evento)

        if existente:
            numero_final = InscripcionService._normalizar_y_validar_numero(
                evento_id,
                numero_inscripcion,
                exclude_id=existente.id,
                fallback_actual=existente.numero_inscripcion,
            )
            return InscripcionRepository.update(
                existente,
                numero_inscripcion=numero_final,
                estado=estado,
                observaciones=obs_limpia,
                actualizar_observaciones=True,
            )

        numero_final = InscripcionService._normalizar_y_validar_numero(evento_id, numero_inscripcion)
        return InscripcionRepository.create(
            evento_id=evento_id,
            participante_id=participante_id,
            numero_inscripcion=numero_final,
            estado=estado,
            observaciones=obs_limpia,
        )

    @staticmethod
    def actualizar(inscripcion_id: int, numero_inscripcion: str = None,
                   estado: str = None, observaciones: str = None,
                   actualizar_observaciones: bool = False) -> EventoParticipante:
        """Actualizar estado, número u observaciones de una inscripción"""
        inscripcion = InscripcionRepository.get_by_id(inscripcion_id)
        if not inscripcion:
            raise ValidationError(f"No se encontró la inscripción con ID {inscripcion_id}")

        InscripcionService._validar_evento_vigente(inscripcion.evento)

        if estado is not None:
            if estado not in InscripcionService.ESTADOS_VALIDOS:
                raise ValidationError(f"Estado de inscripción inválido: '{estado}'")
            if (inscripcion.estado == EventoParticipante.ESTADO_CANCELADA
                    and estado in EventoParticipante.ESTADOS_ACTIVOS):
                InscripcionService._validar_cupo_disponible(inscripcion.evento)

        numero_final = None
        if numero_inscripcion is not None:
            numero_final = InscripcionService._normalizar_y_validar_numero(
                inscripcion.evento_id,
                numero_inscripcion,
                exclude_id=inscripcion.id,
                fallback_actual=inscripcion.numero_inscripcion,
            )

        obs_final = None
        if actualizar_observaciones:
            obs_final = observaciones.strip() if observaciones and observaciones.strip() else None

        return InscripcionRepository.update(
            inscripcion,
            numero_inscripcion=numero_final,
            estado=estado,
            observaciones=obs_final,
            actualizar_observaciones=actualizar_observaciones,
        )

    @staticmethod
    def cambiar_estado(inscripcion_id: int, nuevo_estado: str) -> EventoParticipante:
        """Cambiar el estado de una inscripción"""
        if not nuevo_estado or nuevo_estado not in InscripcionService.ESTADOS_VALIDOS:
            raise ValidationError(f"Estado de inscripción inválido: '{nuevo_estado}'")
        return InscripcionService.actualizar(inscripcion_id, estado=nuevo_estado)

    @staticmethod
    def eliminar(inscripcion_id: int) -> bool:
        """Eliminar (desinscribir) una inscripción validando que el evento no sea pasado"""
        inscripcion = InscripcionRepository.get_by_id(inscripcion_id)
        if not inscripcion:
            raise ValidationError(f"No se encontró la inscripción con ID {inscripcion_id}")

        InscripcionService._validar_evento_vigente(inscripcion.evento)
        return InscripcionRepository.delete(inscripcion_id)

    @staticmethod
    def eliminar_por_evento_y_participante(evento_id: int, participante_id: int) -> bool:
        """Desinscribir a un participante de un evento"""
        evento = EventoRepository.get_by_id(evento_id)
        if not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        participante = ParticipanteRepository.get_by_id(participante_id)
        if not participante:
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")

        inscripcion = InscripcionRepository.get_by_evento_y_participante(evento_id, participante_id)
        if not inscripcion:
            raise ValidationError(
                f"El participante '{participante.nombre_completo}' no está inscrito en este evento"
            )

        return InscripcionService.eliminar(inscripcion.id)

