@echo off
chcp 65001 >nul
cd /d "%~dp0"
REM "auto" detecta solo el puerto del ESP32. Si tienes varias placas, pon el COM (ej: set PUERTO=COM7).
set PUERTO=auto

set PY=
for %%P in ("py -3" "python" "python3") do (
    if not defined PY (
        %%~P -c "import sys" >nul 2>nul && set "PY=%%~P"
    )
)
if not defined PY goto sin_python

%PY% -m mpremote --help >nul 2>nul
if errorlevel 1 (
    echo Instalando mpremote, solo pasa la primera vez...
    %PY% -m pip install --user --disable-pip-version-check mpremote
)

%PY% -m mpremote connect %PUERTO% exec "print('Placa encontrada')"
if errorlevel 1 goto sin_placa

for %%f in (*.py) do (
    echo Subiendo %%f ...
    %PY% -m mpremote connect %PUERTO% fs cp "%%f" :"%%f"
)

echo.
echo Reiniciando el ESP32. Consola abierta (Ctrl+] para salir)...
%PY% -m mpremote connect %PUERTO% reset
%PY% -m mpremote connect %PUERTO% repl
exit /b

:sin_python
echo No se encontro Python.
echo Instalalo desde https://www.python.org/downloads y marca "Add python.exe to PATH".
pause
exit /b 1

:sin_placa
echo.
echo No se encontro el ESP32. Revisa que:
echo  - El cable USB sirva para datos (algunos solo cargan).
echo  - La placa aparezca en el Administrador de dispositivos, en "Puertos (COM y LPT)".
echo    Si no aparece, instala el driver CP210x o CH340.
echo  - Ninguna otra ventana este usando la placa.
pause
exit /b 1
