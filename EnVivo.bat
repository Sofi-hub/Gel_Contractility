@echo off
rem Doble clic: abre el visor en vivo (orientativo) con el entorno del proyecto.
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" en_vivo.py
) else (
    python en_vivo.py
)
if errorlevel 1 pause
