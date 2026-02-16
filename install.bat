@echo off
REM Installation Script for India Post Franking Docket System (Windows)
REM This script sets up the application on Windows

echo ================================================================================
echo India Post Franking Docket Management System - Installation
echo ================================================================================
echo.

REM Check Python installation
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org/
    pause
    exit /b 1
)

python --version
echo.

REM Create virtual environment (optional but recommended)
echo Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo Virtual environment created.
) else (
    echo Virtual environment already exists.
)
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip
echo.

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo.

REM Create necessary directories
echo Creating directories...
if not exist "database" mkdir database
if not exist "reports" mkdir reports
if not exist "backups" mkdir backups
if not exist "exports" mkdir exports
echo Directories created.
echo.

REM Generate sample data (optional)
echo.
set /p GENERATE_SAMPLE="Generate sample data? (y/n): "
if /i "%GENERATE_SAMPLE%"=="y" (
    echo Generating sample data...
    python create_sample_data.py
    echo.
)

REM Installation complete
echo ================================================================================
echo Installation Complete!
echo ================================================================================
echo.
echo To run the application:
echo   1. Activate virtual environment: venv\Scripts\activate.bat
echo   2. Run: python main.py
echo.
echo Or use the provided run.bat script
echo.
pause
