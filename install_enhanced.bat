@echo off
echo ========================================
echo  Installation Binance Converter Enhanced
echo ========================================
echo.

:: Vérifier si Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Python n'est pas installé ou pas dans le PATH
    echo.
    echo Veuillez installer Python 3.8 ou supérieur depuis:
    echo https://www.python.org/downloads/
    echo.
    echo Assurez-vous de cocher "Add Python to PATH" lors de l'installation
    pause
    exit /b 1
)

echo Lancement de l'installation automatique...
echo.

:: Lancer le script d'installation Python
python install_dependencies.py

:: Pause finale
pause
