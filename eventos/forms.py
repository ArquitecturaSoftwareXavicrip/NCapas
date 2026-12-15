from django import forms
from django.core.exceptions import ValidationError
from django.db.models import Q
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


class DeporteForm(forms.ModelForm):
    """Formulario para crear y editar Deportes"""

    class Meta:
        model = Deporte
        fields = ['nombre', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el nombre del deporte'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Ingrese una descripción del deporte (opcional)'
            })
        }
        labels = {
            'nombre': 'Nombre del Deporte',
            'descripcion': 'Descripción'
        }

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        if nombre:
            nombre = nombre.strip()
            if not nombre:
                raise ValidationError("El nombre no puede estar vacío")
        return nombre


class ParticipanteForm(forms.ModelForm):
    """Formulario para crear y editar Participantes"""

    class Meta:
        model = Participante
        fields = ['nombre', 'apellido', 'email', 'telefono', 'equipo']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el nombre'
            }),
            'apellido': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el apellido'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'ejemplo@correo.com'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el teléfono (opcional)'
            }),
            'equipo': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'nombre': 'Nombre',
            'apellido': 'Apellido',
            'email': 'Email',
            'telefono': 'Teléfono',
            'equipo': 'Equipo / Club (Opcional)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['equipo'].required = False
        self.fields['equipo'].empty_label = 'Sin equipo'
        if self.instance and self.instance.pk and self.instance.equipo_id:
            self.fields['equipo'].queryset = Equipo.objects.filter(
                Q(activo=True) | Q(pk=self.instance.equipo_id)
            ).select_related('deporte').order_by('nombre')
        else:
            self.fields['equipo'].queryset = Equipo.objects.filter(
                activo=True
            ).select_related('deporte').order_by('nombre')

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        if nombre:
            nombre = nombre.strip()
            if not nombre:
                raise ValidationError("El nombre no puede estar vacío")
        return nombre

    def clean_apellido(self):
        apellido = self.cleaned_data.get('apellido')
        if apellido:
            apellido = apellido.strip()
            if not apellido:
                raise ValidationError("El apellido no puede estar vacío")
        return apellido

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            email = email.strip().lower()
        return email


class EventoForm(forms.ModelForm):
    """Formulario para crear y editar Eventos"""

    class Meta:
        model = Evento
        fields = ['nombre', 'deporte', 'sede', 'fecha', 'lugar', 'cupo_maximo', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el nombre del evento'
            }),
            'deporte': forms.Select(attrs={
                'class': 'form-control'
            }),
            'sede': forms.Select(attrs={
                'class': 'form-select'
            }),
            'fecha': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={
                    'class': 'form-control',
                    'type': 'datetime-local'
                }
            ),
            'lugar': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el lugar (opcional si selecciona una sede)'
            }),
            'cupo_maximo': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'Opcional (dejar vacío para sin límite)'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Ingrese una descripción del evento (opcional)'
            })
        }
        labels = {
            'nombre': 'Nombre del Evento',
            'deporte': 'Deporte',
            'sede': 'Sede / Escenario Deportivo',
            'fecha': 'Fecha y Hora',
            'lugar': 'Lugar',
            'cupo_maximo': 'Cupo Máximo',
            'descripcion': 'Descripción'
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['deporte'].queryset = Deporte.objects.all().order_by('nombre')
        self.fields['sede'].required = False
        self.fields['sede'].empty_label = 'Sin sede asignada'
        if self.instance and self.instance.pk and self.instance.sede_id:
            self.fields['sede'].queryset = Sede.objects.filter(
                Q(disponible=True) | Q(pk=self.instance.sede_id)
            ).order_by('nombre')
        else:
            self.fields['sede'].queryset = Sede.objects.filter(disponible=True).order_by('nombre')
        self.fields['lugar'].required = False
        self.fields['fecha'].input_formats = ['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M']

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        if nombre:
            nombre = nombre.strip()
            if not nombre:
                raise ValidationError("El nombre no puede estar vacío")
        return nombre

    def clean_lugar(self):
        lugar = self.cleaned_data.get('lugar')
        if lugar is not None:
            lugar = lugar.strip()
        return lugar

    def clean_fecha(self):
        fecha = self.cleaned_data.get('fecha')
        if fecha:
            # Validar que la fecha no sea en el pasado
            if fecha < timezone.now():
                raise ValidationError("No se pueden crear eventos en el pasado")
        return fecha

    def clean_cupo_maximo(self):
        cupo_maximo = self.cleaned_data.get('cupo_maximo')
        if cupo_maximo is not None and cupo_maximo < 1:
            raise ValidationError("El cupo máximo debe ser mayor o igual a 1")
        return cupo_maximo

    def clean(self):
        cleaned_data = super().clean()
        lugar = (cleaned_data.get('lugar') or '').strip()
        sede = cleaned_data.get('sede')
        if not lugar and not sede:
            self.add_error('lugar', "Debe indicar un lugar o seleccionar una sede")
        return cleaned_data


class SedeForm(forms.ModelForm):
    """Formulario para crear y editar Sedes / Escenarios Deportivos"""

    class Meta:
        model = Sede
        fields = ['nombre', 'tipo', 'ciudad', 'direccion', 'capacidad', 'disponible', 'observaciones']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Estadio Olímpico Atahualpa'
            }),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'ciudad': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Quito'
            }),
            'direccion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Dirección del escenario deportivo'
            }),
            'capacidad': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'Opcional (dejar vacío para sin límite)'
            }),
            'disponible': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'observaciones': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Observaciones opcionales'
            }),
        }
        labels = {
            'nombre': 'Nombre de la Sede',
            'tipo': 'Tipo de Escenario',
            'ciudad': 'Ciudad',
            'direccion': 'Dirección',
            'capacidad': 'Capacidad Máxima',
            'disponible': 'Disponible para nuevos eventos',
            'observaciones': 'Observaciones',
        }

    def validate_unique(self):
        # La unicidad insensible a mayúsculas se valida en SedeService.
        pass

    def clean_nombre(self):
        nombre = (self.cleaned_data.get('nombre') or '').strip()
        if not nombre:
            raise ValidationError("El nombre de la sede no puede estar vacío")
        return nombre

    def clean_ciudad(self):
        ciudad = (self.cleaned_data.get('ciudad') or '').strip()
        if not ciudad:
            raise ValidationError("La ciudad no puede estar vacía")
        return ciudad

    def clean_direccion(self):
        direccion = (self.cleaned_data.get('direccion') or '').strip()
        if not direccion:
            raise ValidationError("La dirección no puede estar vacía")
        return direccion

    def clean_capacidad(self):
        capacidad = self.cleaned_data.get('capacidad')
        if capacidad is not None and capacidad < 1:
            raise ValidationError("La capacidad de la sede debe ser mayor o igual a 1")
        return capacidad

    def clean_observaciones(self):
        obs = self.cleaned_data.get('observaciones')
        return obs.strip() if obs is not None else obs


class InscripcionForm(forms.ModelForm):
    """Formulario para crear y editar Inscripciones"""

    class Meta:
        model = EventoParticipante
        fields = [
            'evento',
            'participante',
            'categoria',
            'equipo',
            'numero_inscripcion',
            'estado',
            'observaciones',
        ]
        widgets = {
            'evento': forms.Select(attrs={'class': 'form-select'}),
            'participante': forms.Select(attrs={'class': 'form-select'}),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'equipo': forms.Select(attrs={'class': 'form-select'}),
            'numero_inscripcion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Opcional (se genera automáticamente si se omite)'
            }),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'observaciones': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Observaciones opcionales'
            }),
        }
        labels = {
            'evento': 'Evento',
            'participante': 'Participante',
            'categoria': 'Categoría (Opcional)',
            'equipo': 'Equipo / Club (Opcional)',
            'numero_inscripcion': 'Número de Inscripción',
            'estado': 'Estado',
            'observaciones': 'Observaciones',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['categoria'].required = False
        self.fields['categoria'].empty_label = 'Sin categoría'
        self.fields['equipo'].required = False
        self.fields['equipo'].empty_label = 'Sin equipo (Individual)'
        if self.instance and self.instance.pk:
            self.fields['evento'].queryset = Evento.objects.filter(pk=self.instance.evento_id).select_related('deporte')
            self.fields['participante'].queryset = Participante.objects.filter(pk=self.instance.participante_id)
            self.fields['categoria'].queryset = CategoriaEvento.objects.filter(
                evento_id=self.instance.evento_id
            ).order_by('nombre')
            if self.instance.equipo_id:
                filtro_equipo = Q(activo=True) | Q(pk=self.instance.equipo_id)
            else:
                filtro_equipo = Q(activo=True)
            self.fields['equipo'].queryset = Equipo.objects.filter(
                deporte_id=self.instance.evento.deporte_id
            ).filter(filtro_equipo).select_related('deporte').order_by('nombre')
            self.fields['evento'].disabled = True
            self.fields['participante'].disabled = True
            self.fields['estado'].choices = EventoParticipante.ESTADOS
        else:
            self.fields['evento'].queryset = Evento.objects.filter(
                fecha__gte=timezone.now()
            ).select_related('deporte').order_by('fecha')
            self.fields['participante'].queryset = Participante.objects.all().order_by('apellido', 'nombre')
            self.fields['categoria'].queryset = CategoriaEvento.objects.filter(
                evento__fecha__gte=timezone.now()
            ).select_related('evento').order_by('evento__fecha', 'nombre')
            self.fields['equipo'].queryset = Equipo.objects.filter(
                activo=True
            ).select_related('deporte').order_by('nombre')
            self.fields['estado'].choices = [
                (EventoParticipante.ESTADO_CONFIRMADA, 'Confirmada'),
                (EventoParticipante.ESTADO_PENDIENTE, 'Pendiente'),
            ]
            self.fields['estado'].initial = EventoParticipante.ESTADO_CONFIRMADA

    def validate_unique(self):
        # La unicidad de (evento, participante) y numero_inscripcion se valida
        # en InscripcionService para permitir reactivar inscripciones canceladas.
        pass

    def clean_numero_inscripcion(self):
        numero = self.cleaned_data.get('numero_inscripcion')
        if numero is not None:
            numero = numero.strip()
        return numero

    def clean_observaciones(self):
        observaciones = self.cleaned_data.get('observaciones')
        if observaciones is not None:
            observaciones = observaciones.strip()
        return observaciones


class InscripcionRapidaForm(forms.Form):
    """Formulario rápido para inscribir un participante desde el detalle del evento"""
    participante = forms.ModelChoiceField(
        queryset=Participante.objects.all().order_by('apellido', 'nombre'),
        empty_label='Seleccione un participante',
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Participante',
    )
    categoria = forms.ModelChoiceField(
        queryset=CategoriaEvento.objects.none(),
        required=False,
        empty_label='Sin categoría',
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Categoría',
    )
    equipo = forms.ModelChoiceField(
        queryset=Equipo.objects.none(),
        required=False,
        empty_label='Sin equipo (Individual)',
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Equipo',
    )
    numero_inscripcion = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Opcional (se genera automáticamente)'
        }),
        label='Número de Inscripción',
    )
    observaciones = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Observaciones opcionales'
        }),
        label='Observaciones',
    )

    def __init__(self, *args, evento_id=None, deporte_id=None, **kwargs):
        super().__init__(*args, **kwargs)
        if evento_id is not None:
            self.fields['categoria'].queryset = CategoriaEvento.objects.filter(
                evento_id=evento_id
            ).order_by('nombre')
        if deporte_id is not None:
            self.fields['equipo'].queryset = Equipo.objects.filter(
                activo=True,
                deporte_id=deporte_id,
            ).order_by('nombre')
        else:
            self.fields['categoria'].queryset = CategoriaEvento.objects.none()

    def clean_numero_inscripcion(self):
        numero = self.cleaned_data.get('numero_inscripcion')
        if numero is not None:
            numero = numero.strip()
        return numero

    def clean_observaciones(self):
        observaciones = self.cleaned_data.get('observaciones')
        if observaciones is not None:
            observaciones = observaciones.strip()
        return observaciones


class CategoriaEventoForm(forms.ModelForm):
    """Formulario para crear y editar Categorías de Evento"""

    class Meta:
        model = CategoriaEvento
        fields = [
            'evento',
            'nombre',
            'genero',
            'edad_minima',
            'edad_maxima',
            'cupo_maximo',
            'descripcion',
        ]
        widgets = {
            'evento': forms.Select(attrs={'class': 'form-select'}),
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Sub-18 Masculino, Libre, Élite'
            }),
            'genero': forms.Select(attrs={'class': 'form-select'}),
            'edad_minima': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'Opcional'
            }),
            'edad_maxima': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'Opcional'
            }),
            'cupo_maximo': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'Opcional (dejar vacío para sin límite)'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Descripción o criterios de la categoría (opcional)'
            }),
        }
        labels = {
            'evento': 'Evento',
            'nombre': 'Nombre de la Categoría',
            'genero': 'Género',
            'edad_minima': 'Edad Mínima',
            'edad_maxima': 'Edad Máxima',
            'cupo_maximo': 'Cupo Máximo',
            'descripcion': 'Descripción',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['evento'].queryset = Evento.objects.filter(
                pk=self.instance.evento_id
            ).select_related('deporte')
            self.fields['evento'].disabled = True
        else:
            self.fields['evento'].queryset = Evento.objects.filter(
                fecha__gte=timezone.now()
            ).select_related('deporte').order_by('fecha')

    def validate_unique(self):
        # La unicidad insensible a mayúsculas se valida en CategoriaEventoService.
        pass

    def clean_nombre(self):
        nombre = (self.cleaned_data.get('nombre') or '').strip()
        if not nombre:
            raise ValidationError("El nombre de la categoría no puede estar vacío")
        return nombre

    def clean_edad_minima(self):
        edad_min = self.cleaned_data.get('edad_minima')
        if edad_min is not None and edad_min < 1:
            raise ValidationError("La edad mínima debe ser mayor o igual a 1")
        return edad_min

    def clean_edad_maxima(self):
        edad_max = self.cleaned_data.get('edad_maxima')
        if edad_max is not None and edad_max < 1:
            raise ValidationError("La edad máxima debe ser mayor o igual a 1")
        return edad_max

    def clean_cupo_maximo(self):
        cupo = self.cleaned_data.get('cupo_maximo')
        if cupo is not None and cupo < 1:
            raise ValidationError("El cupo máximo de la categoría debe ser mayor o igual a 1")
        return cupo

    def clean_descripcion(self):
        desc = self.cleaned_data.get('descripcion')
        return desc.strip() if desc is not None else desc

    def clean(self):
        cleaned_data = super().clean()
        edad_min = cleaned_data.get('edad_minima')
        edad_max = cleaned_data.get('edad_maxima')
        if edad_min is not None and edad_max is not None and edad_max < edad_min:
            raise ValidationError(
                "La edad máxima no puede ser menor que la edad mínima"
            )
        return cleaned_data


class EquipoForm(forms.ModelForm):
    """Formulario para crear y editar Equipos / Clubes"""

    class Meta:
        model = Equipo
        fields = [
            'nombre',
            'sigla',
            'deporte',
            'ciudad',
            'entrenador',
            'activo',
            'descripcion',
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Club Deportivo Los Cóndores'
            }),
            'sigla': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: LDC (opcional)'
            }),
            'deporte': forms.Select(attrs={'class': 'form-select'}),
            'ciudad': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Quito'
            }),
            'entrenador': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del entrenador o delegado (opcional)'
            }),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Reseña o información adicional del equipo (opcional)'
            }),
        }
        labels = {
            'nombre': 'Nombre del Equipo / Club',
            'sigla': 'Sigla',
            'deporte': 'Deporte',
            'ciudad': 'Ciudad',
            'entrenador': 'Entrenador / Representante',
            'activo': 'Equipo activo para afiliaciones e inscripciones',
            'descripcion': 'Descripción',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['deporte'].queryset = Deporte.objects.all().order_by('nombre')

    def validate_unique(self):
        # La unicidad insensible a mayúsculas se valida en EquipoService.
        pass

    def clean_nombre(self):
        nombre = (self.cleaned_data.get('nombre') or '').strip()
        if not nombre:
            raise ValidationError("El nombre del equipo no puede estar vacío")
        return nombre

    def clean_ciudad(self):
        ciudad = (self.cleaned_data.get('ciudad') or '').strip()
        if not ciudad:
            raise ValidationError("La ciudad del equipo no puede estar vacía")
        return ciudad

    def clean_sigla(self):
        sigla = (self.cleaned_data.get('sigla') or '').strip().upper()
        if len(sigla) > 15:
            raise ValidationError("La sigla del equipo no puede superar los 15 caracteres")
        return sigla

    def clean_entrenador(self):
        entrenador = self.cleaned_data.get('entrenador')
        return entrenador.strip() if entrenador is not None else entrenador

    def clean_descripcion(self):
        descripcion = self.cleaned_data.get('descripcion')
        return descripcion.strip() if descripcion is not None else descripcion


class EquipoMiembroForm(forms.Form):
    """Formulario rápido para afiliar un participante libre a un equipo"""
    participante = forms.ModelChoiceField(
        queryset=Participante.objects.filter(equipo__isnull=True).order_by('apellido', 'nombre'),
        empty_label='Seleccione un participante',
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Participante',
    )


class ArbitroForm(forms.ModelForm):
    """Formulario para crear y editar Árbitros / Jueces"""

    class Meta:
        model = Arbitro
        fields = [
            'nombre',
            'apellido',
            'email',
            'telefono',
            'licencia',
            'nivel',
            'deporte',
            'disponible',
            'observaciones',
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombres del árbitro o juez'
            }),
            'apellido': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Apellidos del árbitro o juez'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'arbitro@correo.com'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Teléfono (opcional)'
            }),
            'licencia': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: ARB-2026-001'
            }),
            'nivel': forms.Select(attrs={'class': 'form-select'}),
            'deporte': forms.Select(attrs={'class': 'form-select'}),
            'disponible': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'observaciones': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Observaciones o certificaciones adicionales (opcional)'
            }),
        }
        labels = {
            'nombre': 'Nombre',
            'apellido': 'Apellido',
            'email': 'Email',
            'telefono': 'Teléfono',
            'licencia': 'Número de Licencia',
            'nivel': 'Nivel de Certificación',
            'deporte': 'Deporte',
            'disponible': 'Disponible para asignaciones',
            'observaciones': 'Observaciones',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['deporte'].queryset = Deporte.objects.all().order_by('nombre')

    def validate_unique(self):
        # La unicidad insensible a mayúsculas de email y licencia se valida en ArbitroService.
        pass

    def clean_nombre(self):
        nombre = (self.cleaned_data.get('nombre') or '').strip()
        if not nombre:
            raise ValidationError("El nombre del árbitro no puede estar vacío")
        return nombre

    def clean_apellido(self):
        apellido = (self.cleaned_data.get('apellido') or '').strip()
        if not apellido:
            raise ValidationError("El apellido del árbitro no puede estar vacío")
        return apellido

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip().lower()
        if not email:
            raise ValidationError("El email del árbitro es obligatorio")
        return email

    def clean_licencia(self):
        licencia = (self.cleaned_data.get('licencia') or '').strip().upper()
        if not licencia:
            raise ValidationError("El número de licencia no puede estar vacío")
        if len(licencia) > 50:
            raise ValidationError("La licencia no puede superar los 50 caracteres")
        return licencia

    def clean_telefono(self):
        telefono = self.cleaned_data.get('telefono')
        return telefono.strip() if telefono is not None else telefono

    def clean_observaciones(self):
        observaciones = self.cleaned_data.get('observaciones')
        return observaciones.strip() if observaciones is not None else observaciones


class AsignacionArbitroForm(forms.Form):
    """Formulario rápido para asignar un árbitro a un evento deportivo"""
    arbitro = forms.ModelChoiceField(
        queryset=Arbitro.objects.none(),
        empty_label='Seleccione un árbitro disponible',
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Árbitro / Juez',
    )
    rol = forms.ChoiceField(
        choices=EventoArbitro.ROLES,
        initial=EventoArbitro.ROL_PRINCIPAL,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Rol en el Evento',
    )
    observaciones = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Observaciones opcionales'
        }),
        label='Observaciones',
    )

    def __init__(self, *args, deporte_id=None, **kwargs):
        super().__init__(*args, **kwargs)
        if deporte_id is not None:
            self.fields['arbitro'].queryset = Arbitro.objects.filter(
                disponible=True,
                deporte_id=deporte_id,
            ).order_by('apellido', 'nombre')
        else:
            self.fields['arbitro'].queryset = Arbitro.objects.none()

    def clean_observaciones(self):
        observaciones = self.cleaned_data.get('observaciones')
        return observaciones.strip() if observaciones is not None else observaciones

