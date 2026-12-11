from django.views.generic import ListView, DetailView
from .models import Publicacion


class InicioView(ListView):
    model = Publicacion
    template_name = "inicio.html"
    context_object_name = "publicaciones"
    ordering = ["-fecha"]


class DetalleView(DetailView):
    model = Publicacion
    template_name = "detalle.html"
    context_object_name = "publicacion"