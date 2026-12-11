from django.contrib import admin
from .models import Publicacion


@admin.register(Publicacion)
class PublicacionAdmin(admin.ModelAdmin):
    list_display = ("titulo", "autor", "fecha")
    list_filter = ("fecha", "autor")
    search_fields = ("titulo", "contenido")
    readonly_fields = ("fecha",)


admin.site.site_header = "Administración del blog"
admin.site.site_title = "Sofia's Blog"
admin.site.index_title = "Gestión de publicaciones"