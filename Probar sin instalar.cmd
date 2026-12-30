@echo off
rem Abre la app con una lista de prueba. No toca las tareas reales.
set "TAREAS_PRUEBA=%~dp0pruebas\lista de prueba.json"
start "" "%~dp0app\python\pythonw.exe" -B "%~dp0app\recordatorio.pyw"
