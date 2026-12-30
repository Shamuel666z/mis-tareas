@echo off
rem Crea "Instalar Mis Tareas.exe" en la carpeta principal. Necesita Inno Setup 6.
set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" echo Falta Inno Setup 6: https://jrsoftware.org/isdl.php & exit /b 1
"%ISCC%" /Q %* "%~dp0MisTareas.iss" || exit /b 1
echo Instalador creado correctamente
