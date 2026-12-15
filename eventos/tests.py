from datetime import timedelta
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import Evento, EventoParticipante, Sede
from .repositories import InscripcionRepository, EventoRepository, SedeRepository
from .services import DeporteService, EventoService, ParticipanteService, InscripcionService, SedeService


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
