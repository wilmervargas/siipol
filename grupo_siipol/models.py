from django.db import models

# Create your models here.
class GrupoSiipolBD(models.Model):
    cod_grupo = models.CharField(max_length=20, unique=True, verbose_name="Codigo de Grupo")
    integrantes = models.TextField(blank=False, null=True, verbose_name="Integrantes")
    observaciones = models.TextField(blank=True, null=True, verbose_name="Observaciones")

    def __str__(self):
            return self.integrantes # Esto es lo que verá el usuario en el combo
    
    class Meta:
        verbose_name_plural = "Grupos Siipol"
