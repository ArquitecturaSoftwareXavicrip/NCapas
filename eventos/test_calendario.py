import datetime

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Encuentro
from .negocio.calendario import EncuentroNegocio
from .negocio.deportes import DeporteNegocio
from .negocio.errores import ReglaNegocioError
from .negocio.eventos import EventoNegocio


def fecha_en_dias(dias):
    return (timezone.localdate() + datetime.timedelta(days=dias))


def evento_en_dias(dias):
    return timezone.now() + datetime.timedelta(days=dias)


class CalendarioNegocioTests(TestCase):

    def setUp(self):
        self.deporte = DeporteNegocio.crear('Básquet')
        self.evento = EventoNegocio.crear('Torneo Nacional', self.deporte.pk, evento_en_dias(10), 'Coliseo')
        self.otro_evento = EventoNegocio.crear('Copa Amistosa', self.deporte.pk, evento_en_dias(12), 'Arena')

    def test_crea_y_limpia_datos_de_encuentro(self):
        encuentro = EncuentroNegocio.crear(
            self.evento.pk,
            fecha_en_dias(3),
            datetime.time(15, 30),
            '  Cancha Norte  ',
            '  Jornada inaugural  ',
        )
        self.assertEqual(encuentro.lugar, 'Cancha Norte')
        self.assertEqual(encuentro.descripcion, 'Jornada inaugural')
        self.assertEqual(encuentro.evento_id, self.evento.pk)

    def test_ordena_encuentros_por_fecha_y_hora(self):
        tarde = EncuentroNegocio.crear(self.evento.pk, fecha_en_dias(5), datetime.time(18, 0), 'Cancha A')
        primero = EncuentroNegocio.crear(self.evento.pk, fecha_en_dias(2), datetime.time(9, 0), 'Cancha A')
        segundo = EncuentroNegocio.crear(self.evento.pk, fecha_en_dias(2), datetime.time(14, 0), 'Cancha A')

        ordenados = list(EncuentroNegocio.obtener_todos())
        self.assertEqual([e.pk for e in ordenados], [primero.pk, segundo.pk, tarde.pk])

        por_evento = list(EncuentroNegocio.obtener_por_evento(self.evento.pk))
        self.assertEqual([e.pk for e in por_evento], [primero.pk, segundo.pk, tarde.pk])

    def test_no_crea_encuentro_en_el_pasado(self):
        with self.assertRaises(ReglaNegocioError):
            EncuentroNegocio.crear(self.evento.pk, fecha_en_dias(-1), datetime.time(10, 0), 'Estadio')

    def test_no_crea_encuentro_con_evento_inexistente(self):
        with self.assertRaises(ReglaNegocioError):
            EncuentroNegocio.crear(9999, fecha_en_dias(3), datetime.time(10, 0), 'Estadio')

    def test_no_crea_encuentro_sin_lugar(self):
        with self.assertRaises(ReglaNegocioError):
            EncuentroNegocio.crear(self.evento.pk, fecha_en_dias(3), datetime.time(10, 0), '   ')

    def test_no_permite_choque_de_horario_en_mismo_lugar(self):
        fecha = fecha_en_dias(4)
        hora = datetime.time(16, 0)
        EncuentroNegocio.crear(self.evento.pk, fecha, hora, 'Cancha Principal')

        with self.assertRaises(ReglaNegocioError):
            EncuentroNegocio.crear(self.otro_evento.pk, fecha, hora, 'cancha principal')

    def test_actualiza_y_elimina_encuentro(self):
        encuentro = EncuentroNegocio.crear(self.evento.pk, fecha_en_dias(3), datetime.time(11, 0), 'Cancha 1')
        actualizado = EncuentroNegocio.actualizar(
            encuentro.pk,
            fecha=fecha_en_dias(4),
            hora=datetime.time(12, 30),
            lugar='  Cancha 2 ',
        )
        self.assertEqual(actualizado.lugar, 'Cancha 2')
        self.assertEqual(actualizado.fecha, fecha_en_dias(4))
        self.assertEqual(actualizado.hora, datetime.time(12, 30))

        self.assertTrue(EncuentroNegocio.eliminar(encuentro.pk))
        self.assertIsNone(EncuentroNegocio.obtener_por_id(encuentro.pk))

    def test_no_reprograma_encuentro_al_pasado(self):
        encuentro = EncuentroNegocio.crear(self.evento.pk, fecha_en_dias(3), datetime.time(11, 0), 'Cancha 1')
        with self.assertRaises(ReglaNegocioError):
            EncuentroNegocio.actualizar(encuentro.pk, fecha=fecha_en_dias(-2))

    def test_error_al_actualizar_o_eliminar_inexistente(self):
        with self.assertRaises(ReglaNegocioError):
            EncuentroNegocio.actualizar(9999, lugar='Estadio')
        with self.assertRaises(ReglaNegocioError):
            EncuentroNegocio.eliminar(9999)


class CalendarioVistasTests(TestCase):

    def setUp(self):
        self.deporte = DeporteNegocio.crear('Vóley')
        self.evento = EventoNegocio.crear('Liga Universitaria', self.deporte.pk, evento_en_dias(15), 'Polideportivo')
        self.otro_evento = EventoNegocio.crear('Torneo Relámpago', self.deporte.pk, evento_en_dias(20), 'Gimnasio')
        self.encuentro = EncuentroNegocio.crear(
            self.evento.pk,
            fecha_en_dias(3),
            datetime.time(10, 0),
            'Cancha Central',
            'Partido apertura',
        )

    def test_paginas_calendario_responden(self):
        rutas = [
            ('lista_encuentros', []),
            ('crear_encuentro', []),
            ('detalle_encuentro', [self.encuentro.pk]),
            ('editar_encuentro', [self.encuentro.pk]),
            ('eliminar_encuentro', [self.encuentro.pk]),
        ]
        for nombre, args in rutas:
            with self.subTest(nombre):
                respuesta = self.client.get(reverse(f'eventos:{nombre}', args=args))
                self.assertEqual(respuesta.status_code, 200)

    def test_lista_filtra_por_evento_y_ordena_por_fecha(self):
        mas_temprano = EncuentroNegocio.crear(
            self.evento.pk, fecha_en_dias(1), datetime.time(8, 30), 'Cancha Sur'
        )
        EncuentroNegocio.crear(
            self.otro_evento.pk, fecha_en_dias(2), datetime.time(9, 0), 'Gimnasio B'
        )

        respuesta = self.client.get(reverse('eventos:lista_encuentros'), {'evento': self.evento.pk})
        self.assertEqual(respuesta.status_code, 200)
        encuentros = list(respuesta.context['encuentros'])
        self.assertEqual([e.pk for e in encuentros], [mas_temprano.pk, self.encuentro.pk])

    def test_formularios_crean_editan_y_eliminan_encuentro(self):
        datos = {
            'evento': self.evento.pk,
            'fecha': fecha_en_dias(6).strftime('%Y-%m-%d'),
            'hora': '17:45',
            'lugar': 'Estadio Auxiliar',
            'descripcion': 'Semifinal',
        }
        respuesta_crear = self.client.post(reverse('eventos:crear_encuentro'), datos)
        self.assertEqual(respuesta_crear.status_code, 302)
        creado = Encuentro.objects.get(lugar='Estadio Auxiliar')

        respuesta_editar = self.client.post(
            reverse('eventos:editar_encuentro', args=[creado.pk]),
            {**datos, 'lugar': 'Estadio Principal', 'hora': '19:00'},
        )
        self.assertEqual(respuesta_editar.status_code, 302)
        creado.refresh_from_db()
        self.assertEqual(creado.lugar, 'Estadio Principal')
        self.assertEqual(creado.hora, datetime.time(19, 0))

        respuesta_eliminar = self.client.post(reverse('eventos:eliminar_encuentro', args=[creado.pk]))
        self.assertEqual(respuesta_eliminar.status_code, 302)
        self.assertFalse(Encuentro.objects.filter(pk=creado.pk).exists())

    def test_formulario_muestra_error_de_regla_de_negocio(self):
        datos_pasado = {
            'evento': self.evento.pk,
            'fecha': fecha_en_dias(-1).strftime('%Y-%m-%d'),
            'hora': '10:00',
            'lugar': 'Cancha Vieja',
            'descripcion': '',
        }
        respuesta = self.client.post(reverse('eventos:crear_encuentro'), datos_pasado)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'No se pueden programar encuentros en el pasado')
        self.assertEqual(Encuentro.objects.count(), 1)
