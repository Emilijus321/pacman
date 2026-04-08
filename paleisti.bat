@echo off
cd /d "%~dp0"
echo Diegiamas pygame...
py -3.12 -m pip install pygame --quiet --trusted-host pypi.org --trusted-host files.pythonhosted.org
if errorlevel 1 (
    echo KLAIDA: nepavyko instaliuoti pygame.
    pause
    exit /b 1
)
echo Paleidziamas zaidimas...
py -3.12 main.py
if errorlevel 1 (
    echo Zaidimas baigesi su klaida.
    pause
)
