"""Formularios para calendario y programación de encuentros."""
from django import forms

from .forms import _area, _texto


class EncuentroForm(forms.Form):
    evento = forms.TypedChoiceField(
        label='Evento',
        coerce=int,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    fecha = forms.DateField(
        label='Fecha',
        widget=forms.DateInput(
            attrs={'class': 'form-control', 'type': 'date'},
            format='%Y-%m-%d',
        ),
    )
    hora = forms.TimeField(
        label='Hora',
        widget=forms.TimeInput(
            attrs={'class': 'form-control', 'type': 'time'},
            format='%H:%M',
        ),
    )
    lugar = _texto('Lugar', 'Ingrese el lugar del encuentro', 200)
    descripcion = _area('Descripción', 'Ingrese una descripción o notas del encuentro (opcional)')

    def __init__(self, *args, eventos=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['evento'].choices = [('', '---------')] + [
            (e.pk, f'{e.nombre} ({e.deporte.nombre})') for e in eventos
        ]
