@echo off
REM Lanza la aplicacion Unir PDF sin ventana de consola.
cd /d "%~dp0"
start "" pythonw unir-pdf.py
