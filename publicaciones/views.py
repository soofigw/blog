from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy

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


class CrearPublicacionView(LoginRequiredMixin, CreateView):
    model = Publicacion
    template_name = "crear.html"
    fields = ["titulo", "contenido"]
    login_url = reverse_lazy("admin:login")

    def form_valid(self, form):
        form.instance.autor = self.request.user
        return super().form_valid(form)


class EditarPublicacionView(LoginRequiredMixin, UpdateView):
    model = Publicacion
    template_name = "editar.html"
    fields = ["titulo", "contenido"]
    login_url = reverse_lazy("admin:login")

    def get_queryset(self):
        return super().get_queryset().filter(
            autor=self.request.user
        )


class EliminarPublicacionView(LoginRequiredMixin, DeleteView):
    model = Publicacion
    template_name = "eliminar.html"
    context_object_name = "publicacion"
    success_url = reverse_lazy("inicio")
    login_url = reverse_lazy("admin:login")
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        return super().get_queryset().filter(
            autor=self.request.user
        )