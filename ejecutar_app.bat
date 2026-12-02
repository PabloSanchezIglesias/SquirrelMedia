@echo off
title SquirrelMedia
cd /d "%~dp0aplicacion"
echo Iniciando SquirrelMedia...
python main.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Hubo un problema al iniciar la aplicacion.
    pause
)
