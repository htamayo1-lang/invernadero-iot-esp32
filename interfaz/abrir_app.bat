@echo off
cd /d "%~dp0"
set ENTORNO=.venv\Scripts\python.exe
set LIBRERIAS=import flet, flet_charts, flet_desktop, paho.mqtt

"%ENTORNO%" -c "%LIBRERIAS%" >nul 2>nul
if not errorlevel 1 goto abrir

set PY=
for %%P in ("py -3" "python" "python3") do (
    if not defined PY (
        %%~P -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul && set "PY=%%~P"
    )
)
if not defined PY goto sin_python

echo Preparando la aplicacion, solo pasa la primera vez...
if exist .venv rmdir /s /q .venv
%PY% -m venv .venv
"%ENTORNO%" -m pip install --disable-pip-version-check -r requirements.txt
"%ENTORNO%" -c "%LIBRERIAS%" >nul 2>nul
if errorlevel 1 goto error

:abrir
"%ENTORNO%" app.py
if errorlevel 1 pause
exit /b

:sin_python
echo No se encontro Python 3.10 o mas nuevo.
echo Instalalo desde https://www.python.org/downloads y marca "Add python.exe to PATH".
pause
exit /b 1

:error
echo No se pudieron instalar las librerias. Revisa la conexion a internet.
pause
exit /b 1
