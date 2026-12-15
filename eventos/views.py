from django.shortcuts import render, redirect
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.urls import reverse_lazy
from django.core.exceptions import ValidationError
from django.utils.http import url_has_allowed_host_and_scheme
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
from .forms import (
    DeporteForm,
    EventoForm,
    ParticipanteForm,
    InscripcionForm,
    InscripcionRapidaForm,
    SedeForm,
    CategoriaEventoForm,
    EquipoForm,
    EquipoMiembroForm,
    ArbitroForm,
    AsignacionArbitroForm,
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


def _mensaje_error(exc: ValidationError) -> str:
    """Extraer mensaje legible en español desde ValidationError."""
    if hasattr(exc, 'messages') and exc.messages:
        return ' '.join(exc.messages)
    return str(exc)


# ==================== VISTAS PARA DEPORTES ====================

class DeporteListView(ListView):
    """Vista para listar todos los deportes"""
    model = Deporte
    template_name = 'eventos/lista_deportes.html'
    context_object_name = 'deportes'

    def get_queryset(self):
        return DeporteService.obtener_todos()


class DeporteCreateView(CreateView):
    """Vista para crear un nuevo deporte"""
    model = Deporte
    form_class = DeporteForm
    template_name = 'eventos/crear_deporte.html'
    success_url = reverse_lazy('eventos:lista_deportes')

    def form_valid(self, form):
        try:
            nombre = form.cleaned_data['nombre']
            descripcion = form.cleaned_data.get('descripcion', '')
            DeporteService.crear(nombre=nombre, descripcion=descripcion)
            messages.success(self.request, f'Deporte "{nombre}" creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class DeporteDetailView(DetailView):
    """Vista para ver los detalles de un deporte"""
    model = Deporte
    template_name = 'eventos/detalle_deporte.html'
    context_object_name = 'deporte'

    def get_object(self):
        deporte_id = self.kwargs.get('pk')
        deporte = DeporteService.obtener_por_id(deporte_id)
        if not deporte:
            messages.error(self.request, 'Deporte no encontrado.')
            return None
        return deporte

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['eventos'] = EventoService.obtener_por_deporte(self.object.id)
        return context


class DeporteUpdateView(UpdateView):
    """Vista para actualizar un deporte"""
    model = Deporte
    form_class = DeporteForm
    template_name = 'eventos/crear_deporte.html'
    success_url = reverse_lazy('eventos:lista_deportes')

    def form_valid(self, form):
        try:
            deporte_id = self.kwargs.get('pk')
            nombre = form.cleaned_data.get('nombre')
            descripcion = form.cleaned_data.get('descripcion')
            DeporteService.actualizar(deporte_id, nombre=nombre, descripcion=descripcion)
            messages.success(self.request, 'Deporte actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)


class DeporteDeleteView(DeleteView):
    """Vista para eliminar un deporte"""
    model = Deporte
    template_name = 'eventos/eliminar_deporte.html'
    success_url = reverse_lazy('eventos:lista_deportes')

    def delete(self, request, *args, **kwargs):
        try:
            deporte_id = self.kwargs.get('pk')
            DeporteService.eliminar(deporte_id)
            messages.success(self.request, 'Deporte eliminado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return redirect(self.success_url)


# ==================== VISTAS PARA PARTICIPANTES ====================

class ParticipanteListView(ListView):
    """Vista para listar todos los participantes"""
    model = Participante
    template_name = 'eventos/lista_participantes.html'
    context_object_name = 'participantes'

    def get_queryset(self):
        return ParticipanteService.obtener_todos()


class ParticipanteCreateView(CreateView):
    """Vista para crear un nuevo participante"""
    model = Participante
    form_class = ParticipanteForm
    template_name = 'eventos/crear_participante.html'
    success_url = reverse_lazy('eventos:lista_participantes')

    def form_valid(self, form):
        try:
            nombre = form.cleaned_data['nombre']
            apellido = form.cleaned_data['apellido']
            email = form.cleaned_data['email']
            telefono = form.cleaned_data.get('telefono', '')
            equipo = form.cleaned_data.get('equipo')
            ParticipanteService.crear(
                nombre=nombre,
                apellido=apellido,
                email=email,
                telefono=telefono,
                equipo_id=equipo.id if equipo else None,
            )
            messages.success(self.request, f'Participante "{nombre} {apellido}" creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return self.form_invalid(form)


class ParticipanteDetailView(DetailView):
    """Vista para ver los detalles de un participante"""
    model = Participante
    template_name = 'eventos/detalle_participante.html'
    context_object_name = 'participante'

    def get_object(self):
        participante_id = self.kwargs.get('pk')
        participante = ParticipanteService.obtener_por_id(participante_id)
        if not participante:
            messages.error(self.request, 'Participante no encontrado.')
            return None
        return participante

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['inscripciones'] = InscripcionService.obtener_por_participante(self.object.id)
            context['eventos'] = self.object.eventos.all()
        return context


class ParticipanteUpdateView(UpdateView):
    """Vista para actualizar un participante"""
    model = Participante
    form_class = ParticipanteForm
    template_name = 'eventos/crear_participante.html'
    success_url = reverse_lazy('eventos:lista_participantes')

    def form_valid(self, form):
        try:
            participante_id = self.kwargs.get('pk')
            nombre = form.cleaned_data.get('nombre')
            apellido = form.cleaned_data.get('apellido')
            email = form.cleaned_data.get('email')
            telefono = form.cleaned_data.get('telefono')
            equipo = form.cleaned_data.get('equipo')
            ParticipanteService.actualizar(
                participante_id,
                nombre=nombre,
                apellido=apellido,
                email=email,
                telefono=telefono,
                equipo_id=equipo.id if equipo else None,
                actualizar_equipo=True,
            )
            messages.success(self.request, 'Participante actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return self.form_invalid(form)


class ParticipanteDeleteView(DeleteView):
    """Vista para eliminar un participante"""
    model = Participante
    template_name = 'eventos/eliminar_participante.html'
    success_url = reverse_lazy('eventos:lista_participantes')

    def delete(self, request, *args, **kwargs):
        try:
            participante_id = self.kwargs.get('pk')
            ParticipanteService.eliminar(participante_id)
            messages.success(self.request, 'Participante eliminado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, str(e))
            return redirect(self.success_url)


# ==================== VISTAS PARA EVENTOS ====================

class EventoListView(ListView):
    """Vista para listar todos los eventos"""
    model = Evento
    template_name = 'eventos/lista_eventos.html'
    context_object_name = 'eventos'

    def get_queryset(self):
        return EventoService.obtener_todos()


class EventoCreateView(CreateView):
    """Vista para crear un nuevo evento"""
    model = Evento
    form_class = EventoForm
    template_name = 'eventos/crear_evento.html'
    success_url = reverse_lazy('eventos:lista_eventos')

    def form_valid(self, form):
        try:
            nombre = form.cleaned_data['nombre']
            deporte_id = form.cleaned_data['deporte'].id
            sede_id = form.cleaned_data['sede'].id if form.cleaned_data.get('sede') else None
            fecha = form.cleaned_data['fecha']
            lugar = form.cleaned_data.get('lugar')
            cupo_maximo = form.cleaned_data.get('cupo_maximo')
            descripcion = form.cleaned_data.get('descripcion', '')
            EventoService.crear(
                nombre=nombre,
                deporte_id=deporte_id,
                sede_id=sede_id,
                fecha=fecha,
                lugar=lugar,
                descripcion=descripcion,
                cupo_maximo=cupo_maximo,
            )
            messages.success(self.request, f'Evento "{nombre}" creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return self.form_invalid(form)


class EventoDetailView(DetailView):
    """Vista para ver los detalles de un evento"""
    model = Evento
    template_name = 'eventos/detalle_evento.html'
    context_object_name = 'evento'

    def get_object(self):
        evento_id = self.kwargs.get('pk')
        evento = EventoService.obtener_por_id(evento_id)
        if not evento:
            messages.error(self.request, 'Evento no encontrado.')
            return None
        return evento

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['inscripciones'] = InscripcionService.obtener_por_evento(self.object.id)
            context['categorias'] = CategoriaEventoService.obtener_por_evento(self.object.id)
            context['asignaciones_arbitros'] = AsignacionArbitroService.obtener_por_evento(
                self.object.id
            )
            context['participantes'] = self.object.participantes.all()
            context['todos_participantes'] = ParticipanteService.obtener_todos()
            context['form_inscripcion_rapida'] = InscripcionRapidaForm(
                evento_id=self.object.id,
                deporte_id=self.object.deporte_id,
            )
            context['form_asignacion_arbitro'] = AsignacionArbitroForm(
                deporte_id=self.object.deporte_id,
            )
        return context


class EventoUpdateView(UpdateView):
    """Vista para actualizar un evento"""
    model = Evento
    form_class = EventoForm
    template_name = 'eventos/crear_evento.html'
    success_url = reverse_lazy('eventos:lista_eventos')

    def form_valid(self, form):
        try:
            evento_id = self.kwargs.get('pk')
            nombre = form.cleaned_data.get('nombre')
            deporte_id = form.cleaned_data.get('deporte').id if form.cleaned_data.get('deporte') else None
            sede_id = form.cleaned_data['sede'].id if form.cleaned_data.get('sede') else None
            fecha = form.cleaned_data.get('fecha')
            lugar = form.cleaned_data.get('lugar')
            cupo_maximo = form.cleaned_data.get('cupo_maximo')
            descripcion = form.cleaned_data.get('descripcion')
            EventoService.actualizar(
                evento_id,
                nombre=nombre,
                deporte_id=deporte_id,
                sede_id=sede_id,
                actualizar_sede=True,
                fecha=fecha,
                lugar=lugar,
                descripcion=descripcion,
                cupo_maximo=cupo_maximo,
                actualizar_cupo=True,
            )
            messages.success(self.request, 'Evento actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return self.form_invalid(form)


class EventoDeleteView(DeleteView):
    """Vista para eliminar un evento"""
    model = Evento
    template_name = 'eventos/eliminar_evento.html'
    success_url = reverse_lazy('eventos:lista_eventos')

    def delete(self, request, *args, **kwargs):
        try:
            evento_id = self.kwargs.get('pk')
            EventoService.eliminar(evento_id)
            messages.success(self.request, 'Evento eliminado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return redirect(self.success_url)


# ==================== VISTAS PARA INSCRIPCIONES ====================

def _parse_optional_int(raw_value: str):
    if not raw_value:
        return None
    try:
        return int(raw_value)
    except (TypeError, ValueError):
        return None


class InscripcionListView(ListView):
    """Vista centralizada para listar y filtrar inscripciones"""
    model = EventoParticipante
    template_name = 'eventos/lista_inscripciones.html'
    context_object_name = 'inscripciones'

    def get_queryset(self):
        evento_id = _parse_optional_int(self.request.GET.get('evento'))
        participante_id = _parse_optional_int(self.request.GET.get('participante'))
        estado = self.request.GET.get('estado') or None
        return InscripcionService.obtener_filtradas(
            evento_id=evento_id,
            participante_id=participante_id,
            estado=estado,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['eventos_filtro'] = EventoService.obtener_todos()
        context['participantes_filtro'] = ParticipanteService.obtener_todos()
        context['estados_filtro'] = EventoParticipante.ESTADOS
        context['filtro_evento'] = self.request.GET.get('evento', '')
        context['filtro_participante'] = self.request.GET.get('participante', '')
        context['filtro_estado'] = self.request.GET.get('estado', '')
        return context


class InscripcionCreateView(CreateView):
    """Vista para crear una nueva inscripción"""
    model = EventoParticipante
    form_class = InscripcionForm
    template_name = 'eventos/crear_inscripcion.html'

    def form_valid(self, form):
        try:
            categoria = form.cleaned_data.get('categoria')
            equipo = form.cleaned_data.get('equipo')
            inscripcion = InscripcionService.crear(
                evento_id=form.cleaned_data['evento'].id,
                participante_id=form.cleaned_data['participante'].id,
                numero_inscripcion=form.cleaned_data.get('numero_inscripcion'),
                estado=form.cleaned_data.get('estado') or EventoParticipante.ESTADO_CONFIRMADA,
                observaciones=form.cleaned_data.get('observaciones'),
                categoria_id=categoria.id if categoria else None,
                equipo_id=equipo.id if equipo else None,
            )
            messages.success(
                self.request,
                f'Inscripción "{inscripcion.numero_inscripcion}" registrada exitosamente.'
            )
            return redirect('eventos:detalle_evento', pk=inscripcion.evento_id)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return self.form_invalid(form)


class InscripcionDetailView(DetailView):
    """Vista para ver los detalles de una inscripción"""
    model = EventoParticipante
    template_name = 'eventos/detalle_inscripcion.html'
    context_object_name = 'inscripcion'

    def get_object(self):
        inscripcion_id = self.kwargs.get('pk')
        inscripcion = InscripcionService.obtener_por_id(inscripcion_id)
        if not inscripcion:
            messages.error(self.request, 'Inscripción no encontrada.')
            return None
        return inscripcion


class InscripcionUpdateView(UpdateView):
    """Vista para editar estado, número y observaciones de una inscripción"""
    model = EventoParticipante
    form_class = InscripcionForm
    template_name = 'eventos/crear_inscripcion.html'

    def get_object(self):
        inscripcion_id = self.kwargs.get('pk')
        inscripcion = InscripcionService.obtener_por_id(inscripcion_id)
        if not inscripcion:
            messages.error(self.request, 'Inscripción no encontrada.')
            return None
        return inscripcion

    def form_valid(self, form):
        try:
            categoria = form.cleaned_data.get('categoria')
            equipo = form.cleaned_data.get('equipo')
            inscripcion = InscripcionService.actualizar(
                inscripcion_id=self.kwargs.get('pk'),
                numero_inscripcion=form.cleaned_data.get('numero_inscripcion'),
                estado=form.cleaned_data.get('estado'),
                observaciones=form.cleaned_data.get('observaciones'),
                actualizar_observaciones=True,
                categoria_id=categoria.id if categoria else None,
                actualizar_categoria=True,
                equipo_id=equipo.id if equipo else None,
                actualizar_equipo=True,
            )
            messages.success(self.request, 'Inscripción actualizada exitosamente.')
            return redirect('eventos:detalle_inscripcion', pk=inscripcion.pk)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return self.form_invalid(form)


class InscripcionDeleteView(DeleteView):
    """Vista para confirmar y eliminar (desinscribir) una inscripción"""
    model = EventoParticipante
    template_name = 'eventos/eliminar_inscripcion.html'
    context_object_name = 'inscripcion'

    def get_object(self):
        return InscripcionService.obtener_por_id(self.kwargs.get('pk'))

    def form_valid(self, form):
        inscripcion = self.object
        if not inscripcion:
            messages.error(self.request, 'Inscripción no encontrada.')
            return redirect('eventos:lista_eventos')
        evento_id = inscripcion.evento_id
        try:
            InscripcionService.eliminar(inscripcion.pk)
            messages.success(self.request, 'Participante desinscrito exitosamente.')
            return redirect('eventos:detalle_evento', pk=evento_id)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return redirect('eventos:detalle_inscripcion', pk=inscripcion.pk)


@require_POST
def inscripcion_cambiar_estado(request, pk):
    """Acción rápida para actualizar el estado de una inscripción"""
    nuevo_estado = (request.POST.get('estado') or '').strip()
    next_url = (request.POST.get('next') or '').strip()
    inscripcion = InscripcionService.obtener_por_id(pk)
    try:
        inscripcion = InscripcionService.cambiar_estado(pk, nuevo_estado)
        messages.success(
            request,
            f'Estado de la inscripción actualizado a "{inscripcion.get_estado_display()}".'
        )
    except ValidationError as e:
        messages.error(request, _mensaje_error(e))

    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    if inscripcion:
        return redirect('eventos:detalle_evento', pk=inscripcion.evento_id)
    return redirect('eventos:lista_inscripciones')


@require_POST
def evento_inscribir_participante(request, pk):
    """Acción rápida para inscribir un participante desde el detalle del evento"""
    evento = EventoService.obtener_por_id(pk)
    form = InscripcionRapidaForm(
        request.POST,
        evento_id=pk,
        deporte_id=evento.deporte_id if evento else None,
    )
    if not form.is_valid():
        messages.error(request, 'Seleccione un participante válido para inscribir.')
        return redirect('eventos:detalle_evento', pk=pk)

    try:
        categoria = form.cleaned_data.get('categoria')
        equipo = form.cleaned_data.get('equipo')
        inscripcion = InscripcionService.crear(
            evento_id=pk,
            participante_id=form.cleaned_data['participante'].id,
            numero_inscripcion=form.cleaned_data.get('numero_inscripcion'),
            observaciones=form.cleaned_data.get('observaciones'),
            categoria_id=categoria.id if categoria else None,
            equipo_id=equipo.id if equipo else None,
        )
        messages.success(
            request,
            f'Participante inscrito con número "{inscripcion.numero_inscripcion}".'
        )
    except ValidationError as e:
        messages.error(request, _mensaje_error(e))
    return redirect('eventos:detalle_evento', pk=pk)


@require_POST
def evento_desinscribir_participante(request, pk, participante_id):
    """Acción rápida para desinscribir a un participante desde el detalle del evento"""
    try:
        InscripcionService.eliminar_por_evento_y_participante(pk, participante_id)
        messages.success(request, 'Participante desinscrito exitosamente.')
    except ValidationError as e:
        messages.error(request, _mensaje_error(e))
    return redirect('eventos:detalle_evento', pk=pk)


# ==================== VISTAS PARA SEDES ====================

def _parse_optional_bool(raw_value: str):
    if raw_value == '1':
        return True
    if raw_value == '0':
        return False
    return None


class SedeListView(ListView):
    """Vista para listar y filtrar sedes deportivas"""
    model = Sede
    template_name = 'eventos/lista_sedes.html'
    context_object_name = 'sedes'

    def get_queryset(self):
        ciudad = self.request.GET.get('ciudad', '').strip() or None
        tipo = self.request.GET.get('tipo', '').strip() or None
        disponible = _parse_optional_bool(self.request.GET.get('disponible', '').strip())
        return SedeService.obtener_filtradas(ciudad=ciudad, tipo=tipo, disponible=disponible)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tipos_filtro'] = Sede.TIPOS_ESCENARIO
        context['filtro_ciudad'] = self.request.GET.get('ciudad', '')
        context['filtro_tipo'] = self.request.GET.get('tipo', '')
        context['filtro_disponible'] = self.request.GET.get('disponible', '')
        return context


class SedeCreateView(CreateView):
    """Vista para crear una nueva sede"""
    model = Sede
    form_class = SedeForm
    template_name = 'eventos/crear_sede.html'
    success_url = reverse_lazy('eventos:lista_sedes')

    def form_valid(self, form):
        try:
            sede = SedeService.crear(
                nombre=form.cleaned_data['nombre'],
                tipo=form.cleaned_data['tipo'],
                ciudad=form.cleaned_data['ciudad'],
                direccion=form.cleaned_data['direccion'],
                capacidad=form.cleaned_data.get('capacidad'),
                disponible=form.cleaned_data.get('disponible', True),
                observaciones=form.cleaned_data.get('observaciones'),
            )
            messages.success(self.request, f'Sede "{sede.nombre}" creada exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return self.form_invalid(form)


class SedeDetailView(DetailView):
    """Vista para ver detalles de una sede y sus eventos programados"""
    model = Sede
    template_name = 'eventos/detalle_sede.html'
    context_object_name = 'sede'

    def get_object(self):
        sede = SedeService.obtener_por_id(self.kwargs.get('pk'))
        if not sede:
            messages.error(self.request, 'Sede no encontrada.')
            return None
        return sede

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['eventos'] = EventoService.obtener_por_sede(self.object.id)
        return context


class SedeUpdateView(UpdateView):
    """Vista para editar una sede existente"""
    model = Sede
    form_class = SedeForm
    template_name = 'eventos/crear_sede.html'

    def get_object(self):
        sede = SedeService.obtener_por_id(self.kwargs.get('pk'))
        if not sede:
            messages.error(self.request, 'Sede no encontrada.')
            return None
        return sede

    def form_valid(self, form):
        try:
            sede = SedeService.actualizar(
                sede_id=self.kwargs.get('pk'),
                nombre=form.cleaned_data.get('nombre'),
                tipo=form.cleaned_data.get('tipo'),
                ciudad=form.cleaned_data.get('ciudad'),
                direccion=form.cleaned_data.get('direccion'),
                capacidad=form.cleaned_data.get('capacidad'),
                actualizar_capacidad=True,
                disponible=form.cleaned_data.get('disponible'),
                observaciones=form.cleaned_data.get('observaciones'),
                actualizar_observaciones=True,
            )
            messages.success(self.request, 'Sede actualizada exitosamente.')
            return redirect('eventos:detalle_sede', pk=sede.pk)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return self.form_invalid(form)


class SedeDeleteView(DeleteView):
    """Vista para confirmar y eliminar una sede validando reglas en el servicio"""
    model = Sede
    template_name = 'eventos/eliminar_sede.html'
    context_object_name = 'sede'

    def get_object(self):
        return SedeService.obtener_por_id(self.kwargs.get('pk'))

    def form_valid(self, form):
        sede = self.object
        if not sede:
            messages.error(self.request, 'Sede no encontrada.')
            return redirect('eventos:lista_sedes')
        try:
            SedeService.eliminar(sede.pk)
            messages.success(self.request, 'Sede eliminada exitosamente.')
            return redirect('eventos:lista_sedes')
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return redirect('eventos:detalle_sede', pk=sede.pk)


# ==================== VISTAS PARA CATEGORÍAS POR EVENTO ====================

def _parse_optional_int(raw_value: str):
    if not raw_value:
        return None
    try:
        return int(raw_value)
    except ValueError:
        return None


class CategoriaEventoListView(ListView):
    """Vista para listar y filtrar categorías por evento"""
    model = CategoriaEvento
    template_name = 'eventos/lista_categorias.html'
    context_object_name = 'categorias'

    def get_queryset(self):
        evento_id = _parse_optional_int(self.request.GET.get('evento', '').strip())
        genero = self.request.GET.get('genero', '').strip() or None
        return CategoriaEventoService.obtener_filtradas(evento_id=evento_id, genero=genero)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['eventos_filtro'] = EventoService.obtener_todos()
        context['generos_filtro'] = CategoriaEvento.GENEROS
        context['filtro_evento'] = self.request.GET.get('evento', '')
        context['filtro_genero'] = self.request.GET.get('genero', '')
        return context


class CategoriaEventoCreateView(CreateView):
    """Vista para crear una nueva categoría de evento"""
    model = CategoriaEvento
    form_class = CategoriaEventoForm
    template_name = 'eventos/crear_categoria.html'

    def get_initial(self):
        initial = super().get_initial()
        evento_id = _parse_optional_int(self.request.GET.get('evento', '').strip())
        if evento_id and EventoService.obtener_por_id(evento_id):
            initial['evento'] = evento_id
        return initial

    def form_valid(self, form):
        try:
            categoria = CategoriaEventoService.crear(
                evento_id=form.cleaned_data['evento'].id,
                nombre=form.cleaned_data['nombre'],
                genero=form.cleaned_data['genero'],
                edad_minima=form.cleaned_data.get('edad_minima'),
                edad_maxima=form.cleaned_data.get('edad_maxima'),
                cupo_maximo=form.cleaned_data.get('cupo_maximo'),
                descripcion=form.cleaned_data.get('descripcion'),
            )
            messages.success(
                self.request,
                f'Categoría "{categoria.nombre}" creada exitosamente.'
            )
            return redirect('eventos:detalle_evento', pk=categoria.evento_id)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return self.form_invalid(form)


class CategoriaEventoDetailView(DetailView):
    """Vista para ver el detalle de una categoría y sus inscripciones asociadas"""
    model = CategoriaEvento
    template_name = 'eventos/detalle_categoria.html'
    context_object_name = 'categoria'

    def get_object(self):
        categoria = CategoriaEventoService.obtener_por_id(self.kwargs.get('pk'))
        if not categoria:
            messages.error(self.request, 'Categoría no encontrada.')
            return None
        return categoria

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['inscripciones'] = InscripcionService.obtener_por_categoria(self.object.id)
        return context


class CategoriaEventoUpdateView(UpdateView):
    """Vista para editar una categoría de evento existente"""
    model = CategoriaEvento
    form_class = CategoriaEventoForm
    template_name = 'eventos/crear_categoria.html'

    def get_object(self):
        categoria = CategoriaEventoService.obtener_por_id(self.kwargs.get('pk'))
        if not categoria:
            messages.error(self.request, 'Categoría no encontrada.')
            return None
        return categoria

    def form_valid(self, form):
        try:
            categoria = CategoriaEventoService.actualizar(
                categoria_id=self.kwargs.get('pk'),
                nombre=form.cleaned_data.get('nombre'),
                genero=form.cleaned_data.get('genero'),
                edad_minima=form.cleaned_data.get('edad_minima'),
                actualizar_edad_minima=True,
                edad_maxima=form.cleaned_data.get('edad_maxima'),
                actualizar_edad_maxima=True,
                cupo_maximo=form.cleaned_data.get('cupo_maximo'),
                actualizar_cupo=True,
                descripcion=form.cleaned_data.get('descripcion'),
                actualizar_descripcion=True,
            )
            messages.success(self.request, 'Categoría actualizada exitosamente.')
            return redirect('eventos:detalle_categoria', pk=categoria.pk)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return self.form_invalid(form)


class CategoriaEventoDeleteView(DeleteView):
    """Vista para confirmar y eliminar una categoría validando reglas en el servicio"""
    model = CategoriaEvento
    template_name = 'eventos/eliminar_categoria.html'
    context_object_name = 'categoria'

    def get_object(self):
        return CategoriaEventoService.obtener_por_id(self.kwargs.get('pk'))

    def form_valid(self, form):
        categoria = self.object
        if not categoria:
            messages.error(self.request, 'Categoría no encontrada.')
            return redirect('eventos:lista_categorias')
        evento_id = categoria.evento_id
        try:
            CategoriaEventoService.eliminar(categoria.pk)
            messages.success(self.request, 'Categoría eliminada exitosamente.')
            return redirect('eventos:detalle_evento', pk=evento_id)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return redirect('eventos:detalle_categoria', pk=categoria.pk)


# ==================== VISTAS PARA EQUIPOS / CLUBES ====================

class EquipoListView(ListView):
    """Vista para listar y filtrar equipos o clubes deportivos"""
    model = Equipo
    template_name = 'eventos/lista_equipos.html'
    context_object_name = 'equipos'

    def get_queryset(self):
        deporte_id = _parse_optional_int(self.request.GET.get('deporte', '').strip())
        ciudad = self.request.GET.get('ciudad', '').strip() or None
        activo = _parse_optional_bool(self.request.GET.get('activo', '').strip())
        return EquipoService.obtener_filtrados(
            deporte_id=deporte_id,
            ciudad=ciudad,
            activo=activo,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['deportes_filtro'] = DeporteService.obtener_todos()
        context['filtro_deporte'] = self.request.GET.get('deporte', '')
        context['filtro_ciudad'] = self.request.GET.get('ciudad', '')
        context['filtro_activo'] = self.request.GET.get('activo', '')
        return context


class EquipoCreateView(CreateView):
    """Vista para crear un nuevo equipo o club"""
    model = Equipo
    form_class = EquipoForm
    template_name = 'eventos/crear_equipo.html'
    success_url = reverse_lazy('eventos:lista_equipos')

    def form_valid(self, form):
        try:
            equipo = EquipoService.crear(
                nombre=form.cleaned_data['nombre'],
                deporte_id=form.cleaned_data['deporte'].id,
                ciudad=form.cleaned_data['ciudad'],
                sigla=form.cleaned_data.get('sigla'),
                entrenador=form.cleaned_data.get('entrenador'),
                activo=form.cleaned_data.get('activo', True),
                descripcion=form.cleaned_data.get('descripcion'),
            )
            messages.success(self.request, f'Equipo "{equipo.nombre}" creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return self.form_invalid(form)


class EquipoDetailView(DetailView):
    """Vista para ver detalles de un equipo, sus miembros e inscripciones"""
    model = Equipo
    template_name = 'eventos/detalle_equipo.html'
    context_object_name = 'equipo'

    def get_object(self):
        equipo = EquipoService.obtener_por_id(self.kwargs.get('pk'))
        if not equipo:
            messages.error(self.request, 'Equipo no encontrado.')
            return None
        return equipo

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['miembros'] = ParticipanteService.obtener_por_equipo(self.object.id)
            context['inscripciones'] = InscripcionService.obtener_por_equipo(self.object.id)
            context['form_miembro'] = EquipoMiembroForm()
        return context


class EquipoUpdateView(UpdateView):
    """Vista para editar un equipo o club existente"""
    model = Equipo
    form_class = EquipoForm
    template_name = 'eventos/crear_equipo.html'

    def get_object(self):
        equipo = EquipoService.obtener_por_id(self.kwargs.get('pk'))
        if not equipo:
            messages.error(self.request, 'Equipo no encontrado.')
            return None
        return equipo

    def form_valid(self, form):
        try:
            equipo = EquipoService.actualizar(
                equipo_id=self.kwargs.get('pk'),
                nombre=form.cleaned_data.get('nombre'),
                sigla=form.cleaned_data.get('sigla'),
                actualizar_sigla=True,
                deporte_id=form.cleaned_data['deporte'].id,
                ciudad=form.cleaned_data.get('ciudad'),
                entrenador=form.cleaned_data.get('entrenador'),
                actualizar_entrenador=True,
                activo=form.cleaned_data.get('activo'),
                descripcion=form.cleaned_data.get('descripcion'),
                actualizar_descripcion=True,
            )
            messages.success(self.request, 'Equipo actualizado exitosamente.')
            return redirect('eventos:detalle_equipo', pk=equipo.pk)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return self.form_invalid(form)


class EquipoDeleteView(DeleteView):
    """Vista para confirmar y eliminar un equipo validando reglas en el servicio"""
    model = Equipo
    template_name = 'eventos/eliminar_equipo.html'
    context_object_name = 'equipo'

    def get_object(self):
        return EquipoService.obtener_por_id(self.kwargs.get('pk'))

    def form_valid(self, form):
        equipo = self.object
        if not equipo:
            messages.error(self.request, 'Equipo no encontrado.')
            return redirect('eventos:lista_equipos')
        try:
            EquipoService.eliminar(equipo.pk)
            messages.success(self.request, 'Equipo eliminado exitosamente.')
            return redirect('eventos:lista_equipos')
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return redirect('eventos:detalle_equipo', pk=equipo.pk)


@require_POST
def equipo_agregar_miembro(request, pk):
    """Acción rápida para afiliar un participante al equipo desde su detalle"""
    participante_id = _parse_optional_int((request.POST.get('participante') or '').strip())
    if not participante_id:
        messages.error(request, 'Seleccione un participante válido para afiliar al equipo.')
        return redirect('eventos:detalle_equipo', pk=pk)

    try:
        participante = EquipoService.agregar_miembro(pk, participante_id)
        messages.success(
            request,
            f'Participante "{participante.nombre_completo}" afiliado al equipo exitosamente.'
        )
    except ValidationError as e:
        messages.error(request, _mensaje_error(e))
    return redirect('eventos:detalle_equipo', pk=pk)


@require_POST
def equipo_remover_miembro(request, pk, participante_id):
    """Acción rápida para desvincular un participante del equipo"""
    try:
        participante = EquipoService.remover_miembro(pk, participante_id)
        messages.success(
            request,
            f'Participante "{participante.nombre_completo}" removido del equipo.'
        )
    except ValidationError as e:
        messages.error(request, _mensaje_error(e))
    return redirect('eventos:detalle_equipo', pk=pk)


# ==================== VISTAS PARA ÁRBITROS / JUECES ====================

class ArbitroListView(ListView):
    """Vista para listar y filtrar árbitros o jueces deportivos"""
    model = Arbitro
    template_name = 'eventos/lista_arbitros.html'
    context_object_name = 'arbitros'

    def get_queryset(self):
        deporte_id = _parse_optional_int(self.request.GET.get('deporte', '').strip())
        nivel = self.request.GET.get('nivel', '').strip() or None
        disponible = _parse_optional_bool(self.request.GET.get('disponible', '').strip())
        return ArbitroService.obtener_filtrados(
            deporte_id=deporte_id,
            nivel=nivel,
            disponible=disponible,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['deportes_filtro'] = DeporteService.obtener_todos()
        context['niveles_filtro'] = Arbitro.NIVELES
        context['filtro_deporte'] = self.request.GET.get('deporte', '')
        context['filtro_nivel'] = self.request.GET.get('nivel', '')
        context['filtro_disponible'] = self.request.GET.get('disponible', '')
        return context


class ArbitroCreateView(CreateView):
    """Vista para registrar un nuevo árbitro o juez"""
    model = Arbitro
    form_class = ArbitroForm
    template_name = 'eventos/crear_arbitro.html'
    success_url = reverse_lazy('eventos:lista_arbitros')

    def form_valid(self, form):
        try:
            arbitro = ArbitroService.crear(
                nombre=form.cleaned_data['nombre'],
                apellido=form.cleaned_data['apellido'],
                email=form.cleaned_data['email'],
                licencia=form.cleaned_data['licencia'],
                deporte_id=form.cleaned_data['deporte'].id,
                nivel=form.cleaned_data['nivel'],
                telefono=form.cleaned_data.get('telefono'),
                disponible=form.cleaned_data.get('disponible', True),
                observaciones=form.cleaned_data.get('observaciones'),
            )
            messages.success(
                self.request,
                f'Árbitro "{arbitro.nombre_completo}" registrado exitosamente.'
            )
            return redirect(self.success_url)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return self.form_invalid(form)


class ArbitroDetailView(DetailView):
    """Vista para ver el detalle de un árbitro y sus eventos asignados"""
    model = Arbitro
    template_name = 'eventos/detalle_arbitro.html'
    context_object_name = 'arbitro'

    def get_object(self):
        arbitro = ArbitroService.obtener_por_id(self.kwargs.get('pk'))
        if not arbitro:
            messages.error(self.request, 'Árbitro no encontrado.')
            return None
        return arbitro

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['asignaciones'] = AsignacionArbitroService.obtener_por_arbitro(self.object.id)
        return context


class ArbitroUpdateView(UpdateView):
    """Vista para editar un árbitro existente"""
    model = Arbitro
    form_class = ArbitroForm
    template_name = 'eventos/crear_arbitro.html'

    def get_object(self):
        arbitro = ArbitroService.obtener_por_id(self.kwargs.get('pk'))
        if not arbitro:
            messages.error(self.request, 'Árbitro no encontrado.')
            return None
        return arbitro

    def form_valid(self, form):
        try:
            arbitro = ArbitroService.actualizar(
                arbitro_id=self.kwargs.get('pk'),
                nombre=form.cleaned_data.get('nombre'),
                apellido=form.cleaned_data.get('apellido'),
                email=form.cleaned_data.get('email'),
                telefono=form.cleaned_data.get('telefono'),
                actualizar_telefono=True,
                licencia=form.cleaned_data.get('licencia'),
                nivel=form.cleaned_data.get('nivel'),
                deporte_id=form.cleaned_data['deporte'].id,
                disponible=form.cleaned_data.get('disponible'),
                observaciones=form.cleaned_data.get('observaciones'),
                actualizar_observaciones=True,
            )
            messages.success(self.request, 'Árbitro actualizado exitosamente.')
            return redirect('eventos:detalle_arbitro', pk=arbitro.pk)
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return self.form_invalid(form)


class ArbitroDeleteView(DeleteView):
    """Vista para confirmar y eliminar un árbitro validando reglas en el servicio"""
    model = Arbitro
    template_name = 'eventos/eliminar_arbitro.html'
    context_object_name = 'arbitro'

    def get_object(self):
        return ArbitroService.obtener_por_id(self.kwargs.get('pk'))

    def form_valid(self, form):
        arbitro = self.object
        if not arbitro:
            messages.error(self.request, 'Árbitro no encontrado.')
            return redirect('eventos:lista_arbitros')
        try:
            ArbitroService.eliminar(arbitro.pk)
            messages.success(self.request, 'Árbitro eliminado exitosamente.')
            return redirect('eventos:lista_arbitros')
        except ValidationError as e:
            messages.error(self.request, _mensaje_error(e))
            return redirect('eventos:detalle_arbitro', pk=arbitro.pk)


@require_POST
def evento_asignar_arbitro(request, pk):
    """Acción rápida para asignar un árbitro o juez a un evento desde su detalle"""
    arbitro_id = _parse_optional_int((request.POST.get('arbitro') or '').strip())
    if not arbitro_id:
        messages.error(request, 'Seleccione un árbitro válido para asignar al evento.')
        return redirect('eventos:detalle_evento', pk=pk)

    rol = (request.POST.get('rol') or '').strip() or EventoArbitro.ROL_PRINCIPAL
    observaciones = request.POST.get('observaciones')
    try:
        asignacion = AsignacionArbitroService.asignar(
            evento_id=pk,
            arbitro_id=arbitro_id,
            rol=rol,
            observaciones=observaciones,
        )
        messages.success(
            request,
            f'Árbitro "{asignacion.arbitro.nombre_completo}" asignado como '
            f'"{asignacion.get_rol_display()}".'
        )
    except ValidationError as e:
        messages.error(request, _mensaje_error(e))
    return redirect('eventos:detalle_evento', pk=pk)


@require_POST
def evento_remover_arbitro(request, pk, asignacion_id):
    """Acción rápida para remover una asignación arbitral de un evento"""
    try:
        AsignacionArbitroService.remover(pk, asignacion_id)
        messages.success(request, 'Árbitro removido del evento exitosamente.')
    except ValidationError as e:
        messages.error(request, _mensaje_error(e))
    return redirect('eventos:detalle_evento', pk=pk)


# ==================== VISTA PRINCIPAL ====================

def home(request):
    """Vista principal del sistema"""
    context = {
        'total_deportes': DeporteService.obtener_todos().count(),
        'total_eventos': EventoService.obtener_todos().count(),
        'total_participantes': ParticipanteService.obtener_todos().count(),
        'total_inscripciones_activas': InscripcionService.contar_activas_totales(),
        'total_sedes_disponibles': SedeService.contar_disponibles(),
        'total_equipos_activos': EquipoService.contar_activos(),
        'total_arbitros_disponibles': ArbitroService.contar_disponibles(),
        'eventos_futuros': EventoService.obtener_futuros()[:5],
    }
    return render(request, 'eventos/home.html', context)
