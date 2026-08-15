
from django.urls import path
from . import views

urlpatterns = [
    path('', views.listado_brigadas, name='listado_brigadas'),
    path('crear/', views.crear_brigadas, name='crear_brigadas'), 
    path('editar/<int:id>/', views.editar_brigadas, name='editar_brigadas'),
    path('borrar/<int:id>/', views.borrar_brigadas, name='borrar_brigadas'),
    path('reporte/brigadas/pdf/', views.reporte_brigadas_pdf, name='reporte_brigadas_pdf'),
    path('reporte/brigadas/excel/', views.reporte_brigadas_excel, name='reporte_brigadas_excel'), 
]   
