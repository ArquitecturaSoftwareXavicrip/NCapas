import ast
import datetime
from pathlib import Path

from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Deporte, Evento, Participante
from .negocio.deportes import DeporteNegocio
from .negocio.errores import ReglaNegocioError
from .negocio.eventos import EventoNegocio
from .negocio.participantes import ParticipanteNegocio


def en_dias(dias):
    return timezone.now() + datetime.timedelta(days=dias)


class ReglasNegocioTests(TestCase):

    def setUp(self):
        self.deporte = DeporteNegocio.crear('  Fútbol ')
        self.persona = ParticipanteNegocio.crear('Ana', 'Paz', ' ANA@correo.com ')
        self.evento = EventoNegocio.crear('Final', self.deporte.pk, en_dias(3), 'Estadio')

    def test_limpia_los_datos(self):
        self.assertEqual(self.deporte.nombre, 'Fútbol')
        self.assertEqual(self.persona.email, 'ana@correo.com')

    def test_nombre_y_email_unicos(self):
        with self.assertRaises(ReglaNegocioError):
            DeporteNegocio.crear('Fútbol')
        with self.assertRaises(ReglaNegocioError):
            ParticipanteNegocio.crear('Otra', 'Persona', 'ana@correo.com')

    def test_no_crea_eventos_en_el_pasado(self):
        with self.assertRaises(ReglaNegocioError):
            EventoNegocio.crear('Vieja', self.deporte.pk, en_dias(-1), 'Estadio')

    def test_no_inscribe_dos_veces(self):
        EventoNegocio.inscribir_participante(self.evento.pk, self.persona.pk)
        with self.assertRaises(ReglaNegocioError):
            EventoNegocio.inscribir_participante(self.evento.pk, self.persona.pk)

    def test_no_elimina_deporte_con_eventos(self):
        self.client.post(reverse('eventos:eliminar_deporte', args=[self.deporte.pk]))
        self.assertTrue(Deporte.objects.filter(pk=self.deporte.pk).exists())
        self.assertTrue(Evento.objects.filter(pk=self.evento.pk).exists())

    def test_paginas_responden(self):
        ids = {'deporte': self.deporte.pk, 'participante': self.persona.pk, 'evento': self.evento.pk}
        self.assertEqual(self.client.get(reverse('eventos:home')).status_code, 200)
        for entidad, pk in ids.items():
            for nombre, args in [(f'lista_{entidad}s', []), (f'crear_{entidad}', []), (f'detalle_{entidad}', [pk]),
                                 (f'editar_{entidad}', [pk]), (f'eliminar_{entidad}', [pk])]:
                with self.subTest(nombre):
                    self.assertEqual(self.client.get(reverse(f'eventos:{nombre}', args=args)).status_code, 200)

    def test_formularios_crean_editan_y_eliminan(self):
        datos = {'nombre': 'Copa', 'deporte': self.deporte.pk, 'lugar': 'Coliseo',
                 'fecha': timezone.localtime(en_dias(5)).strftime('%Y-%m-%dT%H:%M'), 'descripcion': ''}
        self.client.post(reverse('eventos:crear_evento'), datos)
        evento = Evento.objects.get(nombre='Copa')
        self.client.post(reverse('eventos:editar_evento', args=[evento.pk]), {**datos, 'lugar': 'Plaza'})
        evento.refresh_from_db()
        self.assertEqual(evento.lugar, 'Plaza')
        self.client.post(reverse('eventos:eliminar_evento', args=[evento.pk]))
        self.assertFalse(Evento.objects.filter(pk=evento.pk).exists())

    def test_formulario_muestra_el_error_de_la_regla(self):
        respuesta = self.client.post(reverse('eventos:crear_participante'),
                                     {'nombre': 'B', 'apellido': 'C', 'email': 'ana@correo.com'})
        self.assertContains(respuesta, 'Ya existe un participante')
        self.assertEqual(Participante.objects.count(), 1)


class DependenciasEntreCapasTests(SimpleTestCase):
    """Cada capa solo puede importar de sí misma y de la capa que está justo debajo"""

    PERMITIDO = {
        'presentacion': {'negocio'},
        'negocio': {'logica'},
        'logica': {'datos'},
        'datos': set(),
    }

    def test_ninguna_capa_salta_ni_sube(self):
        raiz = Path(__file__).parent
        for capa, permitidas in self.PERMITIDO.items():
            for archivo in (raiz / capa).glob('*.py'):
                for nodo in ast.walk(ast.parse(archivo.read_text(encoding='utf-8'))):
                    if isinstance(nodo, ast.ImportFrom) and nodo.level == 2:
                        destino = nodo.module.split('.')[0]
                        with self.subTest(f'{capa}/{archivo.name} -> {destino}'):
                            self.assertIn(destino, permitidas)
