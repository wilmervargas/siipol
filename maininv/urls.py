"""
URL configuration for maininv project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# my_alpha_project/urls.py
from django.contrib import admin
from django.urls import path, include
#from home import views  # <-- Asegúrate de que tu app 'core' esté importada
# PASO A: Importar las configuraciones necesarias
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # ESTA LÍNEA ES LA CLAVE:
    path('', include('home.urls')), 
    path('login/', include('login.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('grupo_siipol/', include('grupo_siipol.urls')),
    path('brigadas/', include('brigadas.urls')),
    path('cuadrantes/', include('cuadrantes.urls')),
    path('carga_siipol/', include('carga_siipol.urls')),
    path('reportes/', include('reportes.urls')),
]

