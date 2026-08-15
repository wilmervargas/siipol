@echo off
REM Inicia el ejecutable compilado (el nombre del ejecutable será run_waitress.exe)
rem start "" run_waitress.exe 

cd\maininv
start /min "Cargando sistema de inventario..." python.exe manage.py runserver 0.0.0.0:8000
start http://127.0.0.1:8000/

echo Su aplicacion se esta ejecutando en http://127.0.0.1:8000
echo Pulsa una tecla para detener el servidor, y salir del sistema.
pause
taskkill /IM "python.exe"
taskkill /PID 8000 /F
taskkill /IM "ejecutable.bat"
