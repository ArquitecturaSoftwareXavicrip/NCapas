"""Vistas: reciben la petición, llaman a la capa de Negocio y muestran el resultado."""
from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.views import View

from ..negocio.deportes import DeporteNegocio
from ..negocio.errores import ReglaNegocioError
from ..negocio.eventos import EventoNegocio
from ..negocio.participantes import ParticipanteNegocio
from .forms import DeporteForm, EventoForm, ParticipanteForm


# ==================== VISTAS BASE ====================

class ListaView(View):
    negocio = plantilla = nombre_contexto = None

    def get(self, request):
        return render(request, self.plantilla, {self.nombre_contexto: self.negocio.obtener_todos()})


class DetalleView(View):
    negocio = plantilla = nombre_contexto = None

    def contexto_extra(self, objeto):
        return {}

    def get(self, request, pk):
        objeto = self.negocio.obtener_por_id(pk)
        contexto = {self.nombre_contexto: objeto}
        if objeto:
            contexto.update(self.contexto_extra(objeto))
        else:
            messages.error(request, f'{self.nombre_contexto.capitalize()} no encontrado.')
        return render(request, self.plantilla, contexto)


class FormularioView(View):
    """Crear (sin pk) o editar (con pk)"""
    negocio = formulario = plantilla = url_exito = mensaje_creado = mensaje_actualizado = None

    def opciones_formulario(self):
        return {}

    def valores_iniciales(self, objeto):
        return {campo: getattr(objeto, campo) for campo in self.formulario.base_fields}

    def datos_para_negocio(self, datos):
        return datos

    def buscar(self, pk):
        if pk is None:
            return None
        objeto = self.negocio.obtener_por_id(pk)
        if not objeto:
            raise Http404
        return objeto

    def mostrar(self, request, form, objeto):
        return render(request, self.plantilla, {'form': form, 'object': objeto})

    def get(self, request, pk=None):
        objeto = self.buscar(pk)
        iniciales = self.valores_iniciales(objeto) if objeto else None
        return self.mostrar(request, self.formulario(initial=iniciales, **self.opciones_formulario()), objeto)

    def post(self, request, pk=None):
        objeto = self.buscar(pk)
        form = self.formulario(request.POST, **self.opciones_formulario())
        if form.is_valid():
            datos = self.datos_para_negocio(dict(form.cleaned_data))
            try:
                if objeto:
                    self.negocio.actualizar(pk, **datos)
                    messages.success(request, self.mensaje_actualizado)
                else:
                    self.negocio.crear(**datos)
                    messages.success(request, self.mensaje_creado)
                return redirect(self.url_exito)
            except ReglaNegocioError as error:
                messages.error(request, str(error))
        return self.mostrar(request, form, objeto)


class EliminarView(View):
    negocio = plantilla = url_exito = mensaje = None

    def get(self, request, pk):
        objeto = self.negocio.obtener_por_id(pk)
        if not objeto:
            raise Http404
        return render(request, self.plantilla, {'object': objeto})

    def post(self, request, pk):
        try:
            self.negocio.eliminar(pk)
            messages.success(request, self.mensaje)
        except ReglaNegocioError as error:
            messages.error(request, str(error))
        return redirect(self.url_exito)


# ==================== DEPORTES ====================

class DeporteListView(ListaView):
    negocio = DeporteNegocio
    plantilla = 'eventos/lista_deportes.html'
    nombre_contexto = 'deportes'


class DeporteDetailView(DetalleView):
    negocio = DeporteNegocio
    plantilla = 'eventos/detalle_deporte.html'
    nombre_contexto = 'deporte'

    def contexto_extra(self, deporte):
        return {'eventos': EventoNegocio.obtener_por_deporte(deporte.pk)}


class DeporteFormView(FormularioView):
    negocio = DeporteNegocio
    formulario = DeporteForm
    plantilla = 'eventos/crear_deporte.html'
    url_exito = 'eventos:lista_deportes'
    mensaje_creado = 'Deporte creado exitosamente.'
    mensaje_actualizado = 'Deporte actualizado exitosamente.'


class DeporteDeleteView(EliminarView):
    negocio = DeporteNegocio
    plantilla = 'eventos/eliminar_deporte.html'
    url_exito = 'eventos:lista_deportes'
    mensaje = 'Deporte eliminado exitosamente.'


# ==================== PARTICIPANTES ====================

class ParticipanteListView(ListaView):
    negocio = ParticipanteNegocio
    plantilla = 'eventos/lista_participantes.html'
    nombre_contexto = 'participantes'


class ParticipanteDetailView(DetalleView):
    negocio = ParticipanteNegocio
    plantilla = 'eventos/detalle_participante.html'
    nombre_contexto = 'participante'

    def contexto_extra(self, participante):
        return {'eventos': EventoNegocio.obtener_por_participante(participante.pk)}


class ParticipanteFormView(FormularioView):
    negocio = ParticipanteNegocio
    formulario = ParticipanteForm
    plantilla = 'eventos/crear_participante.html'
    url_exito = 'eventos:lista_participantes'
    mensaje_creado = 'Participante creado exitosamente.'
    mensaje_actualizado = 'Participante actualizado exitosamente.'


class ParticipanteDeleteView(EliminarView):
    negocio = ParticipanteNegocio
    plantilla = 'eventos/eliminar_participante.html'
    url_exito = 'eventos:lista_participantes'
    mensaje = 'Participante eliminado exitosamente.'


# ==================== EVENTOS ====================

class EventoListView(ListaView):
    negocio = EventoNegocio
    plantilla = 'eventos/lista_eventos.html'
    nombre_contexto = 'eventos'


class EventoDetailView(DetalleView):
    negocio = EventoNegocio
    plantilla = 'eventos/detalle_evento.html'
    nombre_contexto = 'evento'

    def contexto_extra(self, evento):
        return {
            'participantes': evento.participantes.all(),
            'todos_participantes': ParticipanteNegocio.obtener_todos(),
        }


class EventoFormView(FormularioView):
    negocio = EventoNegocio
    formulario = EventoForm
    plantilla = 'eventos/crear_evento.html'
    url_exito = 'eventos:lista_eventos'
    mensaje_creado = 'Evento creado exitosamente.'
    mensaje_actualizado = 'Evento actualizado exitosamente.'

    def opciones_formulario(self):
        return {'deportes': DeporteNegocio.obtener_todos()}

    def valores_iniciales(self, evento):
        return {
            'nombre': evento.nombre, 'deporte': evento.deporte_id, 'fecha': evento.fecha,
            'lugar': evento.lugar, 'descripcion': evento.descripcion,
        }

    def datos_para_negocio(self, datos):
        datos['deporte_id'] = datos.pop('deporte')
        return datos


class EventoDeleteView(EliminarView):
    negocio = EventoNegocio
    plantilla = 'eventos/eliminar_evento.html'
    url_exito = 'eventos:lista_eventos'
    mensaje = 'Evento eliminado exitosamente.'


# ==================== PRINCIPAL ====================

def home(request):
    return render(request, 'eventos/home.html', {
        'total_deportes': DeporteNegocio.obtener_todos().count(),
        'total_eventos': EventoNegocio.obtener_todos().count(),
        'total_participantes': ParticipanteNegocio.obtener_todos().count(),
        'eventos_futuros': EventoNegocio.obtener_futuros()[:5],
    })
