@echo off
echo Discord Bot - Installation Script
echo ==========================================

echo.
echo Installing Python dependencies...
python -m pip install --upgrade pip

echo.
echo Creating necessary directories...
if not exist "data" mkdir data
if not exist "config" mkdir config

echo.
echo Installation complete!
echo.
echo To run the application:
echo python main.py
echo.
pause
