"""Django busca los modelos en este archivo. Están definidos en la capa de Acceso a Datos."""
from .datos.models import Deporte, Evento, EventoParticipante, Participante

__all__ = ['Deporte', 'Evento', 'EventoParticipante', 'Participante']
