@echo off
echo ========================================
echo  Binance Converter Enhanced - Launcher
echo ========================================
echo.

:: Vérifier si Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Python n'est pas installé ou pas dans le PATH
    echo Veuillez installer Python 3.8 ou supérieur
    pause
    exit /b 1
)

:: Afficher la version de Python
echo Version Python détectée:
python --version
echo.

:: Vérifier si les dépendances sont installées
echo Vérification des dépendances...
python -c "import customtkinter, binance, matplotlib" >nul 2>&1
if errorlevel 1 (
    echo Installation des dépendances manquantes...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERREUR: Impossible d'installer les dépendances
        pause
        exit /b 1
    )
)

:: Créer les répertoires nécessaires
if not exist "logs" mkdir logs
if not exist "data" mkdir data
if not exist "config" mkdir config

echo Démarrage de Binance Converter Enhanced...
echo.

:: Lancer l'application
python binance_converter_enhanced.py

:: Pause en cas d'erreur
if errorlevel 1 (
    echo.
    echo ERREUR: L'application s'est fermée de manière inattendue
    echo Consultez les logs dans le dossier 'logs' pour plus d'informations
    pause
)

echo.
echo Application fermée normalement.
pause
