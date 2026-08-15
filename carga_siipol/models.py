from django.db import models
from grupo_siipol.models import GrupoSiipolBD 
# Importamos SOLO el modelo de Cuadrante desde su aplicación correspondiente
from cuadrantes.models import CuadranteBD

# Define a custom validator function
#def validar_solo_digitos(value):
#    if not value.isdigit():
#        raise ValidationError('Solo se permiten números.')

# Create your models here.
class CargaSiipolBD(models.Model):
    id = models.AutoField(primary_key=True)
    fecha_siipol = models.DateField(null=True, unique=True, verbose_name='Fec SIIPOL')
    cod_grupo = models.ForeignKey(
        'grupo_siipol.GrupoSiipolBD', 
        on_delete=models.PROTECT, # <--- ESTO EVITA LA ELIMINACIÓN
        to_field='cod_grupo', 
        verbose_name="Grupo Relacionado"
    )
    observaciones = models.TextField(blank=True, null=True, verbose_name="Observaciones")

    class Meta:
        ordering = ['fecha_siipol']

    @property
    def datos_grupo(self):
        try:
            grupo = GrupoSiipolBD.objects.get(cod_grupo=self.cod_grupo)
            return f"{grupo.cod_grupo} - {grupo.integrantes}"
        except GrupoSiipolBD.DoesNotExist:
            return self.cod_grupo

class DetalleCargaSiipolBD(models.Model):
    # La clave foránea hacia la cabecera
    fecha_siipol = models.ForeignKey(CargaSiipolBD, on_delete=models.CASCADE, 
        related_name='carga_siipol', to_field='fecha_siipol')
    id = models.AutoField(primary_key=True)
    # Cambiamos cod_cuadrante a ForeignKey para que la relación sea sólida
    cod_cuadrante = models.ForeignKey(
        'cuadrantes.CuadranteBD', 
        on_delete=models.PROTECT, # <--- ESTO EVITA LA ELIMINACIÓN
        to_field='cod_cuadrante', 
        verbose_name="Cuadrante Relacionado", blank=True, null=True
    )
    cod_brigada = models.ForeignKey(
        'brigadas.BrigadaBD', 
        on_delete=models.PROTECT, # <--- ESTO EVITA LA ELIMINACIÓN
        to_field='cod_brigada', 
        verbose_name="Brigada Relacionada", blank=True, null=True
    )
    personas = models.IntegerField(verbose_name="Personas", default=0)
    vehiculos = models.IntegerField(verbose_name="Vehiculos", default=0)
    motos = models.IntegerField(verbose_name="Motos", default=0)
    armas = models.IntegerField(verbose_name="Armas", default=0)
    cosas = models.IntegerField(verbose_name="Cosas", default=0)
    historiales = models.IntegerField(verbose_name="Historiales", default=0)
    observaciones_detalles = models.TextField(blank=True, null=True, verbose_name="Observaciones")
    class Meta:
        verbose_name = "Detalle del SIIPOL"
        verbose_name_plural = "Detalles del SIIPOL"

    def __str__(self):
        return f"{self.fecha_siipol}"
