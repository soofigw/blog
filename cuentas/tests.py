from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model

from publicaciones.models import Publicacion


class CuentasTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_user(
            username="sofia",
            password="TestPassword123!"
        )

        cls.otro_usuario = get_user_model().objects.create_user(
            username="usuario2",
            password="TestPassword456!"
        )

        cls.publicacion = Publicacion.objects.create(
            titulo="Publicación propia",
            contenido="Contenido de prueba.",
            autor=cls.usuario
        )

        cls.publicacion_ajena = Publicacion.objects.create(
            titulo="Publicación de otro usuario",
            contenido="Otro contenido.",
            autor=cls.otro_usuario
        )

    def test_pagina_registro(self):
        response = self.client.get(reverse("registro"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "registration/registro.html"
        )

    def test_registro_usuario(self):
        response = self.client.post(
            reverse("registro"),
            {
                "username": "nuevo_usuario",
                "password1": "SecurePassword789!",
                "password2": "SecurePassword789!"
            }
        )

        self.assertTrue(
            get_user_model().objects.filter(
                username="nuevo_usuario"
            ).exists()
        )

        self.assertRedirects(response, reverse("inicio"))

    def test_registro_inicia_sesion_automaticamente(self):
        self.client.post(
            reverse("registro"),
            {
                "username": "nuevo_usuario",
                "password1": "SecurePassword789!",
                "password2": "SecurePassword789!"
            }
        )

        usuario = get_user_model().objects.get(
            username="nuevo_usuario"
        )

        self.assertEqual(
            self.client.session.get("_auth_user_id"),
            str(usuario.pk)
        )

    def test_registro_invalido(self):
        response = self.client.post(
            reverse("registro"),
            {
                "username": "nuevo_usuario",
                "password1": "SecurePassword789!",
                "password2": "DifferentPassword123!"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)

        self.assertFalse(
            get_user_model().objects.filter(
                username="nuevo_usuario"
            ).exists()
        )

    def test_pagina_login(self):
        response = self.client.get(reverse("login"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "registration/login.html"
        )

    def test_iniciar_sesion(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": "sofia",
                "password": "TestPassword123!"
            }
        )

        self.assertRedirects(response, reverse("inicio"))

        self.assertEqual(
            self.client.session.get("_auth_user_id"),
            str(self.usuario.pk)
        )

    def test_cerrar_sesion_post(self):
        self.client.force_login(self.usuario)

        response = self.client.post(reverse("logout"))

        self.assertRedirects(response, reverse("inicio"))
        self.assertNotIn(
            "_auth_user_id",
            self.client.session
        )

    def test_cerrar_sesion_get_no_permitido(self):
        self.client.force_login(self.usuario)

        response = self.client.get(reverse("logout"))

        self.assertEqual(response.status_code, 405)
        self.assertIn(
            "_auth_user_id",
            self.client.session
        )

    def test_inicio_sin_sesion(self):
        response = self.client.get(reverse("inicio"))

        self.assertContains(
            response,
            "¡Bienvenido a nuestra comunidad!"
        )
        self.assertContains(response, "Registrarse")

    def test_inicio_con_sesion(self):
        self.client.force_login(self.usuario)

        response = self.client.get(reverse("inicio"))

        self.assertContains(response, "¡Hola, sofia!")
        self.assertContains(response, "Cerrar sesión")

    def test_crear_sin_sesion(self):
        url = reverse("crear")
        response = self.client.get(url)

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={url}"
        )

    def test_editar_sin_sesion(self):
        url = reverse(
            "editar",
            args=[self.publicacion.pk]
        )

        response = self.client.get(url)

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={url}"
        )

    def test_eliminar_sin_sesion(self):
        url = reverse(
            "eliminar",
            args=[self.publicacion.pk]
        )

        response = self.client.get(url)

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={url}"
        )

        response = self.client.post(url)

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={url}"
        )

        self.assertTrue(
            Publicacion.objects.filter(
                pk=self.publicacion.pk
            ).exists()
        )

    def test_botones_solo_para_autor(self):
        self.client.force_login(self.usuario)

        response = self.client.get(reverse("inicio"))

        self.assertContains(
            response,
            reverse("editar", args=[self.publicacion.pk])
        )

        self.assertContains(
            response,
            reverse("eliminar", args=[self.publicacion.pk])
        )

        self.assertNotContains(
            response,
            reverse(
                "editar",
                args=[self.publicacion_ajena.pk]
            )
        )

        self.assertNotContains(
            response,
            reverse(
                "eliminar",
                args=[self.publicacion_ajena.pk]
            )
        )

    def test_logout_requiere_csrf(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.usuario)

        response = cliente.post(reverse("logout"))

        self.assertEqual(response.status_code, 403)