from django.urls import path
from .views import InicioView, DetalleView

urlpatterns = [
    path("", InicioView.as_view(), name="inicio"),
    path(
        "publicacion/<int:pk>/",
        DetalleView.as_view(),
        name="detalle"
    ),
]