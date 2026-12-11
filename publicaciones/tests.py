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

class FormulariosPublicacionTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.autor = get_user_model().objects.create_user(
            username="sofia",
            password="test-password-123"
        )

        cls.otro_usuario = get_user_model().objects.create_user(
            username="otro",
            password="test-password-456"
        )

        cls.publicacion = Publicacion.objects.create(
            titulo="Publicación original",
            contenido="Contenido original.",
            autor=cls.autor
        )

    def setUp(self):
        self.client.force_login(self.autor)

    def test_formulario_crear_get(self):
        response = self.client.get(reverse("crear"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "crear.html")
        self.assertContains(
            response,
            "Escribe un título descriptivo de máximo 200 caracteres."
        )

    def test_crear_publicacion_post(self):
        response = self.client.post(
            reverse("crear"),
            {
                "titulo": "Nueva publicación",
                "contenido": "Nuevo contenido."
            }
        )

        publicacion = Publicacion.objects.get(
            titulo="Nueva publicación"
        )

        self.assertEqual(publicacion.autor, self.autor)
        self.assertRedirects(
            response,
            publicacion.get_absolute_url()
        )

    def test_crear_publicacion_invalida(self):
        cantidad = Publicacion.objects.count()

        response = self.client.post(
            reverse("crear"),
            {
                "titulo": "",
                "contenido": "Contenido de prueba."
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            response.context["form"].errors.get("titulo")
        )
        self.assertContains(response, 'class="error"')
        self.assertEqual(
            Publicacion.objects.count(),
            cantidad
        )

    def test_formulario_editar_get(self):
        response = self.client.get(
            reverse("editar", args=[self.publicacion.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "editar.html")
        self.assertContains(response, "Publicación original")

    def test_editar_publicacion_post(self):
        response = self.client.post(
            reverse("editar", args=[self.publicacion.pk]),
            {
                "titulo": "Publicación actualizada",
                "contenido": "Contenido actualizado."
            }
        )

        self.publicacion.refresh_from_db()

        self.assertEqual(
            self.publicacion.titulo,
            "Publicación actualizada"
        )

        self.assertEqual(
            self.publicacion.contenido,
            "Contenido actualizado."
        )

        self.assertRedirects(
            response,
            self.publicacion.get_absolute_url()
        )

    def test_eliminar_get_no_borra(self):
        response = self.client.get(
            reverse("eliminar", args=[self.publicacion.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "eliminar.html")
        self.assertContains(response, "Confirmar eliminación")

        self.assertTrue(
            Publicacion.objects.filter(
                pk=self.publicacion.pk
            ).exists()
        )

    def test_eliminar_publicacion_post(self):
        response = self.client.post(
            reverse("eliminar", args=[self.publicacion.pk])
        )

        self.assertRedirects(response, reverse("inicio"))

        self.assertFalse(
            Publicacion.objects.filter(
                pk=self.publicacion.pk
            ).exists()
        )

    def test_enlace_editar_en_inicio(self):
        response = self.client.get(reverse("inicio"))

        url = reverse(
            "editar",
            args=[self.publicacion.pk]
        )

        self.assertContains(response, f'href="{url}"')
        self.assertContains(response, "Editar")

    def test_crear_requiere_autenticacion(self):
        self.client.logout()

        response = self.client.get(reverse("crear"))

        self.assertEqual(response.status_code, 302)

    def test_editar_publicacion_ajena(self):
        self.client.force_login(self.otro_usuario)

        response = self.client.post(
            reverse("editar", args=[self.publicacion.pk]),
            {
                "titulo": "Cambio no autorizado",
                "contenido": "Contenido modificado."
            }
        )

        self.assertEqual(response.status_code, 404)

        self.publicacion.refresh_from_db()

        self.assertEqual(
            self.publicacion.titulo,
            "Publicación original"
        )

    def test_eliminar_publicacion_ajena(self):
        self.client.force_login(self.otro_usuario)

        response = self.client.post(
            reverse("eliminar", args=[self.publicacion.pk])
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            Publicacion.objects.filter(
                pk=self.publicacion.pk
            ).exists()
        )

    def test_formulario_incluye_csrf(self):
        response = self.client.get(reverse("crear"))

        self.assertContains(
            response,
            'name="csrfmiddlewaretoken"'
        )