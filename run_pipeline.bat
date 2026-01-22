@echo off
REM RecoMart Pipeline Launcher for Windows
REM This script sets up the environment and runs the data pipeline

setlocal enabledelayedexpansion

echo.
echo ============================================================
echo   RecoMart Data Management Pipeline
echo ============================================================
echo.

REM Get the project root directory
set "PROJECT_ROOT=%~dp0"
cd /d "%PROJECT_ROOT%"

REM Check if virtual environment exists
if not exist ".venv" (
    echo [INFO] Virtual environment not found. Creating .venv...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment
        exit /b 1
    )
)

REM Activate virtual environment
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment
    exit /b 1
)

REM Install/upgrade dependencies
echo [INFO] Installing dependencies from requirements.txt...
python -m pip install -q --upgrade pip setuptools wheel
python -m pip install -q -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    exit /b 1
)

REM Run the pipeline
echo.
echo [INFO] Starting pipeline execution...
echo.
python scripts/run_local.py
set "PIPELINE_EXIT_CODE=!errorlevel!"

echo.
if !PIPELINE_EXIT_CODE! equ 0 (
    echo ============================================================
    echo   SUCCESS - Pipeline completed successfully
    echo ============================================================
) else (
    echo ============================================================
    echo   ERROR - Pipeline failed with exit code !PIPELINE_EXIT_CODE!
    echo ============================================================
)
echo.

exit /b !PIPELINE_EXIT_CODE!
