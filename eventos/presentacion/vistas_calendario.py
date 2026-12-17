"""Vistas para calendario y programación de encuentros."""
from django.shortcuts import render

from ..negocio.calendario import EncuentroNegocio
from ..negocio.eventos import EventoNegocio
from .formularios_calendario import EncuentroForm
from .views import DetalleView, EliminarView, FormularioView, ListaView


class EncuentroListView(ListaView):
    negocio = EncuentroNegocio
    plantilla = 'eventos/calendario/lista_encuentros.html'
    nombre_contexto = 'encuentros'

    def get(self, request):
        evento_param = request.GET.get('evento')
        evento_seleccionado = None
        if evento_param and evento_param.isdigit():
            evento_seleccionado = int(evento_param)
            encuentros = self.negocio.obtener_por_evento(evento_seleccionado)
        else:
            encuentros = self.negocio.obtener_todos()
        return render(request, self.plantilla, {
            self.nombre_contexto: encuentros,
            'eventos': EventoNegocio.obtener_todos(),
            'evento_seleccionado': evento_seleccionado,
        })


class EncuentroDetailView(DetalleView):
    negocio = EncuentroNegocio
    plantilla = 'eventos/calendario/detalle_encuentro.html'
    nombre_contexto = 'encuentro'


class EncuentroFormView(FormularioView):
    negocio = EncuentroNegocio
    formulario = EncuentroForm
    plantilla = 'eventos/calendario/crear_encuentro.html'
    url_exito = 'eventos:lista_encuentros'
    mensaje_creado = 'Encuentro programado exitosamente.'
    mensaje_actualizado = 'Encuentro actualizado exitosamente.'

    def opciones_formulario(self):
        return {'eventos': EventoNegocio.obtener_todos()}

    def valores_iniciales(self, encuentro):
        return {
            'evento': encuentro.evento_id,
            'fecha': encuentro.fecha,
            'hora': encuentro.hora,
            'lugar': encuentro.lugar,
            'descripcion': encuentro.descripcion,
        }

    def datos_para_negocio(self, datos):
        datos['evento_id'] = datos.pop('evento')
        return datos


class EncuentroDeleteView(EliminarView):
    negocio = EncuentroNegocio
    plantilla = 'eventos/calendario/eliminar_encuentro.html'
    url_exito = 'eventos:lista_encuentros'
    mensaje = 'Encuentro eliminado exitosamente.'
