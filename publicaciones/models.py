from django.conf import settings
from django.db import models
from django.urls import reverse


class Publicacion(models.Model):
    titulo = models.CharField(
        max_length=200,
        help_text="Escribe un título descriptivo de máximo 200 caracteres."
    )

    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="publicaciones"
    )

    contenido = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha"]
        verbose_name = "Publicación"
        verbose_name_plural = "Publicaciones"

    def __str__(self):
        return self.titulo

    def get_absolute_url(self):
        return reverse(
            "detalle",
            kwargs={"pk": self.pk}
        )