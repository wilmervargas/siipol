from django.contrib import admin
from carga_siipol.models import CargaSiipolBD, DetalleCargaSiipolBD

if not admin.site.is_registered(CargaSiipolBD):
    admin.site.register(CargaSiipolBD)
