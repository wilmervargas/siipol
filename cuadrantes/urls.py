
from django.urls import path
from . import views

urlpatterns = [
    path('', views.listado_cuadrantes, name='listado_cuadrantes'),
    path('crear/', views.crear_cuadrantes, name='crear_cuadrantes'), 
    path('editar/<int:id>/', views.editar_cuadrantes, name='editar_cuadrantes'),
    path('borrar/<int:id>/', views.borrar_cuadrantes, name='borrar_cuadrantes'),
    path('reporte/cuadrantes/pdf/', views.reporte_cuadrantes_pdf, name='reporte_cuadrantes_pdf'),
    path('reporte/cuadrantes/excel/', views.reporte_cuadrantes_excel, name='reporte_cuadrantes_excel'), 
]   
