from django.db import models

from .models import Evento


class Encuentro(models.Model):
    """Modelo para representar un encuentro programado dentro de un evento deportivo"""
    evento = models.ForeignKey(
        Evento,
        on_delete=models.CASCADE,
        related_name='encuentros',
        verbose_name="Evento",
    )
    fecha = models.DateField(verbose_name="Fecha")
    hora = models.TimeField(verbose_name="Hora")
    lugar = models.CharField(max_length=200, verbose_name="Lugar")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Encuentro"
        verbose_name_plural = "Encuentros"
        ordering = ['fecha', 'hora']

    def __str__(self):
        return f"{self.evento.nombre} - {self.fecha:%d/%m/%Y} {self.hora:%H:%M} ({self.lugar})"
