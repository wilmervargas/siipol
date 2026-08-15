
from django.urls import path
from . import views

urlpatterns = [
    path('', views.listado_grupo_siipol, name='listado_grupo_siipol'),
    path('crear/', views.crear_grupo_siipol, name='crear_grupo_siipol'), 
    path('editar/<int:id>/', views.editar_grupo_siipol, name='editar_grupo_siipol'),
    path('borrar/<int:id>/', views.borrar_grupo_siipol, name='borrar_grupo_siipol'),
    path('reporte/grupo_siipol/pdf/', views.reporte_grupo_siipol_pdf, name='reporte_grupo_siipol_pdf'),
    path('reporte/grupo_siipol/excel/', views.reporte_grupo_siipol_excel, name='reporte_grupo_siipol_excel'), 

]   
