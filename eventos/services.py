from typing import Optional
from django.core.exceptions import ValidationError
from django.utils import timezone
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
from .repositories import (
    DeporteRepository,
    EventoRepository,
    ParticipanteRepository,
    InscripcionRepository,
    SedeRepository,
    CategoriaEventoRepository,
    EquipoRepository,
    ArbitroRepository,
    AsignacionArbitroRepository,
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

        # Validar que no tenga eventos ni equipos asociados
        eventos = EventoRepository.get_by_deporte(deporte_id)
        if eventos.exists():
            raise ValidationError(
                f"No se puede eliminar el deporte '{deporte.nombre}' porque tiene eventos asociados"
            )
        if EquipoRepository.get_by_deporte(deporte_id).exists():
            raise ValidationError(
                f"No se puede eliminar el deporte '{deporte.nombre}' porque tiene equipos asociados"
            )
        if ArbitroRepository.get_by_deporte(deporte_id).exists():
            raise ValidationError(
                f"No se puede eliminar el deporte '{deporte.nombre}' porque tiene árbitros asociados"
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
    def obtener_por_equipo(equipo_id: int):
        """Obtener participantes afiliados a un equipo"""
        return ParticipanteRepository.get_by_equipo(equipo_id)

    @staticmethod
    def _validar_equipo_participante(equipo_id: Optional[int],
                                     equipo_actual_id: int = None) -> Optional[Equipo]:
        if equipo_id is None:
            return None
        equipo = EquipoRepository.get_by_id(equipo_id)
        if not equipo:
            raise ValidationError(f"No se encontró el equipo con ID {equipo_id}")
        if not equipo.activo and equipo.id != equipo_actual_id:
            raise ValidationError(
                f"El equipo '{equipo.nombre}' está inactivo y no admite nuevas afiliaciones"
            )
        return equipo

    @staticmethod
    def crear(nombre: str, apellido: str, email: str,
              telefono: str = None, equipo_id: int = None) -> Participante:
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

        ParticipanteService._validar_equipo_participante(equipo_id)

        return ParticipanteRepository.create(
            nombre=nombre.strip(),
            apellido=apellido.strip(),
            email=email_limpio,
            telefono=telefono.strip() if telefono else None,
            equipo_id=equipo_id,
        )

    @staticmethod
    def actualizar(participante_id: int, nombre: str = None, apellido: str = None,
                   email: str = None, telefono: str = None,
                   equipo_id: int = None, actualizar_equipo: bool = False) -> Participante:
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

        if actualizar_equipo or equipo_id is not None:
            ParticipanteService._validar_equipo_participante(
                equipo_id,
                equipo_actual_id=participante.equipo_id,
            )

        return ParticipanteRepository.update(
            participante,
            nombre=nombre,
            apellido=apellido,
            email=email,
            telefono=telefono.strip() if telefono else None,
            equipo_id=equipo_id,
            actualizar_equipo=actualizar_equipo,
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
    def obtener_por_sede(sede_id: int):
        """Obtener eventos asociados a una sede"""
        return EventoRepository.get_by_sede(sede_id)

    @staticmethod
    def _validar_cupo_maximo(cupo_maximo: Optional[int]):
        if cupo_maximo is None:
            return
        if isinstance(cupo_maximo, bool) or not isinstance(cupo_maximo, int) or cupo_maximo < 1:
            raise ValidationError("El cupo máximo debe ser un número entero mayor o igual a 1")

    @staticmethod
    def _validar_sede_evento(sede_id: Optional[int], fecha, cupo_maximo: Optional[int],
                             evento_actual: Optional[Evento] = None) -> Optional[Sede]:
        if sede_id is None:
            return None
        sede = SedeRepository.get_by_id(sede_id)
        if not sede:
            raise ValidationError(f"No se encontró la sede con ID {sede_id}")
        if (evento_actual is None or evento_actual.sede_id != sede_id) and not sede.disponible:
            raise ValidationError(f"La sede '{sede.nombre}' no está disponible")
        if sede.capacidad is not None and cupo_maximo is not None and cupo_maximo > sede.capacidad:
            raise ValidationError(
                f"El cupo máximo del evento ({cupo_maximo}) supera la capacidad de la sede '{sede.nombre}' ({sede.capacidad})"
            )
        if fecha:
            exclude_id = evento_actual.id if evento_actual else None
            if EventoRepository.existe_conflicto_sede_fecha(sede_id, fecha, exclude_id=exclude_id):
                raise ValidationError(
                    f"Ya existe otro evento programado en la sede '{sede.nombre}' para la misma fecha y hora"
                )
        return sede

    @staticmethod
    def _resolver_lugar(lugar: Optional[str], sede: Optional[Sede], obligatorio_si_sin_sede: bool = True) -> Optional[str]:
        lugar_limpio = lugar.strip() if lugar else ''
        if lugar_limpio:
            return lugar_limpio
        if sede:
            return sede.nombre
        if obligatorio_si_sin_sede:
            raise ValidationError("El lugar del evento es obligatorio")
        return None

    @staticmethod
    def crear(nombre: str, deporte_id: int, fecha, lugar: str = None,
              descripcion: str = None, cupo_maximo: int = None,
              sede_id: int = None) -> Evento:
        """Crear un nuevo evento con validaciones de negocio"""
        if not nombre or not nombre.strip():
            raise ValidationError("El nombre del evento es obligatorio")

        deporte = DeporteRepository.get_by_id(deporte_id)
        if not deporte:
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        if fecha and fecha < timezone.now():
            raise ValidationError("No se pueden crear eventos en el pasado")

        EventoService._validar_cupo_maximo(cupo_maximo)
        sede = EventoService._validar_sede_evento(sede_id, fecha, cupo_maximo)
        lugar_final = EventoService._resolver_lugar(lugar, sede, obligatorio_si_sin_sede=True)

        return EventoRepository.create(
            nombre=nombre.strip(),
            deporte_id=deporte_id,
            sede_id=sede_id,
            fecha=fecha,
            lugar=lugar_final,
            descripcion=descripcion,
            cupo_maximo=cupo_maximo,
        )

    @staticmethod
    def actualizar(evento_id: int, nombre: str = None, deporte_id: int = None,
                   fecha=None, lugar: str = None, descripcion: str = None,
                   cupo_maximo: int = None, actualizar_cupo: bool = False,
                   sede_id: int = None, actualizar_sede: bool = False) -> Evento:
        """Actualizar un evento existente con validaciones"""
        evento = EventoRepository.get_by_id(evento_id)
        if not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        if nombre is not None:
            nombre_limpio = nombre.strip()
            if not nombre_limpio:
                raise ValidationError("El nombre del evento no puede estar vacío")
            nombre = nombre_limpio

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
                suma_categorias = CategoriaEventoRepository.sum_cupos_por_evento(evento_id)
                if cupo_maximo < suma_categorias:
                    raise ValidationError(
                        f"El cupo máximo del evento ({cupo_maximo}) no puede ser menor que "
                        f"la suma de cupos de sus categorías ({suma_categorias})"
                    )
            actualizar_cupo = True

        sede_id_eff = sede_id if actualizar_sede else evento.sede_id
        fecha_eff = fecha if fecha is not None else evento.fecha
        cupo_eff = cupo_maximo if actualizar_cupo else evento.cupo_maximo
        sede = EventoService._validar_sede_evento(sede_id_eff, fecha_eff, cupo_eff, evento_actual=evento)

        if lugar is not None:
            lugar_limpio = lugar.strip()
            if lugar_limpio:
                lugar = lugar_limpio
            elif sede:
                lugar = sede.nombre
            else:
                raise ValidationError("El lugar del evento no puede estar vacío")

        return EventoRepository.update(
            evento,
            nombre=nombre,
            deporte_id=deporte_id,
            sede_id=sede_id,
            actualizar_sede=actualizar_sede,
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
    def obtener_por_categoria(categoria_id: int):
        """Obtener inscripciones asociadas a una categoría"""
        return InscripcionRepository.get_by_categoria(categoria_id)

    @staticmethod
    def obtener_por_equipo(equipo_id: int):
        """Obtener inscripciones asociadas a un equipo"""
        return InscripcionRepository.get_by_equipo(equipo_id)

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
    def _validar_categoria_inscripcion(evento: Evento, categoria_id: Optional[int],
                                      exclude_id: int = None,
                                      validar_cupo: bool = True) -> Optional[CategoriaEvento]:
        if categoria_id is None:
            return None
        categoria = CategoriaEventoRepository.get_by_id(categoria_id)
        if not categoria:
            raise ValidationError(f"No se encontró la categoría con ID {categoria_id}")
        if categoria.evento_id != evento.id:
            raise ValidationError(
                f"La categoría '{categoria.nombre}' no pertenece al evento '{evento.nombre}'"
            )
        if validar_cupo and categoria.cupo_maximo is not None:
            activos = InscripcionRepository.count_activas_por_categoria(
                categoria.id,
                exclude_id=exclude_id,
            )
            if activos >= categoria.cupo_maximo:
                raise ValidationError(f"La categoría '{categoria.nombre}' no tiene cupos disponibles")
        return categoria

    @staticmethod
    def _validar_equipo_inscripcion(evento: Evento, equipo_id: Optional[int],
                                    validar_activo: bool = True) -> Optional[Equipo]:
        if equipo_id is None:
            return None
        equipo = EquipoRepository.get_by_id(equipo_id)
        if not equipo:
            raise ValidationError(f"No se encontró el equipo con ID {equipo_id}")
        if equipo.deporte_id != evento.deporte_id:
            raise ValidationError(
                f"El equipo '{equipo.nombre}' pertenece al deporte '{equipo.deporte.nombre}' "
                f"y no al deporte del evento '{evento.deporte.nombre}'"
            )
        if validar_activo and not equipo.activo:
            raise ValidationError(
                f"El equipo '{equipo.nombre}' está inactivo y no puede asignarse a la inscripción"
            )
        return equipo

    @staticmethod
    def crear(evento_id: int, participante_id: int, numero_inscripcion: str = None,
              estado: str = EventoParticipante.ESTADO_CONFIRMADA,
              observaciones: str = None,
              categoria_id: int = None,
              equipo_id: int = None) -> EventoParticipante:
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
        InscripcionService._validar_categoria_inscripcion(
            evento,
            categoria_id,
            exclude_id=existente.id if existente else None,
            validar_cupo=True,
        )
        InscripcionService._validar_equipo_inscripcion(evento, equipo_id, validar_activo=True)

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
                categoria_id=categoria_id,
                actualizar_categoria=True,
                equipo_id=equipo_id,
                actualizar_equipo=True,
            )

        numero_final = InscripcionService._normalizar_y_validar_numero(evento_id, numero_inscripcion)
        return InscripcionRepository.create(
            evento_id=evento_id,
            participante_id=participante_id,
            numero_inscripcion=numero_final,
            estado=estado,
            observaciones=obs_limpia,
            categoria_id=categoria_id,
            equipo_id=equipo_id,
        )

    @staticmethod
    def actualizar(inscripcion_id: int, numero_inscripcion: str = None,
                   estado: str = None, observaciones: str = None,
                   actualizar_observaciones: bool = False,
                   categoria_id: int = None,
                   actualizar_categoria: bool = False,
                   equipo_id: int = None,
                   actualizar_equipo: bool = False) -> EventoParticipante:
        """Actualizar estado, número, categoría, equipo u observaciones de una inscripción"""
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

        estado_eff = estado if estado is not None else inscripcion.estado
        quedo_activa = estado_eff in EventoParticipante.ESTADOS_ACTIVOS
        cambia_categoria = actualizar_categoria or categoria_id is not None
        categoria_id_eff = categoria_id if cambia_categoria else inscripcion.categoria_id
        reactivada = (
            inscripcion.estado == EventoParticipante.ESTADO_CANCELADA and quedo_activa
        )
        if cambia_categoria or reactivada:
            InscripcionService._validar_categoria_inscripcion(
                inscripcion.evento,
                categoria_id_eff,
                exclude_id=inscripcion.id,
                validar_cupo=quedo_activa,
            )

        cambia_equipo = actualizar_equipo or equipo_id is not None
        equipo_id_eff = equipo_id if cambia_equipo else inscripcion.equipo_id
        if cambia_equipo or reactivada:
            InscripcionService._validar_equipo_inscripcion(
                inscripcion.evento,
                equipo_id_eff,
                validar_activo=(equipo_id_eff != inscripcion.equipo_id or reactivada),
            )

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
            categoria_id=categoria_id,
            actualizar_categoria=actualizar_categoria,
            equipo_id=equipo_id,
            actualizar_equipo=actualizar_equipo,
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


class SedeService:
    """Servicio con lógica de negocio para Sede / Escenario Deportivo"""

    TIPOS_VALIDOS = {codigo for codigo, _ in Sede.TIPOS_ESCENARIO}

    @staticmethod
    def obtener_todas():
        """Obtener todas las sedes"""
        return SedeRepository.get_all()

    @staticmethod
    def obtener_disponibles():
        """Obtener las sedes disponibles"""
        return SedeRepository.get_disponibles()

    @staticmethod
    def obtener_filtradas(ciudad: str = None, tipo: str = None, disponible: Optional[bool] = None):
        """Obtener sedes filtradas por ciudad, tipo y disponibilidad"""
        ciudad_limpia = ciudad.strip() if ciudad and ciudad.strip() else None
        tipo_limpio = tipo.strip() if tipo and tipo.strip() else None
        return SedeRepository.get_filtradas(
            ciudad=ciudad_limpia,
            tipo=tipo_limpio,
            disponible=disponible,
        )

    @staticmethod
    def obtener_por_id(sede_id: int) -> Optional[Sede]:
        """Obtener una sede por su ID"""
        return SedeRepository.get_by_id(sede_id)

    @staticmethod
    def contar_disponibles() -> int:
        """Contar sedes disponibles"""
        return SedeRepository.count_disponibles()

    @staticmethod
    def _validar_capacidad(capacidad: Optional[int]):
        if capacidad is None:
            return
        if isinstance(capacidad, bool) or not isinstance(capacidad, int) or capacidad < 1:
            raise ValidationError("La capacidad de la sede debe ser un número entero mayor o igual a 1")

    @staticmethod
    def _validar_texto_obligatorio(valor: Optional[str], mensaje: str) -> str:
        limpio = valor.strip() if valor else ''
        if not limpio:
            raise ValidationError(mensaje)
        return limpio

    @staticmethod
    def _validar_capacidad_contra_eventos_futuros(sede_id: int, nueva_capacidad: int):
        for evento in EventoRepository.get_futuros_by_sede(sede_id):
            if evento.cupo_maximo is not None and nueva_capacidad < evento.cupo_maximo:
                raise ValidationError(
                    f"La capacidad ({nueva_capacidad}) no puede ser menor al cupo máximo "
                    f"del evento futuro '{evento.nombre}' ({evento.cupo_maximo})"
                )
            activos = evento.inscritos_activos
            if nueva_capacidad < activos:
                raise ValidationError(
                    f"La capacidad ({nueva_capacidad}) no puede ser menor que los inscritos "
                    f"activos del evento futuro '{evento.nombre}' ({activos})"
                )

    @staticmethod
    def crear(nombre: str, tipo: str, ciudad: str, direccion: str,
              capacidad: int = None, disponible: bool = True,
              observaciones: str = None) -> Sede:
        """Crear una nueva sede con validaciones de negocio"""
        nombre_limpio = SedeService._validar_texto_obligatorio(nombre, "El nombre de la sede es obligatorio")
        ciudad_limpia = SedeService._validar_texto_obligatorio(ciudad, "La ciudad de la sede es obligatoria")
        direccion_limpia = SedeService._validar_texto_obligatorio(
            direccion, "La dirección de la sede es obligatoria"
        )
        if tipo not in SedeService.TIPOS_VALIDOS:
            raise ValidationError(f"Tipo de escenario inválido: '{tipo}'")

        if SedeRepository.get_by_nombre_ci(nombre_limpio):
            raise ValidationError(f"Ya existe una sede con el nombre '{nombre_limpio}'")

        SedeService._validar_capacidad(capacidad)
        obs_limpia = observaciones.strip() if observaciones and observaciones.strip() else None

        return SedeRepository.create(
            nombre=nombre_limpio,
            tipo=tipo,
            ciudad=ciudad_limpia,
            direccion=direccion_limpia,
            capacidad=capacidad,
            disponible=disponible,
            observaciones=obs_limpia,
        )

    @staticmethod
    def actualizar(sede_id: int, nombre: str = None, tipo: str = None,
                   ciudad: str = None, direccion: str = None,
                   capacidad: int = None, actualizar_capacidad: bool = False,
                   disponible: bool = None, observaciones: str = None,
                   actualizar_observaciones: bool = False) -> Sede:
        """Actualizar una sede existente con validaciones de negocio"""
        sede = SedeRepository.get_by_id(sede_id)
        if not sede:
            raise ValidationError(f"No se encontró la sede con ID {sede_id}")

        if nombre is not None:
            nombre = SedeService._validar_texto_obligatorio(nombre, "El nombre de la sede no puede estar vacío")
            duplicada = SedeRepository.get_by_nombre_ci(nombre, exclude_id=sede_id)
            if duplicada:
                raise ValidationError(f"Ya existe otra sede con el nombre '{nombre}'")

        if ciudad is not None:
            ciudad = SedeService._validar_texto_obligatorio(ciudad, "La ciudad de la sede no puede estar vacía")
        if direccion is not None:
            direccion = SedeService._validar_texto_obligatorio(
                direccion, "La dirección de la sede no puede estar vacía"
            )
        if tipo is not None and tipo not in SedeService.TIPOS_VALIDOS:
            raise ValidationError(f"Tipo de escenario inválido: '{tipo}'")

        if actualizar_capacidad or capacidad is not None:
            SedeService._validar_capacidad(capacidad)
            if capacidad is not None:
                SedeService._validar_capacidad_contra_eventos_futuros(sede_id, capacidad)
            actualizar_capacidad = True

        obs_final = None
        if actualizar_observaciones:
            obs_final = observaciones.strip() if observaciones and observaciones.strip() else None

        return SedeRepository.update(
            sede,
            nombre=nombre,
            tipo=tipo,
            ciudad=ciudad,
            direccion=direccion,
            capacidad=capacidad,
            actualizar_capacidad=actualizar_capacidad,
            disponible=disponible,
            observaciones=obs_final,
            actualizar_observaciones=actualizar_observaciones,
        )

    @staticmethod
    def eliminar(sede_id: int) -> bool:
        """Eliminar una sede validando que no tenga eventos asociados"""
        sede = SedeRepository.get_by_id(sede_id)
        if not sede:
            raise ValidationError(f"No se encontró la sede con ID {sede_id}")

        if EventoRepository.get_by_sede(sede_id).exists():
            raise ValidationError(
                f"No se puede eliminar la sede '{sede.nombre}' porque tiene eventos asociados"
            )

        return SedeRepository.delete(sede_id)


class CategoriaEventoService:
    """Servicio con lógica de negocio para CategoriaEvento"""

    GENEROS_VALIDOS = {codigo for codigo, _ in CategoriaEvento.GENEROS}

    @staticmethod
    def obtener_todas():
        """Obtener todas las categorías de eventos"""
        return CategoriaEventoRepository.get_all()

    @staticmethod
    def obtener_filtradas(evento_id: int = None, genero: str = None):
        """Obtener categorías filtradas por evento y/o género"""
        genero_limpio = genero.strip() if genero and genero.strip() else None
        return CategoriaEventoRepository.get_filtradas(
            evento_id=evento_id,
            genero=genero_limpio,
        )

    @staticmethod
    def obtener_por_id(categoria_id: int) -> Optional[CategoriaEvento]:
        """Obtener una categoría por su ID"""
        return CategoriaEventoRepository.get_by_id(categoria_id)

    @staticmethod
    def obtener_por_evento(evento_id: int):
        """Obtener categorías asociadas a un evento"""
        return CategoriaEventoRepository.get_by_evento(evento_id)

    @staticmethod
    def _validar_evento_vigente(evento: Evento, mensaje: str):
        if evento.fecha < timezone.now():
            raise ValidationError(mensaje)

    @staticmethod
    def _validar_nombre_unico(evento_id: int, nombre: str, exclude_id: int = None) -> str:
        nombre_limpio = nombre.strip() if nombre else ''
        if not nombre_limpio:
            raise ValidationError("El nombre de la categoría no puede estar vacío")
        existente = CategoriaEventoRepository.get_by_evento_y_nombre_ci(
            evento_id,
            nombre_limpio,
            exclude_id=exclude_id,
        )
        if existente:
            raise ValidationError(
                f"Ya existe la categoría '{nombre_limpio}' en este evento"
            )
        return nombre_limpio

    @staticmethod
    def _validar_genero(genero: str):
        if genero not in CategoriaEventoService.GENEROS_VALIDOS:
            raise ValidationError(f"Género de categoría inválido: '{genero}'")

    @staticmethod
    def _validar_entero_positivo(valor: Optional[int], mensaje: str):
        if valor is None:
            return
        if isinstance(valor, bool) or not isinstance(valor, int) or valor < 1:
            raise ValidationError(mensaje)

    @staticmethod
    def _validar_edades(edad_minima: Optional[int], edad_maxima: Optional[int]):
        CategoriaEventoService._validar_entero_positivo(
            edad_minima,
            "La edad mínima debe ser un número entero mayor o igual a 1",
        )
        CategoriaEventoService._validar_entero_positivo(
            edad_maxima,
            "La edad máxima debe ser un número entero mayor o igual a 1",
        )
        if edad_minima is not None and edad_maxima is not None and edad_maxima < edad_minima:
            raise ValidationError(
                f"La edad máxima ({edad_maxima}) no puede ser menor que la edad mínima ({edad_minima})"
            )

    @staticmethod
    def _validar_cupo(evento: Evento, cupo_maximo: Optional[int],
                      categoria_actual: CategoriaEvento = None):
        if cupo_maximo is None:
            return
        CategoriaEventoService._validar_entero_positivo(
            cupo_maximo,
            "El cupo máximo de la categoría debe ser un número entero mayor o igual a 1",
        )
        if categoria_actual is not None:
            activos = InscripcionRepository.count_activas_por_categoria(categoria_actual.id)
            if cupo_maximo < activos:
                raise ValidationError(
                    f"El cupo máximo ({cupo_maximo}) no puede ser menor que "
                    f"los inscritos activos actuales ({activos})"
                )
        if evento.cupo_maximo is not None:
            exclude_id = categoria_actual.id if categoria_actual else None
            otros_cupos = CategoriaEventoRepository.sum_cupos_por_evento(
                evento.id,
                exclude_id=exclude_id,
            )
            if otros_cupos + cupo_maximo > evento.cupo_maximo:
                raise ValidationError(
                    f"La suma de cupos de las categorías ({otros_cupos + cupo_maximo}) supera "
                    f"el cupo máximo del evento ({evento.cupo_maximo})"
                )

    @staticmethod
    def crear(evento_id: int, nombre: str,
              genero: str = CategoriaEvento.GENERO_MIXTO,
              edad_minima: int = None, edad_maxima: int = None,
              cupo_maximo: int = None, descripcion: str = None) -> CategoriaEvento:
        """Crear una nueva categoría validando invariantes del evento y cupos"""
        evento = EventoRepository.get_by_id(evento_id)
        if not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        CategoriaEventoService._validar_evento_vigente(
            evento,
            "No se pueden crear categorías para eventos pasados",
        )
        nombre_limpio = CategoriaEventoService._validar_nombre_unico(evento_id, nombre)
        CategoriaEventoService._validar_genero(genero)
        CategoriaEventoService._validar_edades(edad_minima, edad_maxima)
        CategoriaEventoService._validar_cupo(evento, cupo_maximo)

        desc_limpia = descripcion.strip() if descripcion and descripcion.strip() else None
        return CategoriaEventoRepository.create(
            evento_id=evento_id,
            nombre=nombre_limpio,
            genero=genero,
            edad_minima=edad_minima,
            edad_maxima=edad_maxima,
            cupo_maximo=cupo_maximo,
            descripcion=desc_limpia,
        )

    @staticmethod
    def actualizar(categoria_id: int, nombre: str = None,
                   genero: str = None, edad_minima: int = None,
                   actualizar_edad_minima: bool = False,
                   edad_maxima: int = None,
                   actualizar_edad_maxima: bool = False,
                   cupo_maximo: int = None, actualizar_cupo: bool = False,
                   descripcion: str = None,
                   actualizar_descripcion: bool = False) -> CategoriaEvento:
        """Actualizar una categoría existente validando rango etario y cupos"""
        categoria = CategoriaEventoRepository.get_by_id(categoria_id)
        if not categoria:
            raise ValidationError(f"No se encontró la categoría con ID {categoria_id}")

        CategoriaEventoService._validar_evento_vigente(
            categoria.evento,
            "No se pueden editar categorías de eventos pasados",
        )

        if nombre is not None:
            nombre = CategoriaEventoService._validar_nombre_unico(
                categoria.evento_id,
                nombre,
                exclude_id=categoria.id,
            )

        if genero is not None:
            CategoriaEventoService._validar_genero(genero)

        if actualizar_edad_minima or edad_minima is not None:
            actualizar_edad_minima = True
        if actualizar_edad_maxima or edad_maxima is not None:
            actualizar_edad_maxima = True

        edad_min_eff = edad_minima if actualizar_edad_minima else categoria.edad_minima
        edad_max_eff = edad_maxima if actualizar_edad_maxima else categoria.edad_maxima
        CategoriaEventoService._validar_edades(edad_min_eff, edad_max_eff)

        if actualizar_cupo or cupo_maximo is not None:
            CategoriaEventoService._validar_cupo(
                categoria.evento,
                cupo_maximo,
                categoria_actual=categoria,
            )
            actualizar_cupo = True

        desc_final = None
        if actualizar_descripcion:
            desc_final = descripcion.strip() if descripcion and descripcion.strip() else None

        return CategoriaEventoRepository.update(
            categoria,
            nombre=nombre,
            genero=genero,
            edad_minima=edad_minima,
            actualizar_edad_minima=actualizar_edad_minima,
            edad_maxima=edad_maxima,
            actualizar_edad_maxima=actualizar_edad_maxima,
            cupo_maximo=cupo_maximo,
            actualizar_cupo=actualizar_cupo,
            descripcion=desc_final,
            actualizar_descripcion=actualizar_descripcion,
        )

    @staticmethod
    def eliminar(categoria_id: int) -> bool:
        """Eliminar una categoría validando que el evento esté vigente y no tenga inscripciones"""
        categoria = CategoriaEventoRepository.get_by_id(categoria_id)
        if not categoria:
            raise ValidationError(f"No se encontró la categoría con ID {categoria_id}")

        CategoriaEventoService._validar_evento_vigente(
            categoria.evento,
            "No se pueden eliminar categorías de eventos pasados",
        )

        if InscripcionRepository.get_by_categoria(categoria_id).exists():
            raise ValidationError(
                f"No se puede eliminar la categoría '{categoria.nombre}' porque tiene inscripciones asociadas"
            )

        return CategoriaEventoRepository.delete(categoria_id)


class EquipoService:
    """Servicio con lógica de negocio para Equipo / Club"""

    @staticmethod
    def obtener_todos():
        """Obtener todos los equipos"""
        return EquipoRepository.get_all()

    @staticmethod
    def obtener_activos():
        """Obtener únicamente los equipos activos"""
        return EquipoRepository.get_activos()

    @staticmethod
    def obtener_activos_por_deporte(deporte_id: int):
        """Obtener equipos activos pertenecientes a un deporte"""
        return EquipoRepository.get_activos_por_deporte(deporte_id)

    @staticmethod
    def obtener_filtrados(deporte_id: int = None, ciudad: str = None,
                          activo: Optional[bool] = None):
        """Obtener equipos filtrados por deporte, ciudad y/o estado activo"""
        ciudad_limpia = ciudad.strip() if ciudad and ciudad.strip() else None
        return EquipoRepository.get_filtrados(
            deporte_id=deporte_id,
            ciudad=ciudad_limpia,
            activo=activo,
        )

    @staticmethod
    def obtener_por_id(equipo_id: int) -> Optional[Equipo]:
        """Obtener un equipo por su ID"""
        return EquipoRepository.get_by_id(equipo_id)

    @staticmethod
    def contar_activos() -> int:
        """Contar equipos activos"""
        return EquipoRepository.count_activos()

    @staticmethod
    def _validar_texto_obligatorio(valor: Optional[str], mensaje: str) -> str:
        texto = valor.strip() if valor else ''
        if not texto:
            raise ValidationError(mensaje)
        return texto

    @staticmethod
    def _validar_nombre_unico(nombre: str, exclude_id: int = None) -> str:
        nombre_limpio = EquipoService._validar_texto_obligatorio(
            nombre,
            "El nombre del equipo no puede estar vacío",
        )
        existente = EquipoRepository.get_by_nombre_ci(nombre_limpio, exclude_id=exclude_id)
        if existente:
            raise ValidationError(f"Ya existe un equipo con el nombre '{nombre_limpio}'")
        return nombre_limpio

    @staticmethod
    def _normalizar_sigla(sigla: Optional[str]) -> Optional[str]:
        if not sigla or not sigla.strip():
            return None
        sigla_limpia = sigla.strip().upper()
        if len(sigla_limpia) > 15:
            raise ValidationError("La sigla del equipo no puede superar los 15 caracteres")
        return sigla_limpia

    @staticmethod
    def _limpiar_texto_opcional(valor: Optional[str]) -> Optional[str]:
        return valor.strip() if valor and valor.strip() else None

    @staticmethod
    def crear(nombre: str, deporte_id: int, ciudad: str,
              sigla: str = None, entrenador: str = None,
              activo: bool = True, descripcion: str = None) -> Equipo:
        """Crear un nuevo equipo validando unicidad y deporte"""
        nombre_limpio = EquipoService._validar_nombre_unico(nombre)
        ciudad_limpia = EquipoService._validar_texto_obligatorio(
            ciudad,
            "La ciudad del equipo no puede estar vacía",
        )
        deporte = DeporteRepository.get_by_id(deporte_id)
        if not deporte:
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        return EquipoRepository.create(
            nombre=nombre_limpio,
            deporte_id=deporte_id,
            ciudad=ciudad_limpia,
            sigla=EquipoService._normalizar_sigla(sigla),
            entrenador=EquipoService._limpiar_texto_opcional(entrenador),
            activo=bool(activo),
            descripcion=EquipoService._limpiar_texto_opcional(descripcion),
        )

    @staticmethod
    def actualizar(equipo_id: int, nombre: str = None,
                   sigla: str = None, actualizar_sigla: bool = False,
                   deporte_id: int = None, ciudad: str = None,
                   entrenador: str = None, actualizar_entrenador: bool = False,
                   activo: bool = None,
                   descripcion: str = None,
                   actualizar_descripcion: bool = False) -> Equipo:
        """Actualizar un equipo existente protegiendo consistencia de deporte"""
        equipo = EquipoRepository.get_by_id(equipo_id)
        if not equipo:
            raise ValidationError(f"No se encontró el equipo con ID {equipo_id}")

        if nombre is not None:
            nombre = EquipoService._validar_nombre_unico(nombre, exclude_id=equipo_id)
        if ciudad is not None:
            ciudad = EquipoService._validar_texto_obligatorio(
                ciudad,
                "La ciudad del equipo no puede estar vacía",
            )
        if deporte_id is not None and deporte_id != equipo.deporte_id:
            deporte = DeporteRepository.get_by_id(deporte_id)
            if not deporte:
                raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")
            inscripciones_otro_deporte = (
                InscripcionRepository.get_by_equipo(equipo_id)
                .exclude(evento__deporte_id=deporte_id)
                .exists()
            )
            if inscripciones_otro_deporte:
                raise ValidationError(
                    f"No se puede cambiar el deporte del equipo '{equipo.nombre}' "
                    "porque tiene inscripciones en eventos de otro deporte"
                )

        sigla_final = None
        if actualizar_sigla or sigla is not None:
            sigla_final = EquipoService._normalizar_sigla(sigla)
            actualizar_sigla = True

        entrenador_final = None
        if actualizar_entrenador or entrenador is not None:
            entrenador_final = EquipoService._limpiar_texto_opcional(entrenador)
            actualizar_entrenador = True

        desc_final = None
        if actualizar_descripcion or descripcion is not None:
            desc_final = EquipoService._limpiar_texto_opcional(descripcion)
            actualizar_descripcion = True

        return EquipoRepository.update(
            equipo,
            nombre=nombre,
            sigla=sigla_final,
            actualizar_sigla=actualizar_sigla,
            deporte_id=deporte_id,
            ciudad=ciudad,
            entrenador=entrenador_final,
            actualizar_entrenador=actualizar_entrenador,
            activo=activo,
            descripcion=desc_final,
            actualizar_descripcion=actualizar_descripcion,
        )

    @staticmethod
    def eliminar(equipo_id: int) -> bool:
        """Eliminar un equipo validando que no tenga miembros ni inscripciones asociadas"""
        equipo = EquipoRepository.get_by_id(equipo_id)
        if not equipo:
            raise ValidationError(f"No se encontró el equipo con ID {equipo_id}")

        if ParticipanteRepository.get_by_equipo(equipo_id).exists():
            raise ValidationError(
                f"No se puede eliminar el equipo '{equipo.nombre}' porque tiene miembros afiliados"
            )
        if InscripcionRepository.get_by_equipo(equipo_id).exists():
            raise ValidationError(
                f"No se puede eliminar el equipo '{equipo.nombre}' porque tiene inscripciones asociadas"
            )

        return EquipoRepository.delete(equipo_id)

    @staticmethod
    def agregar_miembro(equipo_id: int, participante_id: int) -> Participante:
        """Afiliar un participante disponible a un equipo activo"""
        equipo = EquipoRepository.get_by_id(equipo_id)
        if not equipo:
            raise ValidationError(f"No se encontró el equipo con ID {equipo_id}")
        if not equipo.activo:
            raise ValidationError(
                f"El equipo '{equipo.nombre}' está inactivo y no admite nuevos miembros"
            )

        participante = ParticipanteRepository.get_by_id(participante_id)
        if not participante:
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")

        if participante.equipo_id == equipo_id:
            raise ValidationError(
                f"El participante '{participante.nombre_completo}' ya pertenece a este equipo"
            )
        if participante.equipo_id is not None:
            raise ValidationError(
                f"El participante '{participante.nombre_completo}' ya pertenece al equipo "
                f"'{participante.equipo.nombre}'; desvincúlelo primero o cámbielo desde su ficha"
            )

        return ParticipanteRepository.update(
            participante,
            equipo_id=equipo_id,
            actualizar_equipo=True,
        )

    @staticmethod
    def remover_miembro(equipo_id: int, participante_id: int) -> Participante:
        """Desvincular un participante perteneciente al equipo"""
        equipo = EquipoRepository.get_by_id(equipo_id)
        if not equipo:
            raise ValidationError(f"No se encontró el equipo con ID {equipo_id}")

        participante = ParticipanteRepository.get_by_id(participante_id)
        if not participante:
            raise ValidationError(f"No se encontró el participante con ID {participante_id}")

        if participante.equipo_id != equipo_id:
            raise ValidationError(
                f"El participante '{participante.nombre_completo}' no pertenece al equipo '{equipo.nombre}'"
            )

        return ParticipanteRepository.update(
            participante,
            equipo_id=None,
            actualizar_equipo=True,
        )


class ArbitroService:
    """Servicio con lógica de negocio para Arbitro / Juez"""

    NIVELES_VALIDOS = {codigo for codigo, _ in Arbitro.NIVELES}

    @staticmethod
    def obtener_todos():
        """Obtener todos los árbitros"""
        return ArbitroRepository.get_all()

    @staticmethod
    def obtener_disponibles():
        """Obtener únicamente los árbitros disponibles"""
        return ArbitroRepository.get_disponibles()

    @staticmethod
    def obtener_disponibles_por_deporte(deporte_id: int):
        """Obtener árbitros disponibles pertenecientes a un deporte"""
        return ArbitroRepository.get_disponibles_por_deporte(deporte_id)

    @staticmethod
    def obtener_filtrados(deporte_id: int = None, nivel: str = None,
                          disponible: Optional[bool] = None):
        """Obtener árbitros filtrados por deporte, nivel y/o disponibilidad"""
        nivel_limpio = nivel.strip() if nivel and nivel.strip() else None
        return ArbitroRepository.get_filtrados(
            deporte_id=deporte_id,
            nivel=nivel_limpio,
            disponible=disponible,
        )

    @staticmethod
    def obtener_por_id(arbitro_id: int) -> Optional[Arbitro]:
        """Obtener un árbitro por su ID"""
        return ArbitroRepository.get_by_id(arbitro_id)

    @staticmethod
    def contar_disponibles() -> int:
        """Contar árbitros disponibles"""
        return ArbitroRepository.count_disponibles()

    @staticmethod
    def _validar_texto_obligatorio(valor: Optional[str], mensaje: str) -> str:
        texto = valor.strip() if valor else ''
        if not texto:
            raise ValidationError(mensaje)
        return texto

    @staticmethod
    def _validar_email_unico(email: str, exclude_id: int = None) -> str:
        email_limpio = ArbitroService._validar_texto_obligatorio(
            email,
            "El email del árbitro es obligatorio",
        ).lower()
        if '@' not in email_limpio:
            raise ValidationError("El email del árbitro no tiene un formato válido")
        existente = ArbitroRepository.get_by_email_ci(email_limpio, exclude_id=exclude_id)
        if existente:
            raise ValidationError(f"Ya existe un árbitro registrado con el email '{email_limpio}'")
        return email_limpio

    @staticmethod
    def _validar_licencia_unica(licencia: str, exclude_id: int = None) -> str:
        lic_limpia = ArbitroService._validar_texto_obligatorio(
            licencia,
            "El número de licencia del árbitro no puede estar vacío",
        ).upper()
        if len(lic_limpia) > 50:
            raise ValidationError("La licencia del árbitro no puede superar los 50 caracteres")
        existente = ArbitroRepository.get_by_licencia_ci(lic_limpia, exclude_id=exclude_id)
        if existente:
            raise ValidationError(f"Ya existe un árbitro registrado con la licencia '{lic_limpia}'")
        return lic_limpia

    @staticmethod
    def _validar_nivel(nivel: str):
        if nivel not in ArbitroService.NIVELES_VALIDOS:
            raise ValidationError(f"Nivel de certificación inválido: '{nivel}'")

    @staticmethod
    def _limpiar_texto_opcional(valor: Optional[str]) -> Optional[str]:
        return valor.strip() if valor and valor.strip() else None

    @staticmethod
    def crear(nombre: str, apellido: str, email: str, licencia: str,
              deporte_id: int, nivel: str = Arbitro.NIVEL_LOCAL,
              telefono: str = None, disponible: bool = True,
              observaciones: str = None) -> Arbitro:
        """Crear un nuevo árbitro validando email y licencia únicos"""
        nombre_limpio = ArbitroService._validar_texto_obligatorio(
            nombre,
            "El nombre del árbitro no puede estar vacío",
        )
        apellido_limpio = ArbitroService._validar_texto_obligatorio(
            apellido,
            "El apellido del árbitro no puede estar vacío",
        )
        email_limpio = ArbitroService._validar_email_unico(email)
        licencia_limpia = ArbitroService._validar_licencia_unica(licencia)
        ArbitroService._validar_nivel(nivel)

        deporte = DeporteRepository.get_by_id(deporte_id)
        if not deporte:
            raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")

        return ArbitroRepository.create(
            nombre=nombre_limpio,
            apellido=apellido_limpio,
            email=email_limpio,
            telefono=ArbitroService._limpiar_texto_opcional(telefono),
            licencia=licencia_limpia,
            nivel=nivel,
            deporte_id=deporte_id,
            disponible=bool(disponible),
            observaciones=ArbitroService._limpiar_texto_opcional(observaciones),
        )

    @staticmethod
    def actualizar(arbitro_id: int, nombre: str = None, apellido: str = None,
                   email: str = None, telefono: str = None,
                   actualizar_telefono: bool = False, licencia: str = None,
                   nivel: str = None, deporte_id: int = None,
                   disponible: bool = None, observaciones: str = None,
                   actualizar_observaciones: bool = False) -> Arbitro:
        """Actualizar un árbitro existente protegiendo coherencia de asignaciones"""
        arbitro = ArbitroRepository.get_by_id(arbitro_id)
        if not arbitro:
            raise ValidationError(f"No se encontró el árbitro con ID {arbitro_id}")

        if nombre is not None:
            nombre = ArbitroService._validar_texto_obligatorio(
                nombre,
                "El nombre del árbitro no puede estar vacío",
            )
        if apellido is not None:
            apellido = ArbitroService._validar_texto_obligatorio(
                apellido,
                "El apellido del árbitro no puede estar vacío",
            )
        if email is not None:
            email = ArbitroService._validar_email_unico(email, exclude_id=arbitro_id)
        if licencia is not None:
            licencia = ArbitroService._validar_licencia_unica(licencia, exclude_id=arbitro_id)
        if nivel is not None:
            ArbitroService._validar_nivel(nivel)

        if deporte_id is not None and deporte_id != arbitro.deporte_id:
            deporte = DeporteRepository.get_by_id(deporte_id)
            if not deporte:
                raise ValidationError(f"No se encontró el deporte con ID {deporte_id}")
            asignaciones_otro_deporte = (
                AsignacionArbitroRepository.get_by_arbitro(arbitro_id)
                .exclude(evento__deporte_id=deporte_id)
                .exists()
            )
            if asignaciones_otro_deporte:
                raise ValidationError(
                    f"No se puede cambiar el deporte del árbitro '{arbitro.nombre_completo}' "
                    "porque tiene asignaciones en eventos de otro deporte"
                )

        tel_final = None
        if actualizar_telefono or telefono is not None:
            tel_final = ArbitroService._limpiar_texto_opcional(telefono)
            actualizar_telefono = True

        obs_final = None
        if actualizar_observaciones or observaciones is not None:
            obs_final = ArbitroService._limpiar_texto_opcional(observaciones)
            actualizar_observaciones = True

        return ArbitroRepository.update(
            arbitro,
            nombre=nombre,
            apellido=apellido,
            email=email,
            telefono=tel_final,
            actualizar_telefono=actualizar_telefono,
            licencia=licencia,
            nivel=nivel,
            deporte_id=deporte_id,
            disponible=disponible,
            observaciones=obs_final,
            actualizar_observaciones=actualizar_observaciones,
        )

    @staticmethod
    def eliminar(arbitro_id: int) -> bool:
        """Eliminar un árbitro validando que no tenga asignaciones en eventos"""
        arbitro = ArbitroRepository.get_by_id(arbitro_id)
        if not arbitro:
            raise ValidationError(f"No se encontró el árbitro con ID {arbitro_id}")

        if AsignacionArbitroRepository.get_by_arbitro(arbitro_id).exists():
            raise ValidationError(
                f"No se puede eliminar el árbitro '{arbitro.nombre_completo}' "
                "porque tiene asignaciones en eventos"
            )

        return ArbitroRepository.delete(arbitro_id)


class AsignacionArbitroService:
    """Servicio con lógica de negocio para asignaciones arbitrales en eventos"""

    ROLES_VALIDOS = {codigo for codigo, _ in EventoArbitro.ROLES}

    @staticmethod
    def obtener_por_evento(evento_id: int):
        """Obtener asignaciones arbitrales de un evento"""
        return AsignacionArbitroRepository.get_by_evento(evento_id)

    @staticmethod
    def obtener_por_arbitro(arbitro_id: int):
        """Obtener asignaciones arbitrales de un árbitro"""
        return AsignacionArbitroRepository.get_by_arbitro(arbitro_id)

    @staticmethod
    def obtener_por_id(asignacion_id: int) -> Optional[EventoArbitro]:
        """Obtener una asignación arbitral por su ID"""
        return AsignacionArbitroRepository.get_by_id(asignacion_id)

    @staticmethod
    def _validar_evento_vigente(evento: Evento, mensaje: str):
        if evento.fecha < timezone.now():
            raise ValidationError(mensaje)

    @staticmethod
    def _validar_conflicto_participante(evento_id: int, arbitro: Arbitro):
        email_arb = arbitro.email.strip().lower()
        for inscripcion in InscripcionRepository.get_by_evento(evento_id):
            if inscripcion.esta_activa and inscripcion.participante.email.strip().lower() == email_arb:
                raise ValidationError(
                    f"El árbitro '{arbitro.nombre_completo}' está inscrito activamente como "
                    "participante en este evento y no puede arbitrarlo"
                )

    @staticmethod
    def asignar(evento_id: int, arbitro_id: int,
                rol: str = EventoArbitro.ROL_PRINCIPAL,
                observaciones: str = None) -> EventoArbitro:
        """Asignar un árbitro a un evento vigente validando coherencia y ausencia de conflictos"""
        evento = EventoRepository.get_by_id(evento_id)
        if not evento:
            raise ValidationError(f"No se encontró el evento con ID {evento_id}")

        AsignacionArbitroService._validar_evento_vigente(
            evento,
            "No se pueden asignar árbitros a eventos pasados",
        )

        arbitro = ArbitroRepository.get_by_id(arbitro_id)
        if not arbitro:
            raise ValidationError(f"No se encontró el árbitro con ID {arbitro_id}")
        if not arbitro.disponible:
            raise ValidationError(
                f"El árbitro '{arbitro.nombre_completo}' no se encuentra disponible"
            )
        if arbitro.deporte_id != evento.deporte_id:
            raise ValidationError(
                f"El árbitro '{arbitro.nombre_completo}' pertenece a '{arbitro.deporte.nombre}' "
                f"y no al deporte del evento '{evento.deporte.nombre}'"
            )

        if rol not in AsignacionArbitroService.ROLES_VALIDOS:
            raise ValidationError(f"Rol arbitral inválido: '{rol}'")

        if AsignacionArbitroRepository.get_by_evento_y_arbitro(evento_id, arbitro_id):
            raise ValidationError(
                f"El árbitro '{arbitro.nombre_completo}' ya está asignado a este evento"
            )

        if (rol == EventoArbitro.ROL_PRINCIPAL
                and AsignacionArbitroRepository.existe_principal_en_evento(evento_id)):
            raise ValidationError(
                f"El evento '{evento.nombre}' ya tiene un Árbitro Principal asignado"
            )

        if AsignacionArbitroRepository.existe_conflicto_horario(
            arbitro_id, evento.fecha, exclude_evento_id=evento_id
        ):
            raise ValidationError(
                f"El árbitro '{arbitro.nombre_completo}' ya está asignado a otro evento "
                "en esa misma fecha y hora"
            )

        AsignacionArbitroService._validar_conflicto_participante(evento_id, arbitro)

        obs_limpia = observaciones.strip() if observaciones and observaciones.strip() else None
        return AsignacionArbitroRepository.create(
            evento_id=evento_id,
            arbitro_id=arbitro_id,
            rol=rol,
            observaciones=obs_limpia,
        )

    @staticmethod
    def remover(evento_id: int, asignacion_id: int) -> bool:
        """Remover una asignación arbitral de un evento vigente"""
        asignacion = AsignacionArbitroRepository.get_by_id(asignacion_id)
        if not asignacion or asignacion.evento_id != evento_id:
            raise ValidationError(f"No se encontró la asignación arbitral con ID {asignacion_id}")

        AsignacionArbitroService._validar_evento_vigente(
            asignacion.evento,
            "No se pueden remover árbitros de eventos pasados",
        )

        return AsignacionArbitroRepository.delete(asignacion_id)

