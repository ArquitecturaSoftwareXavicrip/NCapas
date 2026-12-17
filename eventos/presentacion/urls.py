from django.urls import path
from . import views
from . import vistas_calendario

app_name = 'eventos'

urlpatterns = [
    # Home
    path('', views.home, name='home'),

    # Deportes
    path('deportes/', views.DeporteListView.as_view(), name='lista_deportes'),
    path('deportes/crear/', views.DeporteFormView.as_view(), name='crear_deporte'),
    path('deportes/<int:pk>/', views.DeporteDetailView.as_view(), name='detalle_deporte'),
    path('deportes/<int:pk>/editar/', views.DeporteFormView.as_view(), name='editar_deporte'),
    path('deportes/<int:pk>/eliminar/', views.DeporteDeleteView.as_view(), name='eliminar_deporte'),

    # Participantes
    path('participantes/', views.ParticipanteListView.as_view(), name='lista_participantes'),
    path('participantes/crear/', views.ParticipanteFormView.as_view(), name='crear_participante'),
    path('participantes/<int:pk>/', views.ParticipanteDetailView.as_view(), name='detalle_participante'),
    path('participantes/<int:pk>/editar/', views.ParticipanteFormView.as_view(), name='editar_participante'),
    path('participantes/<int:pk>/eliminar/', views.ParticipanteDeleteView.as_view(), name='eliminar_participante'),

    # Eventos
    path('eventos/', views.EventoListView.as_view(), name='lista_eventos'),
    path('eventos/crear/', views.EventoFormView.as_view(), name='crear_evento'),
    path('eventos/<int:pk>/', views.EventoDetailView.as_view(), name='detalle_evento'),
    path('eventos/<int:pk>/editar/', views.EventoFormView.as_view(), name='editar_evento'),
    path('eventos/<int:pk>/eliminar/', views.EventoDeleteView.as_view(), name='eliminar_evento'),

    # Calendario y encuentros
    path('calendario/', vistas_calendario.EncuentroListView.as_view(), name='lista_encuentros'),
    path('calendario/crear/', vistas_calendario.EncuentroFormView.as_view(), name='crear_encuentro'),
    path('calendario/<int:pk>/', vistas_calendario.EncuentroDetailView.as_view(), name='detalle_encuentro'),
    path('calendario/<int:pk>/editar/', vistas_calendario.EncuentroFormView.as_view(), name='editar_encuentro'),
    path('calendario/<int:pk>/eliminar/', vistas_calendario.EncuentroDeleteView.as_view(), name='eliminar_encuentro'),
]

