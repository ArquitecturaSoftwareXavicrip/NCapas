"""Formularios: solo revisan el formato de la entrada. Las reglas están en la capa de Negocio."""
from django import forms


def _texto(etiqueta, ayuda, largo, obligatorio=True):
    return forms.CharField(
        label=etiqueta, max_length=largo, required=obligatorio,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': ayuda}),
    )


def _area(etiqueta, ayuda):
    return forms.CharField(
        label=etiqueta, required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': ayuda}),
    )


class DeporteForm(forms.Form):
    nombre = _texto('Nombre del Deporte', 'Ingrese el nombre del deporte', 100)
    descripcion = _area('Descripción', 'Ingrese una descripción del deporte (opcional)')


class ParticipanteForm(forms.Form):
    nombre = _texto('Nombre', 'Ingrese el nombre', 100)
    apellido = _texto('Apellido', 'Ingrese el apellido', 100)
    email = forms.EmailField(
        label='Email', max_length=254,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ejemplo@correo.com'}),
    )
    telefono = _texto('Teléfono', 'Ingrese el teléfono (opcional)', 20, obligatorio=False)


class EventoForm(forms.Form):
    nombre = _texto('Nombre del Evento', 'Ingrese el nombre del evento', 200)
    deporte = forms.TypedChoiceField(
        label='Deporte', coerce=int, widget=forms.Select(attrs={'class': 'form-control'}),
    )
    fecha = forms.DateTimeField(
        label='Fecha y Hora',
        widget=forms.DateTimeInput(
            attrs={'class': 'form-control', 'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'
        ),
    )
    lugar = _texto('Lugar', 'Ingrese el lugar del evento', 200)
    descripcion = _area('Descripción', 'Ingrese una descripción del evento (opcional)')

    def __init__(self, *args, deportes=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['deporte'].choices = [('', '---------')] + [(d.pk, d.nombre) for d in deportes]
