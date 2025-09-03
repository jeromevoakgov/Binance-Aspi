@echo off
echo ========================================
echo  Tests Unitaires - Binance Converter
echo ========================================
echo.

cd /d "%~dp0"

echo Execution des tests...
python -m unittest discover -s tests -p "test_*.py" -v

echo.
echo Tests termines!
pause
