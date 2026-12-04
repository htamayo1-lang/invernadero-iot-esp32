@echo off
chcp 65001 >nul
cd /d "%~dp0"
REM "auto" detecta solo el puerto del ESP32 (si tienes varias placas pon el COM, ej: COM7)
set PUERTO=auto

set PY=
for %%P in ("py -3" "python" "python3") do (
    if not defined PY (
        %%~P -c "import sys" >nul 2>nul && set "PY=%%~P"
    )
)
if not defined PY (
    echo No se encontro Python. Instalalo desde https://www.python.org/downloads
    pause
    exit /b 1
)

%PY% -m mpremote --help >nul 2>nul
if errorlevel 1 %PY% -m pip install --user --disable-pip-version-check mpremote

echo Deteniendo el programa del ESP32...
%PY% -m mpremote connect %PUERTO% exec "from machine import Pin; import network; Pin(2, Pin.OUT).value(0); Pin(4, Pin.OUT).value(0); Pin(5, Pin.OUT).value(0); Pin(18, Pin.OUT).value(0); Pin(26, Pin.OUT).value(1); network.WLAN(network.STA_IF).active(False); print('Programa detenido: LEDs, buzzer, servo, rele y Wi-Fi apagados.')"

if errorlevel 1 (
    echo.
    echo No se pudo detener. Revisa que la placa este conectada y que
    echo ninguna otra ventana este usando la placa ^(la consola de subir.bat se cierra con Ctrl+]^).
)
pause
