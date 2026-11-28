@echo off
title Tree Plantation and Monitoring System
echo ========================================================
echo   Tree Plantation and Monitoring System
echo ========================================================
echo.

:: Check for virtual environment
if exist "venv\Scripts\python.exe" (
    set "PYTHON_EXE=venv\Scripts\python.exe"
) else (
    set "PYTHON_EXE=python"
)

echo [1/2] Verifying Python and Database Connection...
"%PYTHON_EXE%" setup_db.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [WARNING] Database setup encountered an issue or MySQL is not running yet.
    echo Starting web server anyway (pages will load with guidance alerts)...
    echo.
)

echo.
echo [2/2] Starting Flask Web Server on http://127.0.0.1:5000
echo Default Admin: admin / admin123
echo Press Ctrl+C to stop the server.
echo.
"%PYTHON_EXE%" backend/app.py
pause
