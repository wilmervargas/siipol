from django.urls import path 
from . import views

urlpatterns = [
    path('', views.listado_reportes, name='listado_reportes'),
    path('reportes_salidas/siipol/excel/', views.reportes_salidas_siipol_excel, name='reportes_salidas_siipol_excel'), 
    path('reportes_salidas/siipol/pdf/', views.reportes_salidas_siipol_pdf, name='reportes_salidas_siipol_pdf'),
]