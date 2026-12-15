from datetime import timedelta
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import Evento, EventoParticipante, Sede, CategoriaEvento, Equipo, Arbitro, EventoArbitro
from .repositories import (
    InscripcionRepository,
    EventoRepository,
    SedeRepository,
    CategoriaEventoRepository,
    ParticipanteRepository,
    EquipoRepository,
    ArbitroRepository,
    AsignacionArbitroRepository,
)
from .services import (
    DeporteService,
    EventoService,
    ParticipanteService,
    InscripcionService,
    SedeService,
    CategoriaEventoService,
    EquipoService,
    ArbitroService,
    AsignacionArbitroService,
)


class BaseDatosTestMixin:
    """Datos base reutilizables para pruebas de inscripciones."""

    def setUp(self):
        super().setUp()
        self.deporte = DeporteService.crear(nombre='Atletismo', descripcion='Carreras')
        self.ahora = timezone.now()
        self.fecha_futura = self.ahora + timedelta(days=10)
        self.fecha_pasada = self.ahora - timedelta(days=5)

        self.evento_futuro = EventoService.crear(
            nombre='Maratón Quito',
            deporte_id=self.deporte.id,
            fecha=self.fecha_futura,
            lugar='Parque La Carolina',
            descripcion='10K',
            cupo_maximo=2,
        )
        self.evento_sin_limite = EventoService.crear(
            nombre='Carrera Abierta',
            deporte_id=self.deporte.id,
            fecha=self.fecha_futura + timedelta(days=2),
            lugar='Parque Bicentenario',
        )
        self.evento_pasado = Evento.objects.create(
            nombre='Carrera Histórica',
            deporte=self.deporte,
            fecha=self.fecha_pasada,
            lugar='Estadio Olímpico',
        )

        self.p1 = ParticipanteService.crear('Ana', 'Pérez', 'ana@example.com', '0991111111')
        self.p2 = ParticipanteService.crear('Luis', 'Gómez', 'luis@example.com', '0992222222')
        self.p3 = ParticipanteService.crear('Sofía', 'Vera', 'sofia@example.com', '0993333333')


class InscripcionRepositoryTest(BaseDatosTestMixin, TestCase):
    """Pruebas unitarias para la capa de acceso a datos (Repository)."""

    def test_crud_filtros_y_conteos(self):
        i1 = InscripcionRepository.create(
            evento_id=self.evento_futuro.id,
            participante_id=self.p1.id,
            numero_inscripcion='INS-001',
            estado=EventoParticipante.ESTADO_CONFIRMADA,
            observaciones='Kit entregado',
        )
        i2 = InscripcionRepository.create(
            evento_id=self.evento_futuro.id,
            participante_id=self.p2.id,
            numero_inscripcion='INS-002',
            estado=EventoParticipante.ESTADO_PENDIENTE,
        )
        InscripcionRepository.create(
            evento_id=self.evento_sin_limite.id,
            participante_id=self.p3.id,
            numero_inscripcion='INS-003',
            estado=EventoParticipante.ESTADO_CANCELADA,
        )

        self.assertEqual(InscripcionRepository.get_all().count(), 3)
        self.assertEqual(
            InscripcionRepository.get_filtradas(evento_id=self.evento_futuro.id).count(),
            2,
        )
        self.assertEqual(
            InscripcionRepository.get_filtradas(estado=EventoParticipante.ESTADO_CANCELADA).count(),
            1,
        )
        self.assertEqual(
            InscripcionRepository.get_filtradas(participante_id=self.p1.id).count(),
            1,
        )
        self.assertEqual(InscripcionRepository.count_activas_por_evento(self.evento_futuro.id), 2)
        self.assertEqual(InscripcionRepository.count_activas_totales(), 2)
        self.assertEqual(
            InscripcionRepository.get_numeros_por_evento(self.evento_futuro.id),
            {'INS-001', 'INS-002'},
        )
        self.assertIsNotNone(
            InscripcionRepository.get_by_evento_y_numero(self.evento_futuro.id, 'INS-001')
        )
        self.assertIsNone(
            InscripcionRepository.get_by_evento_y_numero(
                self.evento_futuro.id, 'INS-001', exclude_id=i1.id
            )
        )

        InscripcionRepository.update(i2, estado=EventoParticipante.ESTADO_CONFIRMADA)
        self.assertEqual(InscripcionRepository.get_by_id(i2.id).estado, EventoParticipante.ESTADO_CONFIRMADA)

        self.assertTrue(InscripcionRepository.delete(i1.id))
        self.assertFalse(InscripcionRepository.delete(i1.id))

    def test_evento_repository_cupo_y_prefetch_inscritos_activos(self):
        InscripcionRepository.create(
            evento_id=self.evento_futuro.id,
            participante_id=self.p1.id,
            numero_inscripcion='A-1',
            estado=EventoParticipante.ESTADO_CONFIRMADA,
        )
        InscripcionRepository.create(
            evento_id=self.evento_futuro.id,
            participante_id=self.p2.id,
            numero_inscripcion='A-2',
            estado=EventoParticipante.ESTADO_CANCELADA,
        )
        evento = EventoRepository.get_by_id(self.evento_futuro.id)
        self.assertEqual(evento.inscritos_activos, 1)
        self.assertEqual(evento.cupos_disponibles, 1)
        self.assertFalse(evento.esta_lleno)


class InscripcionServiceTest(BaseDatosTestMixin, TestCase):
    """Pruebas unitarias para reglas de negocio en InscripcionService y EventoService."""

    def test_crear_autogenera_numero_y_evita_colisiones(self):
        i1 = InscripcionService.crear(
            evento_id=self.evento_sin_limite.id,
            participante_id=self.p1.id,
            numero_inscripcion='   ',
        )
        self.assertEqual(i1.numero_inscripcion, f'INS-{self.evento_sin_limite.id}-001')
        self.assertEqual(i1.estado, EventoParticipante.ESTADO_CONFIRMADA)

        # Crear código manual que coincide con -002 para validar salto al -003
        InscripcionService.crear(
            evento_id=self.evento_sin_limite.id,
            participante_id=self.p2.id,
            numero_inscripcion=f'INS-{self.evento_sin_limite.id}-002',
        )
        i3 = InscripcionService.crear(
            evento_id=self.evento_sin_limite.id,
            participante_id=self.p3.id,
        )
        self.assertEqual(i3.numero_inscripcion, f'INS-{self.evento_sin_limite.id}-003')

    def test_rechaza_duplicado_activo_numero_repetido_evento_pasado_y_no_existentes(self):
        InscripcionService.crear(
            evento_id=self.evento_sin_limite.id,
            participante_id=self.p1.id,
            numero_inscripcion='MAN-10',
        )
        with self.assertRaises(ValidationError):
            InscripcionService.crear(
                evento_id=self.evento_sin_limite.id,
                participante_id=self.p1.id,
            )
        with self.assertRaises(ValidationError):
            InscripcionService.crear(
                evento_id=self.evento_sin_limite.id,
                participante_id=self.p2.id,
                numero_inscripcion='  MAN-10  ',
            )
        with self.assertRaises(ValidationError):
            InscripcionService.crear(
                evento_id=self.evento_pasado.id,
                participante_id=self.p1.id,
            )
        with self.assertRaises(ValidationError):
            InscripcionService.crear(evento_id=99999, participante_id=self.p1.id)
        with self.assertRaises(ValidationError):
            InscripcionService.crear(evento_id=self.evento_futuro.id, participante_id=99999)

    def test_delegacion_evento_service_inscribir_y_desinscribir(self):
        self.assertTrue(
            EventoService.inscribir_participante(self.evento_futuro.id, self.p1.id, 'DEL-1')
        )
        self.assertEqual(InscripcionService.contar_activas_por_evento(self.evento_futuro.id), 1)
        self.assertTrue(
            EventoService.desinscribir_participante(self.evento_futuro.id, self.p1.id)
        )
        self.assertEqual(InscripcionService.contar_activas_por_evento(self.evento_futuro.id), 0)

    def test_ciclo_estados_reactivacion_y_bloqueo_en_pasado(self):
        insc = InscripcionService.crear(
            evento_id=self.evento_futuro.id,
            participante_id=self.p1.id,
            estado=EventoParticipante.ESTADO_PENDIENTE,
            observaciones='Pendiente de pago',
        )
        InscripcionService.cambiar_estado(insc.id, EventoParticipante.ESTADO_CONFIRMADA)
        self.assertEqual(
            InscripcionService.obtener_por_id(insc.id).estado,
            EventoParticipante.ESTADO_CONFIRMADA,
        )

        InscripcionService.cambiar_estado(insc.id, EventoParticipante.ESTADO_CANCELADA)
        self.assertEqual(InscripcionService.contar_activas_por_evento(self.evento_futuro.id), 0)

        reactivada = InscripcionService.crear(
            evento_id=self.evento_futuro.id,
            participante_id=self.p1.id,
            estado=EventoParticipante.ESTADO_CONFIRMADA,
            observaciones='Reactivada',
        )
        self.assertEqual(reactivada.id, insc.id)
        self.assertEqual(EventoParticipante.objects.filter(evento=self.evento_futuro).count(), 1)
        self.assertEqual(reactivada.observaciones, 'Reactivada')

        # Crear inscripción histórica directamente para validar bloqueo sobre eventos pasados
        insc_pasada = EventoParticipante.objects.create(
            evento=self.evento_pasado,
            participante=self.p1,
            numero_inscripcion='HIST-1',
            estado=EventoParticipante.ESTADO_CONFIRMADA,
        )
        with self.assertRaises(ValidationError):
            InscripcionService.cambiar_estado(insc_pasada.id, EventoParticipante.ESTADO_CANCELADA)
        with self.assertRaises(ValidationError):
            InscripcionService.actualizar(insc_pasada.id, observaciones='Intento inválido')
        with self.assertRaises(ValidationError):
            InscripcionService.eliminar(insc_pasada.id)

    def test_control_cupo_maximo_en_evento_e_inscripcion(self):
        with self.assertRaises(ValidationError):
            EventoService.crear(
                nombre='Cupo Cero',
                deporte_id=self.deporte.id,
                fecha=self.fecha_futura,
                lugar='Coliseo',
                cupo_maximo=0,
            )

        i1 = InscripcionService.crear(self.evento_futuro.id, self.p1.id)
        InscripcionService.crear(self.evento_futuro.id, self.p2.id)

        # Tercer participante rechazado por cupo lleno (2/2)
        with self.assertRaises(ValidationError):
            InscripcionService.crear(self.evento_futuro.id, self.p3.id)

        # Reducir cupo por debajo de los 2 activos debe fallar
        with self.assertRaises(ValidationError):
            EventoService.actualizar(self.evento_futuro.id, cupo_maximo=1, actualizar_cupo=True)

        # Cancelar i1 libera 1 cupo
        InscripcionService.cambiar_estado(i1.id, EventoParticipante.ESTADO_CANCELADA)
        InscripcionService.crear(self.evento_futuro.id, self.p3.id)

        # Ahora el cupo está lleno (p2 + p3); reactivar i1 debe fallar
        with self.assertRaises(ValidationError):
            InscripcionService.cambiar_estado(i1.id, EventoParticipante.ESTADO_CONFIRMADA)

        # Limpiar cupo_maximo a None (Sin límite) permite reactivar i1
        EventoService.actualizar(self.evento_futuro.id, cupo_maximo=None, actualizar_cupo=True)
        InscripcionService.cambiar_estado(i1.id, EventoParticipante.ESTADO_CONFIRMADA)
        self.assertEqual(InscripcionService.contar_activas_por_evento(self.evento_futuro.id), 3)


class InscripcionViewsTest(BaseDatosTestMixin, TestCase):
    """Pruebas de integración HTTP para la capa de Presentación."""

    def test_inscripcion_rapida_y_crear_inscripcion_views(self):
        url_rapida = reverse('eventos:inscribir_en_evento', args=[self.evento_futuro.id])
        resp = self.client.post(
            url_rapida,
            {'participante': self.p1.id, 'numero_inscripcion': '', 'observaciones': 'Rápida'},
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, f'INS-{self.evento_futuro.id}-001')

        # Formulario general /inscripciones/crear/
        resp_get = self.client.get(reverse('eventos:crear_inscripcion'))
        self.assertEqual(resp_get.status_code, 200)

        resp_post = self.client.post(
            reverse('eventos:crear_inscripcion'),
            {
                'evento': self.evento_futuro.id,
                'participante': self.p2.id,
                'numero_inscripcion': 'WEB-002',
                'estado': EventoParticipante.ESTADO_PENDIENTE,
                'observaciones': 'Desde formulario',
            },
            follow=True,
        )
        self.assertEqual(resp_post.status_code, 200)
        self.assertContains(resp_post, 'WEB-002')
        self.assertContains(resp_post, 'Cupo lleno')

    def test_editar_cambiar_estado_y_eliminar_seguro_delete_view(self):
        insc = InscripcionService.crear(
            self.evento_futuro.id,
            self.p1.id,
            estado=EventoParticipante.ESTADO_PENDIENTE,
        )

        # Detalle y edición
        self.assertEqual(
            self.client.get(reverse('eventos:detalle_inscripcion', args=[insc.id])).status_code,
            200,
        )
        resp_edit = self.client.post(
            reverse('eventos:editar_inscripcion', args=[insc.id]),
            {
                'numero_inscripcion': 'EDIT-100',
                'estado': EventoParticipante.ESTADO_CONFIRMADA,
                'observaciones': 'Confirmada en web',
            },
            follow=True,
        )
        self.assertEqual(resp_edit.status_code, 200)
        self.assertContains(resp_edit, 'EDIT-100')

        # Cambio rápido de estado y protección contra open redirect
        resp_estado = self.client.post(
            reverse('eventos:cambiar_estado_inscripcion', args=[insc.id]),
            {'estado': EventoParticipante.ESTADO_CANCELADA, 'next': 'https://evil.example.com'},
        )
        self.assertRedirects(
            resp_estado,
            reverse('eventos:detalle_evento', args=[self.evento_futuro.id]),
        )
        self.assertEqual(
            InscripcionService.obtener_por_id(insc.id).estado,
            EventoParticipante.ESTADO_CANCELADA,
        )

        # Eliminar mediante InscripcionDeleteView.form_valid()
        resp_del = self.client.post(
            reverse('eventos:eliminar_inscripcion', args=[insc.id]),
            follow=True,
        )
        self.assertEqual(resp_del.status_code, 200)
        self.assertIsNone(InscripcionService.obtener_por_id(insc.id))

        # Verificar que DeleteView.form_valid() NO permite eliminar en evento pasado
        insc_pasada = EventoParticipante.objects.create(
            evento=self.evento_pasado,
            participante=self.p2,
            numero_inscripcion='PAST-1',
        )
        resp_del_pasado = self.client.post(
            reverse('eventos:eliminar_inscripcion', args=[insc_pasada.id]),
            follow=True,
        )
        self.assertEqual(resp_del_pasado.status_code, 200)
        self.assertIsNotNone(InscripcionService.obtener_por_id(insc_pasada.id))

    def test_desinscribir_rapido_desde_evento(self):
        InscripcionService.crear(self.evento_futuro.id, self.p1.id)
        resp = self.client.post(
            reverse('eventos:desinscribir_de_evento', args=[self.evento_futuro.id, self.p1.id]),
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(InscripcionService.contar_activas_por_evento(self.evento_futuro.id), 0)

    def test_lista_inscripciones_filtros_detalle_participante_y_home(self):
        InscripcionService.crear(
            self.evento_futuro.id,
            self.p1.id,
            numero_inscripcion='FILT-1',
            estado=EventoParticipante.ESTADO_CONFIRMADA,
        )
        InscripcionService.crear(
            self.evento_sin_limite.id,
            self.p2.id,
            numero_inscripcion='FILT-2',
            estado=EventoParticipante.ESTADO_PENDIENTE,
        )
        i_cancelada = InscripcionService.crear(
            self.evento_sin_limite.id,
            self.p3.id,
            numero_inscripcion='FILT-3',
        )
        InscripcionService.cambiar_estado(i_cancelada.id, EventoParticipante.ESTADO_CANCELADA)

        url_lista = reverse('eventos:lista_inscripciones')
        resp_filt = self.client.get(
            url_lista,
            {'evento': self.evento_futuro.id, 'estado': EventoParticipante.ESTADO_CONFIRMADA},
        )
        self.assertEqual(resp_filt.status_code, 200)
        self.assertContains(resp_filt, 'FILT-1')
        self.assertNotContains(resp_filt, 'FILT-2')

        # Detalle de participante muestra número y estado
        resp_part = self.client.get(reverse('eventos:detalle_participante', args=[self.p1.id]))
        self.assertEqual(resp_part.status_code, 200)
        self.assertContains(resp_part, 'FILT-1')
        self.assertContains(resp_part, 'Confirmada')

        # Home muestra total_inscripciones_activas = 2 (excluye CANCELADA) y link en navbar
        resp_home = self.client.get(reverse('eventos:home'))
        self.assertEqual(resp_home.status_code, 200)
        self.assertEqual(resp_home.context['total_inscripciones_activas'], 2)
        self.assertContains(resp_home, url_lista)

    def test_evento_cupo_maximo_en_vistas(self):
        # Intentar actualizar evento futuro reduciendo cupo por debajo de activos
        InscripcionService.crear(self.evento_futuro.id, self.p1.id)
        InscripcionService.crear(self.evento_futuro.id, self.p2.id)
        resp = self.client.post(
            reverse('eventos:editar_evento', args=[self.evento_futuro.id]),
            {
                'nombre': self.evento_futuro.nombre,
                'deporte': self.deporte.id,
                'fecha': self.fecha_futura.strftime('%Y-%m-%dT%H:%M'),
                'lugar': self.evento_futuro.lugar,
                'cupo_maximo': '1',
                'descripcion': '',
            },
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(EventoService.obtener_por_id(self.evento_futuro.id).cupo_maximo, 2)

        resp_lista = self.client.get(reverse('eventos:lista_eventos'))
        self.assertContains(resp_lista, '2 / 2')
        self.assertContains(resp_lista, 'Cupo lleno')


class RegresionEntidadesExistentesTest(BaseDatosTestMixin, TestCase):
    """Pruebas de regresión para Deportes, Participantes y Eventos (T034)."""

    def test_crud_basico_deporte_participante_y_evento(self):
        resp_dep = self.client.post(
            reverse('eventos:crear_deporte'),
            {'nombre': 'Natación', 'descripcion': 'Piscina 50m'},
            follow=True,
        )
        self.assertEqual(resp_dep.status_code, 200)
        self.assertContains(resp_dep, 'Natación')

        resp_part = self.client.post(
            reverse('eventos:crear_participante'),
            {'nombre': 'Carlos', 'apellido': 'Mora', 'email': 'carlos@example.com', 'telefono': '098'},
            follow=True,
        )
        self.assertEqual(resp_part.status_code, 200)
        self.assertContains(resp_part, 'Carlos')

        resp_ev = self.client.post(
            reverse('eventos:crear_evento'),
            {
                'nombre': 'Copa Natación',
                'deporte': self.deporte.id,
                'fecha': (self.fecha_futura + timedelta(days=5)).strftime('%Y-%m-%dT%H:%M'),
                'lugar': 'Piscina Olímpica',
                'cupo_maximo': '10',
                'descripcion': 'Torneo',
            },
            follow=True,
        )
        self.assertEqual(resp_ev.status_code, 200)
        self.assertContains(resp_ev, 'Copa Natación')


class SedeRepositoryTest(BaseDatosTestMixin, TestCase):
    """Pruebas unitarias para SedeRepository y consultas de sede en EventoRepository."""

    def test_crud_filtros_y_conflicto_horario(self):
        s1 = SedeRepository.create(
            nombre='Estadio Olímpico',
            tipo=Sede.TIPO_ESTADIO,
            ciudad='Quito',
            direccion='Av. 6 de Diciembre',
            capacidad=100,
            disponible=True,
        )
        s2 = SedeRepository.create(
            nombre='Coliseo Rumiñahui',
            tipo=Sede.TIPO_COLISEO,
            ciudad='Quito',
            direccion='Ladrón de Guevara',
            capacidad=50,
            disponible=False,
        )

        self.assertEqual(SedeRepository.get_all().count(), 2)
        self.assertEqual(SedeRepository.count_disponibles(), 1)
        self.assertIsNotNone(SedeRepository.get_by_nombre_ci('estadio olímpico'))
        self.assertIsNone(SedeRepository.get_by_nombre_ci('estadio olímpico', exclude_id=s1.id))
        self.assertEqual(SedeRepository.get_filtradas(ciudad='qui', disponible=True).count(), 1)
        self.assertEqual(SedeRepository.get_filtradas(tipo=Sede.TIPO_COLISEO).count(), 1)

        ev = EventoRepository.create(
            nombre='Torneo en Sede',
            deporte_id=self.deporte.id,
            sede_id=s1.id,
            fecha=self.fecha_futura,
            lugar=s1.nombre,
            cupo_maximo=20,
        )
        self.assertEqual(EventoRepository.get_by_sede(s1.id).count(), 1)
        self.assertEqual(EventoRepository.get_futuros_by_sede(s1.id).count(), 1)
        self.assertTrue(EventoRepository.existe_conflicto_sede_fecha(s1.id, self.fecha_futura))
        self.assertFalse(
            EventoRepository.existe_conflicto_sede_fecha(s1.id, self.fecha_futura, exclude_id=ev.id)
        )
        self.assertEqual(SedeRepository.get_by_id(s1.id).total_eventos, 1)

        SedeRepository.update(s2, capacidad=80, disponible=True)
        self.assertEqual(SedeRepository.get_by_id(s2.id).capacidad, 80)
        self.assertTrue(SedeRepository.delete(s2.id))
        self.assertFalse(SedeRepository.delete(s2.id))


class SedeServiceTest(BaseDatosTestMixin, TestCase):
    """Pruebas unitarias de reglas de negocio para SedeService y EventoService."""

    def setUp(self):
        super().setUp()
        self.sede_activa = SedeService.crear(
            nombre='Estadio Central',
            tipo=Sede.TIPO_ESTADIO,
            ciudad='Quito',
            direccion='Av. Amazonas 100',
            capacidad=100,
            disponible=True,
        )
        self.sede_inactiva = SedeService.crear(
            nombre='Piscina Mantenimiento',
            tipo=Sede.TIPO_PISCINA,
            ciudad='Guayaquil',
            direccion='Av. Kennedy 200',
            capacidad=40,
            disponible=False,
        )

    def test_crear_editar_eliminar_sede_y_validaciones(self):
        # Nombre duplicado case-insensitive
        with self.assertRaises(ValidationError):
            SedeService.crear(
                nombre='  estadio central  ',
                tipo=Sede.TIPO_ESTADIO,
                ciudad='Quito',
                direccion='Otra dirección',
            )
        # Campos obligatorios vacíos y capacidad <= 0
        with self.assertRaises(ValidationError):
            SedeService.crear('Sede Nueva', Sede.TIPO_CANCHA, '   ', 'Dir')
        with self.assertRaises(ValidationError):
            SedeService.crear('Sede Nueva', Sede.TIPO_CANCHA, 'Cuenca', 'Dir', capacidad=0)

        # Sede sin eventos se puede eliminar; con eventos se bloquea
        temporal = SedeService.crear('Cancha Norte', Sede.TIPO_CANCHA, 'Cuenca', 'Calle 1')
        self.assertTrue(SedeService.eliminar(temporal.id))

        EventoService.crear(
            nombre='Evento Asociado',
            deporte_id=self.deporte.id,
            sede_id=self.sede_activa.id,
            fecha=self.fecha_futura,
            lugar='',
        )
        with self.assertRaises(ValidationError):
            SedeService.eliminar(self.sede_activa.id)

    def test_asociacion_evento_disponibilidad_aforo_y_autocompletar_lugar(self):
        # Asignar sede inactiva debe fallar
        with self.assertRaises(ValidationError):
            EventoService.crear(
                nombre='Evento Inválido',
                deporte_id=self.deporte.id,
                sede_id=self.sede_inactiva.id,
                fecha=self.fecha_futura,
                lugar='Guayaquil',
            )

        # Cupo mayor que capacidad de sede debe fallar
        with self.assertRaises(ValidationError):
            EventoService.crear(
                nombre='Evento Sobrecupo',
                deporte_id=self.deporte.id,
                sede_id=self.sede_activa.id,
                fecha=self.fecha_futura,
                lugar='',
                cupo_maximo=120,
            )

        # Creación válida con lugar vacío autocompleta con nombre de sede
        ev = EventoService.crear(
            nombre='Copa Quito',
            deporte_id=self.deporte.id,
            sede_id=self.sede_activa.id,
            fecha=self.fecha_futura,
            lugar='   ',
            cupo_maximo=80,
        )
        self.assertEqual(ev.lugar, 'Estadio Central')

        # Reducir capacidad de sede por debajo de cupo_maximo de evento futuro debe fallar
        with self.assertRaises(ValidationError):
            SedeService.actualizar(self.sede_activa.id, capacidad=50, actualizar_capacidad=True)

        # Inactivar sede existente permite editar otros campos del evento ya vinculado
        SedeService.actualizar(self.sede_activa.id, disponible=False)
        ev_actualizado = EventoService.actualizar(
            ev.id,
            descripcion='Descripción actualizada',
        )
        self.assertEqual(ev_actualizado.descripcion, 'Descripción actualizada')

        # Pero cambiar otro evento hacia la sede inactiva debe fallar
        with self.assertRaises(ValidationError):
            EventoService.actualizar(
                self.evento_sin_limite.id,
                sede_id=self.sede_activa.id,
                actualizar_sede=True,
            )

    def test_capacidad_sede_contra_inscritos_activos_sin_cupo(self):
        ev = EventoService.crear(
            nombre='Carrera Libre',
            deporte_id=self.deporte.id,
            sede_id=self.sede_activa.id,
            fecha=self.fecha_futura + timedelta(days=3),
            lugar='',
        )
        InscripcionService.crear(ev.id, self.p1.id)
        InscripcionService.crear(ev.id, self.p2.id)

        with self.assertRaises(ValidationError):
            SedeService.actualizar(self.sede_activa.id, capacidad=1, actualizar_capacidad=True)

    def test_conflicto_horario_misma_sede(self):
        otra_sede = SedeService.crear(
            nombre='Coliseo Sur',
            tipo=Sede.TIPO_COLISEO,
            ciudad='Quito',
            direccion='Av. Maldonado',
        )
        ev1 = EventoService.crear(
            nombre='Partido 1',
            deporte_id=self.deporte.id,
            sede_id=self.sede_activa.id,
            fecha=self.fecha_futura,
            lugar='',
        )
        # Misma sede y misma fecha/hora debe fallar
        with self.assertRaises(ValidationError):
            EventoService.crear(
                nombre='Partido 2',
                deporte_id=self.deporte.id,
                sede_id=self.sede_activa.id,
                fecha=self.fecha_futura,
                lugar='',
            )
        # Misma fecha/hora en otra sede sí es válida
        ev2 = EventoService.crear(
            nombre='Partido en Otra Sede',
            deporte_id=self.deporte.id,
            sede_id=otra_sede.id,
            fecha=self.fecha_futura,
            lugar='',
        )
        # Reprogramar ev2 hacia la misma sede y fecha de ev1 debe fallar
        with self.assertRaises(ValidationError):
            EventoService.actualizar(ev2.id, sede_id=self.sede_activa.id, actualizar_sede=True)

        # Editar el mismo ev1 manteniendo sede y fecha debe permitirse
        ev1_edit = EventoService.actualizar(ev1.id, nombre='Partido 1 Editado')
        self.assertEqual(ev1_edit.nombre, 'Partido 1 Editado')


class SedeViewsTest(BaseDatosTestMixin, TestCase):
    """Pruebas de integración HTTP para vistas y templates de Sedes."""

    def test_crud_filtros_sede_y_home(self):
        # Crear sede vía POST
        resp_create = self.client.post(
            reverse('eventos:crear_sede'),
            {
                'nombre': 'Estadio Modelo',
                'tipo': Sede.TIPO_ESTADIO,
                'ciudad': 'Guayaquil',
                'direccion': 'Av. Las Américas',
                'capacidad': '120',
                'disponible': 'on',
                'observaciones': 'Césped natural',
            },
            follow=True,
        )
        self.assertEqual(resp_create.status_code, 200)
        self.assertContains(resp_create, 'Estadio Modelo')
        sede = SedeRepository.get_by_nombre_ci('Estadio Modelo')
        self.assertIsNotNone(sede)

        # Crear segunda sede no disponible en Quito
        SedeService.crear('Pista Quito', Sede.TIPO_PISTA, 'Quito', 'Av. Shyris', disponible=False)

        # Filtros en lista_sedes
        resp_filt = self.client.get(
            reverse('eventos:lista_sedes'),
            {'ciudad': 'guaya', 'tipo': Sede.TIPO_ESTADIO, 'disponible': '1'},
        )
        self.assertEqual(resp_filt.status_code, 200)
        self.assertContains(resp_filt, 'Estadio Modelo')
        self.assertNotContains(resp_filt, 'Pista Quito')

        # Home muestra total_sedes_disponibles = 1 (excluye Pista Quito)
        resp_home = self.client.get(reverse('eventos:home'))
        self.assertEqual(resp_home.status_code, 200)
        self.assertEqual(resp_home.context['total_sedes_disponibles'], 1)
        self.assertContains(resp_home, reverse('eventos:lista_sedes'))

        # Editar sede
        resp_edit = self.client.post(
            reverse('eventos:editar_sede', args=[sede.id]),
            {
                'nombre': 'Estadio Modelo Renovado',
                'tipo': Sede.TIPO_ESTADIO,
                'ciudad': 'Guayaquil',
                'direccion': 'Av. Las Américas 200',
                'capacidad': '150',
                'disponible': 'on',
                'observaciones': '',
            },
            follow=True,
        )
        self.assertEqual(resp_edit.status_code, 200)
        self.assertContains(resp_edit, 'Estadio Modelo Renovado')

        # Asociar evento desde vista creando con lugar vacío
        resp_ev = self.client.post(
            reverse('eventos:crear_evento'),
            {
                'nombre': 'Clásico Guayaquil',
                'deporte': self.deporte.id,
                'sede': sede.id,
                'fecha': (self.fecha_futura + timedelta(days=4)).strftime('%Y-%m-%dT%H:%M'),
                'lugar': '',
                'cupo_maximo': '100',
                'descripcion': '',
            },
            follow=True,
        )
        self.assertEqual(resp_ev.status_code, 200)
        self.assertContains(resp_ev, 'Estadio Modelo Renovado')

        # Detalle de sede muestra el evento programado
        resp_det = self.client.get(reverse('eventos:detalle_sede', args=[sede.id]))
        self.assertEqual(resp_det.status_code, 200)
        self.assertContains(resp_det, 'Clásico Guayaquil')

        # SedeDeleteView.form_valid() bloquea eliminar sede con eventos asociados
        resp_del_block = self.client.post(
            reverse('eventos:eliminar_sede', args=[sede.id]),
            follow=True,
        )
        self.assertEqual(resp_del_block.status_code, 200)
        self.assertIsNotNone(SedeService.obtener_por_id(sede.id))

        # Eliminar sede sin eventos funciona correctamente
        sede_libre = SedeRepository.get_by_nombre_ci('Pista Quito')
        resp_del_ok = self.client.post(
            reverse('eventos:eliminar_sede', args=[sede_libre.id]),
            follow=True,
        )
        self.assertEqual(resp_del_ok.status_code, 200)
        self.assertIsNone(SedeService.obtener_por_id(sede_libre.id))


class CategoriaEventoRepositoryTest(BaseDatosTestMixin, TestCase):
    """Pruebas unitarias para CategoriaEventoRepository y soporte de categoría en InscripcionRepository."""

    def test_crud_filtros_sumas_y_propiedades(self):
        c1 = CategoriaEventoRepository.create(
            evento_id=self.evento_sin_limite.id,
            nombre='Sub-18 Masculino',
            genero=CategoriaEvento.GENERO_MASCULINO,
            edad_minima=15,
            edad_maxima=18,
            cupo_maximo=10,
        )
        c2 = CategoriaEventoRepository.create(
            evento_id=self.evento_sin_limite.id,
            nombre='Élite Libre',
            genero=CategoriaEvento.GENERO_MIXTO,
            edad_minima=19,
            cupo_maximo=5,
        )
        c3 = CategoriaEventoRepository.create(
            evento_id=self.evento_futuro.id,
            nombre='Juvenil Femenino',
            genero=CategoriaEvento.GENERO_FEMENINO,
            edad_maxima=17,
        )

        self.assertEqual(CategoriaEventoRepository.get_all().count(), 3)
        self.assertEqual(CategoriaEventoRepository.get_by_evento(self.evento_sin_limite.id).count(), 2)
        self.assertEqual(
            CategoriaEventoRepository.get_filtradas(
                evento_id=self.evento_sin_limite.id,
                genero=CategoriaEvento.GENERO_MASCULINO,
            ).count(),
            1,
        )
        self.assertIsNotNone(
            CategoriaEventoRepository.get_by_evento_y_nombre_ci(
                self.evento_sin_limite.id,
                'sub-18 masculino',
            )
        )
        self.assertIsNone(
            CategoriaEventoRepository.get_by_evento_y_nombre_ci(
                self.evento_sin_limite.id,
                'sub-18 masculino',
                exclude_id=c1.id,
            )
        )
        self.assertEqual(CategoriaEventoRepository.sum_cupos_por_evento(self.evento_sin_limite.id), 15)
        self.assertEqual(
            CategoriaEventoRepository.sum_cupos_por_evento(
                self.evento_sin_limite.id,
                exclude_id=c1.id,
            ),
            5,
        )

        # Propiedades derivadas de rango etario e inscritos activos
        self.assertEqual(c1.rango_edad_display, '15 - 18 años')
        self.assertEqual(c2.rango_edad_display, 'Desde 19 años')
        self.assertEqual(c3.rango_edad_display, 'Hasta 17 años')
        c_libre = CategoriaEventoRepository.create(
            evento_id=self.evento_futuro.id,
            nombre='Abierta',
        )
        self.assertEqual(c_libre.rango_edad_display, 'Libre')

        insc1 = InscripcionRepository.create(
            evento_id=self.evento_sin_limite.id,
            participante_id=self.p1.id,
            categoria_id=c1.id,
            estado=EventoParticipante.ESTADO_CONFIRMADA,
        )
        InscripcionRepository.create(
            evento_id=self.evento_sin_limite.id,
            participante_id=self.p2.id,
            categoria_id=c1.id,
            estado=EventoParticipante.ESTADO_CANCELADA,
        )
        self.assertEqual(InscripcionRepository.get_by_categoria(c1.id).count(), 2)
        self.assertEqual(InscripcionRepository.count_activas_por_categoria(c1.id), 1)
        self.assertEqual(
            InscripcionRepository.count_activas_por_categoria(c1.id, exclude_id=insc1.id),
            0,
        )
        c1_refrescada = CategoriaEventoRepository.get_by_id(c1.id)
        self.assertEqual(c1_refrescada.inscritos_activos, 1)
        self.assertEqual(c1_refrescada.cupos_disponibles, 9)
        self.assertFalse(c1_refrescada.esta_llena)

        CategoriaEventoRepository.update(c2, cupo_maximo=8, actualizar_cupo=True)
        self.assertEqual(CategoriaEventoRepository.get_by_id(c2.id).cupo_maximo, 8)
        self.assertTrue(CategoriaEventoRepository.delete(c_libre.id))
        self.assertFalse(CategoriaEventoRepository.delete(c_libre.id))


class CategoriaEventoServiceTest(BaseDatosTestMixin, TestCase):
    """Pruebas unitarias de reglas de negocio para CategoriaEventoService, EventoService e InscripcionService."""

    def test_validaciones_creacion_edicion_y_eventos_pasados(self):
        cat = CategoriaEventoService.crear(
            evento_id=self.evento_sin_limite.id,
            nombre='  Sub-20  ',
            genero=CategoriaEvento.GENERO_MIXTO,
            edad_minima=16,
            edad_maxima=20,
            cupo_maximo=5,
            descripcion='  Categoría juvenil  ',
        )
        self.assertEqual(cat.nombre, 'Sub-20')

        # Nombre duplicado case-insensitive dentro del mismo evento falla
        with self.assertRaises(ValidationError):
            CategoriaEventoService.crear(
                evento_id=self.evento_sin_limite.id,
                nombre='sub-20',
            )

        # Mismo nombre en otro evento sí está permitido
        cat_otro = CategoriaEventoService.crear(
            evento_id=self.evento_futuro.id,
            nombre='sub-20',
            cupo_maximo=2,
        )
        self.assertEqual(cat_otro.evento_id, self.evento_futuro.id)

        # Edad máxima menor que edad mínima falla; edades <= 0 o género inválido fallan
        with self.assertRaises(ValidationError):
            CategoriaEventoService.crear(
                evento_id=self.evento_sin_limite.id,
                nombre='Inválida Edad',
                edad_minima=20,
                edad_maxima=15,
            )
        with self.assertRaises(ValidationError):
            CategoriaEventoService.crear(
                evento_id=self.evento_sin_limite.id,
                nombre='Inválida Cero',
                edad_minima=0,
            )
        with self.assertRaises(ValidationError):
            CategoriaEventoService.crear(
                evento_id=self.evento_sin_limite.id,
                nombre='Inválido Género',
                genero='OTRO',
            )

        # Bloqueo total sobre eventos pasados
        with self.assertRaises(ValidationError):
            CategoriaEventoService.crear(
                evento_id=self.evento_pasado.id,
                nombre='Categoría Pasada',
            )
        cat_pasada = CategoriaEventoRepository.create(
            evento_id=self.evento_pasado.id,
            nombre='Histórica',
        )
        with self.assertRaises(ValidationError):
            CategoriaEventoService.actualizar(cat_pasada.id, nombre='Editada')
        with self.assertRaises(ValidationError):
            CategoriaEventoService.eliminar(cat_pasada.id)

    def test_coherencia_cupos_inscripciones_y_eliminacion(self):
        # self.evento_futuro tiene cupo_maximo = 2
        c1 = CategoriaEventoService.crear(
            evento_id=self.evento_futuro.id,
            nombre='Grupo A',
            cupo_maximo=1,
        )
        c2 = CategoriaEventoService.crear(
            evento_id=self.evento_futuro.id,
            nombre='Grupo B',
            cupo_maximo=1,
        )
        # Crear otra categoría que exceda suma vs cupo_maximo del evento falla
        with self.assertRaises(ValidationError):
            CategoriaEventoService.crear(
                evento_id=self.evento_futuro.id,
                nombre='Grupo C',
                cupo_maximo=1,
            )
        # Reducir cupo del evento por debajo de la suma de categorías falla
        with self.assertRaises(ValidationError):
            EventoService.actualizar(self.evento_futuro.id, cupo_maximo=1, actualizar_cupo=True)

        # Inscribir con categoría de otro evento falla
        cat_otro_ev = CategoriaEventoService.crear(
            evento_id=self.evento_sin_limite.id,
            nombre='Categoría Externa',
            cupo_maximo=5,
        )
        with self.assertRaises(ValidationError):
            InscripcionService.crear(
                evento_id=self.evento_futuro.id,
                participante_id=self.p1.id,
                categoria_id=cat_otro_ev.id,
            )

        # Inscribir en Grupo A llena su cupo (=1)
        insc1 = InscripcionService.crear(
            evento_id=self.evento_futuro.id,
            participante_id=self.p1.id,
            categoria_id=c1.id,
        )
        with self.assertRaises(ValidationError):
            InscripcionService.crear(
                evento_id=self.evento_futuro.id,
                participante_id=self.p2.id,
                categoria_id=c1.id,
            )

        # No se puede eliminar c1 con inscripciones ni reducir su cupo por debajo de 1
        with self.assertRaises(ValidationError):
            CategoriaEventoService.eliminar(c1.id)

        # Cancelar insc1 libera cupo en c1; cambiar c2 a cupo 2 supera cupo del evento
        InscripcionService.cambiar_estado(insc1.id, EventoParticipante.ESTADO_CANCELADA)
        with self.assertRaises(ValidationError):
            CategoriaEventoService.actualizar(c2.id, cupo_maximo=2, actualizar_cupo=True)

        # Nueva inscripción en c1 tras cancelación funciona; p3 se inscribe en c2
        insc2 = InscripcionService.crear(
            evento_id=self.evento_futuro.id,
            participante_id=self.p2.id,
            categoria_id=c1.id,
        )
        # Intentar cambiar insc2 a una categoría llena falla
        InscripcionService.crear(
            evento_id=self.evento_futuro.id,
            participante_id=self.p3.id,
            categoria_id=c2.id,
        )
        with self.assertRaises(ValidationError):
            InscripcionService.actualizar(
                insc2.id,
                categoria_id=c2.id,
                actualizar_categoria=True,
            )

        # Categoría sin inscripciones sí se puede eliminar
        c_vacia = CategoriaEventoService.crear(
            evento_id=self.evento_sin_limite.id,
            nombre='Libre Sin Uso',
        )
        self.assertTrue(CategoriaEventoService.eliminar(c_vacia.id))


class CategoriaEventoViewsTest(BaseDatosTestMixin, TestCase):
    """Pruebas de integración HTTP (vistas + templates + rutas) para Categorías por Evento."""

    def test_flujo_completo_categorias_e_inscripcion_por_vistas(self):
        # Crear categoría con preselección de evento (?evento=)
        url_crear = f"{reverse('eventos:crear_categoria')}?evento={self.evento_sin_limite.id}"
        resp_get = self.client.get(url_crear)
        self.assertEqual(resp_get.status_code, 200)
        self.assertEqual(resp_get.context['form'].initial.get('evento'), self.evento_sin_limite.id)

        # Enviar rango de edades inválido debe re-renderizar con error sin crear
        resp_bad = self.client.post(
            reverse('eventos:crear_categoria'),
            {
                'evento': self.evento_sin_limite.id,
                'nombre': 'Inválida',
                'genero': CategoriaEvento.GENERO_MIXTO,
                'edad_minima': '25',
                'edad_maxima': '18',
                'cupo_maximo': '10',
                'descripcion': '',
            },
        )
        self.assertEqual(resp_bad.status_code, 200)
        self.assertIsNone(
            CategoriaEventoRepository.get_by_evento_y_nombre_ci(self.evento_sin_limite.id, 'Inválida')
        )

        # Crear categoría válida
        resp_post = self.client.post(
            reverse('eventos:crear_categoria'),
            {
                'evento': self.evento_sin_limite.id,
                'nombre': 'Senior Mixto',
                'genero': CategoriaEvento.GENERO_MIXTO,
                'edad_minima': '18',
                'edad_maxima': '35',
                'cupo_maximo': '4',
                'descripcion': 'Categoría principal',
            },
            follow=True,
        )
        self.assertEqual(resp_post.status_code, 200)
        self.assertContains(resp_post, 'Senior Mixto')

        categoria = CategoriaEventoRepository.get_by_evento_y_nombre_ci(
            self.evento_sin_limite.id,
            'Senior Mixto',
        )
        self.assertIsNotNone(categoria)

        # Listado y filtros GET
        resp_lista = self.client.get(
            f"{reverse('eventos:lista_categorias')}?evento={self.evento_sin_limite.id}&genero=MIXTO"
        )
        self.assertEqual(resp_lista.status_code, 200)
        self.assertContains(resp_lista, 'Senior Mixto')

        # Editar categoría
        resp_edit = self.client.post(
            reverse('eventos:editar_categoria', args=[categoria.id]),
            {
                'evento': self.evento_sin_limite.id,
                'nombre': 'Senior Mixto Pro',
                'genero': CategoriaEvento.GENERO_MIXTO,
                'edad_minima': '20',
                'edad_maxima': '40',
                'cupo_maximo': '6',
                'descripcion': 'Actualizada',
            },
            follow=True,
        )
        self.assertEqual(resp_edit.status_code, 200)
        self.assertContains(resp_edit, 'Senior Mixto Pro')

        # Inscripción rápida desde detalle del evento seleccionando categoría
        resp_rapida = self.client.post(
            reverse('eventos:inscribir_en_evento', args=[self.evento_sin_limite.id]),
            {
                'participante': self.p1.id,
                'categoria': categoria.id,
                'numero_inscripcion': 'CAT-001',
                'observaciones': 'Por vista rápida',
            },
            follow=True,
        )
        self.assertEqual(resp_rapida.status_code, 200)
        self.assertContains(resp_rapida, 'Senior Mixto Pro')

        # Detalle de categoría, listado/detalle de inscripciones y participante muestran categoría
        resp_det_cat = self.client.get(reverse('eventos:detalle_categoria', args=[categoria.id]))
        self.assertEqual(resp_det_cat.status_code, 200)
        self.assertContains(resp_det_cat, self.p1.nombre_completo)

        inscripcion = InscripcionRepository.get_by_evento_y_participante(
            self.evento_sin_limite.id,
            self.p1.id,
        )
        resp_det_insc = self.client.get(reverse('eventos:detalle_inscripcion', args=[inscripcion.id]))
        self.assertEqual(resp_det_insc.status_code, 200)
        self.assertContains(resp_det_insc, 'Senior Mixto Pro')

        resp_lista_insc = self.client.get(reverse('eventos:lista_inscripciones'))
        self.assertEqual(resp_lista_insc.status_code, 200)
        self.assertContains(resp_lista_insc, 'Senior Mixto Pro')

        resp_det_part = self.client.get(reverse('eventos:detalle_participante', args=[self.p1.id]))
        self.assertEqual(resp_det_part.status_code, 200)
        self.assertContains(resp_det_part, 'Senior Mixto Pro')

        # CategoriaEventoDeleteView.form_valid() bloquea si hay inscripciones
        resp_del_block = self.client.post(
            reverse('eventos:eliminar_categoria', args=[categoria.id]),
            follow=True,
        )
        self.assertEqual(resp_del_block.status_code, 200)
        self.assertIsNotNone(CategoriaEventoService.obtener_por_id(categoria.id))

        # Crear categoría sin inscripciones y eliminarla correctamente
        cat_libre = CategoriaEventoService.crear(
            evento_id=self.evento_sin_limite.id,
            nombre='Temporal Eliminable',
        )
        resp_del_ok = self.client.post(
            reverse('eventos:eliminar_categoria', args=[cat_libre.id]),
            follow=True,
        )
        self.assertEqual(resp_del_ok.status_code, 200)
        self.assertIsNone(CategoriaEventoService.obtener_por_id(cat_libre.id))


class EquipoRepositoryTest(BaseDatosTestMixin, TestCase):
    """Pruebas unitarias para EquipoRepository y extensiones en Participante/InscripcionRepository."""

    def test_crud_filtros_conteos_y_propiedades(self):
        deporte_otro = DeporteService.crear(nombre='Ciclismo', descripcion='Ruta')
        e1 = EquipoRepository.create(
            nombre='Club Los Cóndores',
            sigla='LDC',
            deporte_id=self.deporte.id,
            ciudad='Quito',
            entrenador='Carlos Ruiz',
            activo=True,
        )
        e2 = EquipoRepository.create(
            nombre='Team Costa',
            deporte_id=deporte_otro.id,
            ciudad='Guayaquil',
            activo=False,
        )

        self.assertIsInstance(e1, Equipo)
        self.assertEqual(EquipoRepository.get_all().count(), 2)
        self.assertEqual(EquipoRepository.get_activos().count(), 1)
        self.assertEqual(EquipoRepository.get_activos_por_deporte(self.deporte.id).count(), 1)
        self.assertEqual(EquipoRepository.get_by_deporte(deporte_otro.id).count(), 1)
        self.assertEqual(EquipoRepository.count_activos(), 1)
        self.assertIsNotNone(EquipoRepository.get_by_nombre_ci('club los cóndores'))
        self.assertIsNone(EquipoRepository.get_by_nombre_ci('club los cóndores', exclude_id=e1.id))
        self.assertEqual(
            EquipoRepository.get_filtrados(deporte_id=self.deporte.id, ciudad='qui', activo=True).count(),
            1,
        )

        ParticipanteRepository.update(self.p1, equipo_id=e1.id, actualizar_equipo=True)
        InscripcionRepository.create(
            evento_id=self.evento_sin_limite.id,
            participante_id=self.p1.id,
            equipo_id=e1.id,
        )

        self.assertEqual(ParticipanteRepository.get_by_equipo(e1.id).count(), 1)
        self.assertEqual(InscripcionRepository.get_by_equipo(e1.id).count(), 1)
        e1_ref = EquipoRepository.get_by_id(e1.id)
        self.assertEqual(e1_ref.total_miembros, 1)
        self.assertEqual(e1_ref.total_inscripciones, 1)

        EquipoRepository.update(e2, activo=True, sigla='TCO', actualizar_sigla=True)
        self.assertEqual(EquipoRepository.get_by_id(e2.id).sigla, 'TCO')
        self.assertTrue(EquipoRepository.delete(e2.id))
        self.assertFalse(EquipoRepository.delete(e2.id))


class EquipoServiceTest(BaseDatosTestMixin, TestCase):
    """Pruebas unitarias de reglas de negocio para Equipo, Deporte, Participante e InscripcionService."""

    def setUp(self):
        super().setUp()
        self.deporte_futbol = DeporteService.crear(nombre='Fútbol', descripcion='Balompié')
        self.equipo_activo = EquipoService.crear(
            nombre='  Club Cóndores  ',
            deporte_id=self.deporte.id,
            ciudad='  Quito  ',
            sigla='  ldc ',
            entrenador='Profe Pérez',
            activo=True,
        )
        self.equipo_inactivo = EquipoService.crear(
            nombre='Club Inactivo',
            deporte_id=self.deporte.id,
            ciudad='Cuenca',
            activo=False,
        )
        self.equipo_futbol = EquipoService.crear(
            nombre='Atlético Quito',
            deporte_id=self.deporte_futbol.id,
            ciudad='Quito',
            sigla='AQ',
            activo=True,
        )

    def test_creacion_unicidad_cambio_deporte_y_proteccion_borrado(self):
        self.assertEqual(self.equipo_activo.nombre, 'Club Cóndores')
        self.assertEqual(self.equipo_activo.sigla, 'LDC')

        # Nombre duplicado insensible a mayúsculas falla
        with self.assertRaises(ValidationError):
            EquipoService.crear(
                nombre='club cóndores',
                deporte_id=self.deporte.id,
                ciudad='Quito',
            )
        # Ciudad vacía falla
        with self.assertRaises(ValidationError):
            EquipoService.crear(
                nombre='Nuevo Club',
                deporte_id=self.deporte.id,
                ciudad='   ',
            )

        # DeporteService.eliminar bloquea si tiene equipos asociados
        with self.assertRaises(ValidationError):
            DeporteService.eliminar(self.deporte_futbol.id)

        # Inscribir con equipo_activo en evento de Atletismo impide luego cambiar deporte a Fútbol
        InscripcionService.crear(
            evento_id=self.evento_sin_limite.id,
            participante_id=self.p1.id,
            equipo_id=self.equipo_activo.id,
        )
        with self.assertRaises(ValidationError):
            EquipoService.actualizar(
                self.equipo_activo.id,
                deporte_id=self.deporte_futbol.id,
            )

        # Equipo con inscripciones no puede eliminarse
        with self.assertRaises(ValidationError):
            EquipoService.eliminar(self.equipo_activo.id)

        # Equipo sin miembros ni inscripciones sí se puede eliminar
        self.assertTrue(EquipoService.eliminar(self.equipo_inactivo.id))

    def test_afiliacion_participantes_y_representacion_en_inscripciones(self):
        # Afiliar a equipo inactivo falla
        with self.assertRaises(ValidationError):
            ParticipanteService.crear(
                'Mario',
                'Salas',
                'mario@example.com',
                equipo_id=self.equipo_inactivo.id,
            )
        with self.assertRaises(ValidationError):
            EquipoService.agregar_miembro(self.equipo_inactivo.id, self.p1.id)

        # Agregar miembro a equipo activo y bloquear duplicado/conflicto con otro equipo
        EquipoService.agregar_miembro(self.equipo_activo.id, self.p1.id)
        with self.assertRaises(ValidationError):
            EquipoService.agregar_miembro(self.equipo_activo.id, self.p1.id)
        with self.assertRaises(ValidationError):
            EquipoService.agregar_miembro(self.equipo_futbol.id, self.p1.id)

        # Si equipo pasa a inactivo, participante puede editar teléfono conservando su equipo
        EquipoService.actualizar(self.equipo_activo.id, activo=False)
        p1_editado = ParticipanteService.actualizar(
            self.p1.id,
            telefono='0987654321',
            equipo_id=self.equipo_activo.id,
            actualizar_equipo=True,
        )
        self.assertEqual(p1_editado.equipo_id, self.equipo_activo.id)

        # Remover miembro lo desvincula sin borrar participante y permite eliminar equipo si no tiene inscripciones
        EquipoService.remover_miembro(self.equipo_activo.id, self.p1.id)
        self.assertIsNone(ParticipanteService.obtener_por_id(self.p1.id).equipo_id)

        # Reactivamos equipo_activo para probar inscripciones
        EquipoService.actualizar(self.equipo_activo.id, activo=True)

        # Inscripción con equipo de otro deporte o equipo inactivo falla
        with self.assertRaises(ValidationError):
            InscripcionService.crear(
                evento_id=self.evento_sin_limite.id,
                participante_id=self.p1.id,
                equipo_id=self.equipo_futbol.id,
            )
        with self.assertRaises(ValidationError):
            InscripcionService.crear(
                evento_id=self.evento_sin_limite.id,
                participante_id=self.p1.id,
                equipo_id=self.equipo_inactivo.id,
            )

        # Inscripción válida con equipo del mismo deporte y activo
        insc = InscripcionService.crear(
            evento_id=self.evento_sin_limite.id,
            participante_id=self.p1.id,
            equipo_id=self.equipo_activo.id,
        )
        self.assertEqual(insc.equipo_id, self.equipo_activo.id)

        # Si el equipo pasa a inactivo, editar observaciones de la inscripción conservando equipo está permitido
        EquipoService.actualizar(self.equipo_activo.id, activo=False)
        insc_act = InscripcionService.actualizar(
            insc.id,
            observaciones='Actualizada sin cambiar equipo',
            actualizar_observaciones=True,
            equipo_id=self.equipo_activo.id,
            actualizar_equipo=True,
        )
        self.assertEqual(insc_act.observaciones, 'Actualizada sin cambiar equipo')


class EquipoViewsTest(BaseDatosTestMixin, TestCase):
    """Pruebas de integración HTTP (vistas + templates + rutas) para Equipos / Clubes."""

    def test_flujo_completo_equipos_miembros_inscripcion_y_home(self):
        cat = CategoriaEventoService.crear(
            evento_id=self.evento_sin_limite.id,
            nombre='Abierta General',
        )

        # Crear equipo por vista
        resp_post = self.client.post(
            reverse('eventos:crear_equipo'),
            {
                'nombre': 'Club Campeones',
                'sigla': 'cc',
                'deporte': self.deporte.id,
                'ciudad': 'Guayaquil',
                'entrenador': 'Luis Mora',
                'activo': 'on',
                'descripcion': 'Club de atletismo',
            },
            follow=True,
        )
        self.assertEqual(resp_post.status_code, 200)
        self.assertContains(resp_post, 'Club Campeones')
        equipo = EquipoRepository.get_by_nombre_ci('Club Campeones')
        self.assertIsNotNone(equipo)
        self.assertEqual(equipo.sigla, 'CC')

        # Home muestra tarjeta Equipos Activos con conteo
        resp_home = self.client.get(reverse('eventos:home'))
        self.assertEqual(resp_home.status_code, 200)
        self.assertContains(resp_home, 'Equipos Activos')
        self.assertEqual(resp_home.context['total_equipos_activos'], 1)

        # Filtros GET en listado de equipos
        resp_list = self.client.get(
            f"{reverse('eventos:lista_equipos')}?deporte={self.deporte.id}&ciudad=guaya&activo=1"
        )
        self.assertEqual(resp_list.status_code, 200)
        self.assertContains(resp_list, 'Club Campeones')

        # Afiliar miembro rápido desde detalle de equipo y verificar detalle/lista participantes
        resp_add_m = self.client.post(
            reverse('eventos:agregar_miembro_equipo', args=[equipo.id]),
            {'participante': self.p1.id},
            follow=True,
        )
        self.assertEqual(resp_add_m.status_code, 200)
        self.assertContains(resp_add_m, self.p1.nombre_completo)

        resp_lista_part = self.client.get(reverse('eventos:lista_participantes'))
        self.assertEqual(resp_lista_part.status_code, 200)
        self.assertContains(resp_lista_part, 'Club Campeones')

        resp_det_part = self.client.get(reverse('eventos:detalle_participante', args=[self.p1.id]))
        self.assertEqual(resp_det_part.status_code, 200)
        self.assertContains(resp_det_part, 'Club Campeones')

        # Inscripción rápida desde detalle de evento asociando categoría y equipo
        resp_rapida = self.client.post(
            reverse('eventos:inscribir_en_evento', args=[self.evento_sin_limite.id]),
            {
                'participante': self.p1.id,
                'categoria': cat.id,
                'equipo': equipo.id,
                'numero_inscripcion': 'EQ-001',
                'observaciones': 'Representando al club',
            },
            follow=True,
        )
        self.assertEqual(resp_rapida.status_code, 200)
        self.assertContains(resp_rapida, 'Club Campeones')

        inscripcion = InscripcionRepository.get_by_evento_y_participante(
            self.evento_sin_limite.id,
            self.p1.id,
        )
        self.assertEqual(inscripcion.equipo_id, equipo.id)

        # Visibilidad en detalle_categoria, lista_inscripciones y detalle_inscripcion
        for url in [
            reverse('eventos:detalle_categoria', args=[cat.id]),
            reverse('eventos:lista_inscripciones'),
            reverse('eventos:detalle_inscripcion', args=[inscripcion.id]),
        ]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, 'Club Campeones')

        # EquipoDeleteView.form_valid() bloquea si hay miembros o inscripciones
        resp_del_block = self.client.post(
            reverse('eventos:eliminar_equipo', args=[equipo.id]),
            follow=True,
        )
        self.assertEqual(resp_del_block.status_code, 200)
        self.assertIsNotNone(EquipoService.obtener_por_id(equipo.id))

        # Remover miembro por vista funciona
        resp_rem = self.client.post(
            reverse('eventos:remover_miembro_equipo', args=[equipo.id, self.p1.id]),
            follow=True,
        )
        self.assertEqual(resp_rem.status_code, 200)
        self.assertIsNone(ParticipanteService.obtener_por_id(self.p1.id).equipo_id)

        # Crear equipo libre y eliminarlo por vista funciona
        equipo_libre = EquipoService.crear('Club Eliminable', self.deporte.id, 'Loja')
        resp_del_ok = self.client.post(
            reverse('eventos:eliminar_equipo', args=[equipo_libre.id]),
            follow=True,
        )
        self.assertEqual(resp_del_ok.status_code, 200)
        self.assertIsNone(EquipoService.obtener_por_id(equipo_libre.id))


class ArbitroRepositoryTest(BaseDatosTestMixin, TestCase):
    """Pruebas unitarias para ArbitroRepository y AsignacionArbitroRepository."""

    def test_crud_filtros_propiedades_y_asignaciones(self):
        deporte_otro = DeporteService.crear(nombre='Natación', descripcion='Piscina')
        a1 = ArbitroRepository.create(
            nombre='Carlos',
            apellido='Mendoza',
            email='cmendoza@jueces.com',
            licencia='ARB-001',
            deporte_id=self.deporte.id,
            nivel=Arbitro.NIVEL_NACIONAL,
            disponible=True,
        )
        a2 = ArbitroRepository.create(
            nombre='Elena',
            apellido='Ríos',
            email='erios@jueces.com',
            licencia='ARB-002',
            deporte_id=deporte_otro.id,
            nivel=Arbitro.NIVEL_LOCAL,
            disponible=False,
        )

        self.assertIsInstance(a1, Arbitro)
        self.assertEqual(a1.nombre_completo, 'Carlos Mendoza')
        self.assertEqual(ArbitroRepository.get_all().count(), 2)
        self.assertEqual(ArbitroRepository.get_disponibles().count(), 1)
        self.assertEqual(ArbitroRepository.get_disponibles_por_deporte(self.deporte.id).count(), 1)
        self.assertEqual(ArbitroRepository.get_by_deporte(deporte_otro.id).count(), 1)
        self.assertEqual(ArbitroRepository.count_disponibles(), 1)
        self.assertIsNotNone(ArbitroRepository.get_by_email_ci('CMENDOZA@jueces.com'))
        self.assertIsNone(ArbitroRepository.get_by_email_ci('cmendoza@jueces.com', exclude_id=a1.id))
        self.assertIsNotNone(ArbitroRepository.get_by_licencia_ci('arb-001'))
        self.assertIsNone(ArbitroRepository.get_by_licencia_ci('arb-001', exclude_id=a1.id))
        self.assertEqual(
            ArbitroRepository.get_filtrados(
                deporte_id=self.deporte.id,
                nivel=Arbitro.NIVEL_NACIONAL,
                disponible=True,
            ).count(),
            1,
        )

        asig = AsignacionArbitroRepository.create(
            evento_id=self.evento_futuro.id,
            arbitro_id=a1.id,
            rol=EventoArbitro.ROL_PRINCIPAL,
            observaciones='Pista central',
        )
        self.assertEqual(AsignacionArbitroRepository.get_by_evento(self.evento_futuro.id).count(), 1)
        self.assertEqual(AsignacionArbitroRepository.get_by_arbitro(a1.id).count(), 1)
        self.assertIsNotNone(
            AsignacionArbitroRepository.get_by_evento_y_arbitro(self.evento_futuro.id, a1.id)
        )
        self.assertTrue(AsignacionArbitroRepository.existe_principal_en_evento(self.evento_futuro.id))
        self.assertFalse(
            AsignacionArbitroRepository.existe_conflicto_horario(
                a1.id, self.fecha_futura, exclude_evento_id=self.evento_futuro.id
            )
        )
        self.assertTrue(AsignacionArbitroRepository.existe_conflicto_horario(a1.id, self.fecha_futura))
        self.assertEqual(ArbitroRepository.get_by_id(a1.id).total_asignaciones, 1)

        ArbitroRepository.update(a2, disponible=True, licencia='ARB-002-X')
        self.assertTrue(ArbitroRepository.get_by_id(a2.id).disponible)
        self.assertTrue(AsignacionArbitroRepository.delete(asig.id))
        self.assertTrue(ArbitroRepository.delete(a2.id))
        self.assertFalse(ArbitroRepository.delete(a2.id))


class ArbitroServiceTest(BaseDatosTestMixin, TestCase):
    """Pruebas unitarias de reglas de negocio para ArbitroService, AsignacionArbitroService y DeporteService."""

    def setUp(self):
        super().setUp()
        self.deporte_tenis = DeporteService.crear(nombre='Tenis', descripcion='Raqueta')
        self.arb1 = ArbitroService.crear(
            nombre='  Carlos  ',
            apellido='  Mendoza  ',
            email='  CARLOS@Liga.com ',
            licencia='  arb-2026-01 ',
            deporte_id=self.deporte.id,
            nivel=Arbitro.NIVEL_NACIONAL,
            disponible=True,
        )
        self.arb2 = ArbitroService.crear(
            nombre='Lucía',
            apellido='Castro',
            email='lucia@liga.com',
            licencia='ARB-2026-02',
            deporte_id=self.deporte.id,
            nivel=Arbitro.NIVEL_REGIONAL,
            disponible=True,
        )
        self.arb_inactivo = ArbitroService.crear(
            nombre='Pedro',
            apellido='Sánchez',
            email='pedro@liga.com',
            licencia='ARB-2026-03',
            deporte_id=self.deporte.id,
            disponible=False,
        )
        self.arb_tenis = ArbitroService.crear(
            nombre='Sofía',
            apellido='León',
            email='sofia.tenis@liga.com',
            licencia='TEN-2026-01',
            deporte_id=self.deporte_tenis.id,
            disponible=True,
        )

    def test_validaciones_creacion_edicion_y_proteccion_referencial(self):
        self.assertEqual(self.arb1.email, 'carlos@liga.com')
        self.assertEqual(self.arb1.licencia, 'ARB-2026-01')

        # Email o licencia duplicados case-insensitive fallan
        with self.assertRaises(ValidationError):
            ArbitroService.crear('Otro', 'Juez', 'Carlos@liga.com', 'ARB-999', self.deporte.id)
        with self.assertRaises(ValidationError):
            ArbitroService.crear('Otro', 'Juez', 'otro@liga.com', 'arb-2026-01', self.deporte.id)

        # DeporteService.eliminar bloquea si tiene árbitros asociados
        with self.assertRaises(ValidationError):
            DeporteService.eliminar(self.deporte_tenis.id)

        # Asignar arb1 a evento futuro bloquea cambio de deporte y eliminación del árbitro
        asig = AsignacionArbitroService.asignar(
            self.evento_futuro.id,
            self.arb1.id,
            rol=EventoArbitro.ROL_PRINCIPAL,
        )
        with self.assertRaises(ValidationError):
            ArbitroService.actualizar(self.arb1.id, deporte_id=self.deporte_tenis.id)
        with self.assertRaises(ValidationError):
            ArbitroService.eliminar(self.arb1.id)

        # Tras remover la asignación, el árbitro sí puede eliminarse
        self.assertTrue(AsignacionArbitroService.remover(self.evento_futuro.id, asig.id))
        self.assertTrue(ArbitroService.eliminar(self.arb_inactivo.id))

    def test_reglas_asignacion_y_conflictos_en_eventos(self):
        # Bloqueo en evento pasado (asignar y remover)
        with self.assertRaises(ValidationError):
            AsignacionArbitroService.asignar(self.evento_pasado.id, self.arb1.id)
        asig_pasada = AsignacionArbitroRepository.create(
            self.evento_pasado.id,
            self.arb2.id,
            rol=EventoArbitro.ROL_ASISTENTE,
        )
        with self.assertRaises(ValidationError):
            AsignacionArbitroService.remover(self.evento_pasado.id, asig_pasada.id)
        AsignacionArbitroRepository.delete(asig_pasada.id)

        # Árbitro no disponible o de otro deporte falla
        with self.assertRaises(ValidationError):
            AsignacionArbitroService.asignar(self.evento_futuro.id, self.arb_inactivo.id)
        with self.assertRaises(ValidationError):
            AsignacionArbitroService.asignar(self.evento_futuro.id, self.arb_tenis.id)

        # Asignación válida como Árbitro Principal
        AsignacionArbitroService.asignar(
            self.evento_futuro.id,
            self.arb1.id,
            rol=EventoArbitro.ROL_PRINCIPAL,
        )

        # Duplicar al mismo árbitro o asignar un segundo Árbitro Principal falla
        with self.assertRaises(ValidationError):
            AsignacionArbitroService.asignar(
                self.evento_futuro.id,
                self.arb1.id,
                rol=EventoArbitro.ROL_ASISTENTE,
            )
        with self.assertRaises(ValidationError):
            AsignacionArbitroService.asignar(
                self.evento_futuro.id,
                self.arb2.id,
                rol=EventoArbitro.ROL_PRINCIPAL,
            )

        # Conflicto horario exacto con otro evento a la misma fecha y hora falla
        evento_misma_hora = EventoService.crear(
            nombre='Carrera Paralela',
            deporte_id=self.deporte.id,
            fecha=self.fecha_futura,
            lugar='Parque Sur',
        )
        with self.assertRaises(ValidationError):
            AsignacionArbitroService.asignar(
                evento_misma_hora.id,
                self.arb1.id,
                rol=EventoArbitro.ROL_ASISTENTE,
            )

        # Conflicto árbitro-participante activo por mismo email falla; si se cancela la inscripción sí deja
        arb_participante = ArbitroService.crear(
            nombre='Ana',
            apellido='Pérez',
            email=self.p1.email,
            licencia='ARB-ANA-01',
            deporte_id=self.deporte.id,
            disponible=True,
        )
        insc = InscripcionService.crear(self.evento_sin_limite.id, self.p1.id)
        with self.assertRaises(ValidationError):
            AsignacionArbitroService.asignar(
                self.evento_sin_limite.id,
                arb_participante.id,
                rol=EventoArbitro.ROL_JUEZ_LINEA,
            )
        InscripcionService.cambiar_estado(insc.id, EventoParticipante.ESTADO_CANCELADA)
        asig_ok = AsignacionArbitroService.asignar(
            self.evento_sin_limite.id,
            arb_participante.id,
            rol=EventoArbitro.ROL_JUEZ_LINEA,
        )
        self.assertEqual(asig_ok.rol, EventoArbitro.ROL_JUEZ_LINEA)


class ArbitroViewsTest(BaseDatosTestMixin, TestCase):
    """Pruebas de integración HTTP (vistas + templates + rutas) para Árbitros / Jueces."""

    def test_flujo_completo_arbitros_cuerpo_arbitral_y_home(self):
        # Crear árbitro desde vista
        resp_post = self.client.post(
            reverse('eventos:crear_arbitro'),
            {
                'nombre': 'Marco',
                'apellido': 'Vega',
                'email': 'marco.vega@liga.com',
                'telefono': '0998887776',
                'licencia': 'arb-view-01',
                'nivel': Arbitro.NIVEL_INTERNACIONAL,
                'deporte': self.deporte.id,
                'disponible': 'on',
                'observaciones': 'Certificado FIFA/IAAF',
            },
            follow=True,
        )
        self.assertEqual(resp_post.status_code, 200)
        self.assertContains(resp_post, 'Marco Vega')
        arbitro = ArbitroRepository.get_by_licencia_ci('ARB-VIEW-01')
        self.assertIsNotNone(arbitro)
        self.assertEqual(arbitro.licencia, 'ARB-VIEW-01')

        # Home muestra tarjeta Árbitros Disponibles con conteo
        resp_home = self.client.get(reverse('eventos:home'))
        self.assertEqual(resp_home.status_code, 200)
        self.assertContains(resp_home, 'Árbitros Disponibles')
        self.assertEqual(resp_home.context['total_arbitros_disponibles'], 1)

        # Listado filtrable GET
        resp_list = self.client.get(
            f"{reverse('eventos:lista_arbitros')}?deporte={self.deporte.id}&nivel=INTERNACIONAL&disponible=1"
        )
        self.assertEqual(resp_list.status_code, 200)
        self.assertContains(resp_list, 'Marco Vega')

        # Asignar árbitro como Árbitro Principal desde detalle_evento
        resp_asig = self.client.post(
            reverse('eventos:asignar_arbitro_evento', args=[self.evento_futuro.id]),
            {
                'arbitro': arbitro.id,
                'rol': EventoArbitro.ROL_PRINCIPAL,
                'observaciones': 'Zona meta',
            },
            follow=True,
        )
        self.assertEqual(resp_asig.status_code, 200)
        self.assertContains(resp_asig, 'Marco Vega')
        self.assertContains(resp_asig, 'Árbitro Principal')

        # Segundo Árbitro Principal en mismo evento se bloquea desde vista
        arb2 = ArbitroService.crear(
            'Laura', 'Paz', 'laura.paz@liga.com', 'ARB-VIEW-02', self.deporte.id
        )
        resp_dup = self.client.post(
            reverse('eventos:asignar_arbitro_evento', args=[self.evento_futuro.id]),
            {
                'arbitro': arb2.id,
                'rol': EventoArbitro.ROL_PRINCIPAL,
                'observaciones': '',
            },
            follow=True,
        )
        self.assertEqual(resp_dup.status_code, 200)
        self.assertIsNone(
            AsignacionArbitroRepository.get_by_evento_y_arbitro(self.evento_futuro.id, arb2.id)
        )

        # Detalle del árbitro muestra evento asignado
        resp_det = self.client.get(reverse('eventos:detalle_arbitro', args=[arbitro.id]))
        self.assertEqual(resp_det.status_code, 200)
        self.assertContains(resp_det, self.evento_futuro.nombre)

        # ArbitroDeleteView.form_valid() bloquea si tiene asignaciones
        resp_del_block = self.client.post(
            reverse('eventos:eliminar_arbitro', args=[arbitro.id]),
            follow=True,
        )
        self.assertEqual(resp_del_block.status_code, 200)
        self.assertIsNotNone(ArbitroService.obtener_por_id(arbitro.id))

        # Remover asignación desde vista permite luego eliminar el árbitro
        asig = AsignacionArbitroRepository.get_by_evento_y_arbitro(self.evento_futuro.id, arbitro.id)
        resp_rem = self.client.post(
            reverse('eventos:remover_arbitro_evento', args=[self.evento_futuro.id, asig.id]),
            follow=True,
        )
        self.assertEqual(resp_rem.status_code, 200)
        self.assertEqual(AsignacionArbitroRepository.get_by_evento(self.evento_futuro.id).count(), 0)

        resp_del_ok = self.client.post(
            reverse('eventos:eliminar_arbitro', args=[arbitro.id]),
            follow=True,
        )
        self.assertEqual(resp_del_ok.status_code, 200)
        self.assertIsNone(ArbitroService.obtener_por_id(arbitro.id))
