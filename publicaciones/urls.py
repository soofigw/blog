from django.urls import path

from .views import (
    InicioView,
    DetalleView,
    CrearPublicacionView,
    EditarPublicacionView,
    EliminarPublicacionView,
)

urlpatterns = [
    path("", InicioView.as_view(), name="inicio"),

    path(
        "publicacion/nueva/",
        CrearPublicacionView.as_view(),
        name="crear"
    ),

    path(
        "publicacion/<int:pk>/",
        DetalleView.as_view(),
        name="detalle"
    ),

    path(
        "publicacion/<int:pk>/editar/",
        EditarPublicacionView.as_view(),
        name="editar"
    ),

    path(
        "publicacion/<int:pk>/eliminar/",
        EliminarPublicacionView.as_view(),
        name="eliminar"
    ),
]