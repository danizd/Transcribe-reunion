@echo off
chcp 65001 >nul
echo ========================================
echo Sistema de Transcripcion de Reuniones
echo ========================================
echo.

if not exist "venv\Scripts\activate.bat" (
    echo ERROR: No se encuentra el entorno virtual.
    echo Ejecute primero: python -m venv venv
    echo Y luego: venv\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)

call venv\Scripts\activate.bat

echo.
echo Entorno virtual activado.
echo.

if "%~1"=="" (
    echo ERROR: No se ha proporcionado ningun archivo.
    echo Arrastre archivos MP3 sobre este archivo .bat
    pause
    exit /b 1
)

echo Procesando archivo(s)...
echo.

:process_loop
if "%~1"=="" goto end_loop

echo ========================================
echo Procesando: %~nx1
echo ========================================

python main.py "%~f1"

shift
if not "%~1"=="" goto process_loop

:end_loop
echo.
echo ========================================
echo Procesamiento completado.
echo ========================================
pause
