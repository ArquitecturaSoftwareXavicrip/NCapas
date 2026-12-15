from django import forms
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.utils import timezone
from .models import Deporte, Evento, Participante, EventoParticipante, Sede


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
        fields = ['nombre', 'apellido', 'email', 'telefono']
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
            })
        }
        labels = {
            'nombre': 'Nombre',
            'apellido': 'Apellido',
            'email': 'Email',
            'telefono': 'Teléfono'
        }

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
        fields = ['evento', 'participante', 'numero_inscripcion', 'estado', 'observaciones']
        widgets = {
            'evento': forms.Select(attrs={'class': 'form-select'}),
            'participante': forms.Select(attrs={'class': 'form-select'}),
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
            'numero_inscripcion': 'Número de Inscripción',
            'estado': 'Estado',
            'observaciones': 'Observaciones',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['evento'].queryset = Evento.objects.filter(pk=self.instance.evento_id).select_related('deporte')
            self.fields['participante'].queryset = Participante.objects.filter(pk=self.instance.participante_id)
            self.fields['evento'].disabled = True
            self.fields['participante'].disabled = True
            self.fields['estado'].choices = EventoParticipante.ESTADOS
        else:
            self.fields['evento'].queryset = Evento.objects.filter(
                fecha__gte=timezone.now()
            ).select_related('deporte').order_by('fecha')
            self.fields['participante'].queryset = Participante.objects.all().order_by('apellido', 'nombre')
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

