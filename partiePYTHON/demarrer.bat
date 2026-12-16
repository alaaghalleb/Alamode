
@echo off
title ALABOUTIQUE - Lancement du projet

color 0E

echo.
echo ==========================================
echo          ALABOUTIQUE PROJECT
echo ==========================================
echo.
echo Demarrage des services...
echo.

cd /d "%~dp0"

set "PYTHON=%~dp0..\.venv\Scripts\python.exe"

if not exist "%PYTHON%" (
    echo Environnement virtuel introuvable !
    echo Verification de Python...
    set "PYTHON=python"
)

echo [1/4] Demarrage du Catalogue...
start "ALABOUTIQUE - Catalogue" /D "%~dp0" "%PYTHON%" catalogue_service.py

timeout /t 3 /nobreak >nul

echo [2/4] Demarrage du service Ventes...
start "ALABOUTIQUE - Ventes" /D "%~dp0" "%PYTHON%" vente_service.py

timeout /t 3 /nobreak >nul

echo [3/4] Demarrage du service Statistiques...
start "ALABOUTIQUE - Statistiques" /D "%~dp0" "%PYTHON%" statistiques_service.py

timeout /t 3 /nobreak >nul

echo [4/4] Demarrage de Streamlit...
start "ALABOUTIQUE - Interface" /D "%~dp0" "%PYTHON%" -m streamlit run app_streamlit.py

echo.
echo ==========================================
echo       ALABOUTIQUE EST EN COURS !
echo ==========================================
echo.
echo Catalogue     : http://127.0.0.1:5001
echo Ventes        : http://127.0.0.1:5002
echo Statistiques  : http://127.0.0.1:5003
echo Streamlit     : http://localhost:8501
echo.
pause
