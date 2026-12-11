from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.staticfiles import finders

from .models import Publicacion


class PublicacionTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.autor = get_user_model().objects.create_user(
            username="sofia",
            password="test-password-123"
        )

        cls.publicacion = Publicacion.objects.create(
            titulo="Aprendiendo Django",
            contenido="Esta es una publicación de prueba.",
            autor=cls.autor
        )

    def test_modelo_publicacion(self):
        self.assertEqual(
            self.publicacion.titulo,
            "Aprendiendo Django"
        )
        self.assertEqual(
            self.publicacion.autor,
            self.autor
        )
        self.assertIsNotNone(self.publicacion.fecha)

    def test_representacion_str(self):
        self.assertEqual(
            str(self.publicacion),
            "Aprendiendo Django"
        )

    def test_get_absolute_url(self):
        self.assertEqual(
            self.publicacion.get_absolute_url(),
            reverse("detalle", args=[self.publicacion.pk])
        )

    def test_pagina_inicio(self):
        response = self.client.get(reverse("inicio"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "inicio.html")
        self.assertContains(response, "Aprendiendo Django")

    def test_pagina_detalle(self):
        response = self.client.get(
            self.publicacion.get_absolute_url()
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "detalle.html")
        self.assertContains(response, self.publicacion.titulo)
        self.assertContains(response, self.publicacion.contenido)
        self.assertContains(response, self.autor.username)

    def test_volver_al_inicio(self):
        response = self.client.get(
            self.publicacion.get_absolute_url()
        )

        self.assertContains(
            response,
            '<a class="volver" href="/">'
            '← Volver al inicio</a>',
            html=True
        )

    def test_publicacion_inexistente(self):
        response = self.client.get(
            reverse("detalle", args=[9999])
        )

        self.assertEqual(response.status_code, 404)

    def test_blog_vacio(self):
        Publicacion.objects.all().delete()

        response = self.client.get(reverse("inicio"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "No hay publicaciones disponibles"
        )

    def test_archivos_estaticos(self):
        self.assertIsNotNone(finders.find("css/base.css"))
        self.assertIsNotNone(finders.find("img/favicon.svg"))

    def test_pie_de_pagina(self):
        response = self.client.get(reverse("inicio"))

        self.assertContains(response, "Desarrollado con Django")
        self.assertContains(response, "Sofia Gutierrez")