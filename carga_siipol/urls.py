from django.urls import path 
from . import views

urlpatterns = [
    path('', views.listado_carga_siipol, name='listado_carga_siipol'),
    path('new-carga_siipol/', views.crear_carga_siipol, name='crear_carga_siipol'),
    path('edit-carga_siipol/<int:id>', views.editar_carga_siipol, name='editar_carga_siipol'),
    path('delete-carga_siipol/<int:id>', views.borrar_carga_siipol, name='borrar_carga_siipol'),
    path('reporte/carga_siipol/excel/', views.reporte_carga_siipol_excel, name='reporte_carga_siipol_excel'), 
    path('reporte/carga_siipol/pdf/', views.reporte_carga_siipol_pdf, name='reporte_carga_siipol_pdf'),
    path('reporte/carga_siipol/pdf/diario/<int:id>/', views.reporte_carga_siipol_diario_pdf, name='reporte_carga_siipol_diario_pdf'),
    # RUTA FALTANTE: Detalles vinculados por fecha
    path('detalles/<str:fecha>/', views.crear_detalle_siipol, name='crear_detalle_siipol'),
]