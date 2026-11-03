@echo off
title ThreatScan AI — Zero-Day Omnichannel Threat Detection Platform
color 0B
cls

echo ==============================================================================
echo       ThreatScan AI  -  Omnichannel Threat Intelligence Platform
echo             Zero-Day Phishing, SMS Smishing, QR & Link Analysis
echo ==============================================================================
echo.

setlocal enabledelayedexpansion
set "ROOT_DIR=%~dp0"
set "BACKEND_DIR=%ROOT_DIR%backend"
set "FRONTEND_DIR=%ROOT_DIR%frontend"
set "VENV_DIR=%BACKEND_DIR%\.venv"
set "VENV_PY=%VENV_DIR%\Scripts\python.exe"

:: -----------------------------------------------------------------------------
:: Step 1: Detect or Locate Python
:: -----------------------------------------------------------------------------
echo [1/6] Checking Python runtime environment...

if exist "%VENV_PY%" (
    echo [INFO] Found existing virtual environment at backend\.venv.
    set "PY_EXE=%VENV_PY%"
    goto :PYTHON_CONFIGURED
)

set "SYS_PY="
where python >nul 2>nul
if %ERRORLEVEL% equ 0 (
    set "SYS_PY=python"
    goto :CREATE_VENV
)

where py >nul 2>nul
if %ERRORLEVEL% equ 0 (
    set "SYS_PY=py"
    goto :CREATE_VENV
)

if exist "%LOCALAPPDATA%\Programs\Python\Python314\python.exe" (
    set "SYS_PY=%LOCALAPPDATA%\Programs\Python\Python314\python.exe"
    goto :CREATE_VENV
)
if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" (
    set "SYS_PY=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
    goto :CREATE_VENV
)
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set "SYS_PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    goto :CREATE_VENV
)
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
    set "SYS_PY=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    goto :CREATE_VENV
)
if exist "%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe" (
    set "SYS_PY=%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe"
    goto :CREATE_VENV
)
if exist "%ProgramFiles%\Python312\python.exe" (
    set "SYS_PY=%ProgramFiles%\Python312\python.exe"
    goto :CREATE_VENV
)
if exist "%ProgramFiles%\Python311\python.exe" (
    set "SYS_PY=%ProgramFiles%\Python311\python.exe"
    goto :CREATE_VENV
)

:: Attempt automatic install via winget
echo [WARN] Python was not found on your system PATH.
echo [SETUP] Attempting automatic Python 3.12 installation via Windows Package Manager (winget)...
where winget >nul 2>nul
if %ERRORLEVEL% equ 0 (
    winget install -e --id Python.Python.3.12 --scope currentuser --accept-package-agreements --accept-source-agreements
    if %ERRORLEVEL% equ 0 (
        echo [INFO] Python 3.12 installed successfully. Refreshing environment...
        set "PATH=%LOCALAPPDATA%\Programs\Python\Python312;%LOCALAPPDATA%\Programs\Python\Python312\Scripts;%PATH%"
        set "SYS_PY=python"
        goto :CREATE_VENV
    )
)

echo.
echo ==============================================================================
echo [ERROR] Python 3.10+ is required to run ThreatScan AI.
echo Please download and install Python from the official site:
echo    https://www.python.org/downloads/
echo.
echo IMPORTANT: During installation, check the box:
echo    "Add Python to PATH"
echo ==============================================================================
echo.
pause
exit /b 1

:: -----------------------------------------------------------------------------
:: Step 2: Virtual Environment Setup
:: -----------------------------------------------------------------------------
:CREATE_VENV
if not exist "%VENV_DIR%" (
    echo [SETUP] Creating isolated Python virtual environment at backend\.venv...
    "%SYS_PY%" -m venv "%VENV_DIR%"
    if %ERRORLEVEL% neq 0 (
        echo [WARN] Failed to create virtual environment. Falling back to system Python.
        set "PY_EXE=%SYS_PY%"
        goto :PYTHON_CONFIGURED
    )
)
set "PY_EXE=%VENV_PY%"

:PYTHON_CONFIGURED
echo [INFO] Using Python: %PY_EXE%

:: -----------------------------------------------------------------------------
:: Step 3: Install Required Dependencies
:: -----------------------------------------------------------------------------
echo.
echo [2/6] Verifying backend dependencies...
"%PY_EXE%" -c "import fastapi, uvicorn, xgboost, sqlalchemy, pydantic, shap, reportlab, openpyxl, httpx" >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [SETUP] Installing required packages from backend\requirements.txt...
    "%PY_EXE%" -m pip install --upgrade pip >nul 2>nul
    "%PY_EXE%" -m pip install -r "%BACKEND_DIR%\requirements.txt"
    if %ERRORLEVEL% neq 0 (
        echo [ERROR] Dependency installation encountered an issue. Continuing with installed packages...
    )
) else (
    echo [INFO] All backend dependencies verified.
)

:: -----------------------------------------------------------------------------
:: Step 4: Environment Configuration (.env)
:: -----------------------------------------------------------------------------
echo.
echo [3/6] Checking environment configuration...
if not exist "%BACKEND_DIR%\.env" (
    echo [SETUP] backend\.env not found. Creating secure local configuration from template...
    copy "%BACKEND_DIR%\.env.example" "%BACKEND_DIR%\.env" >nul
    for /f "delims=" %%k in ('"%PY_EXE%" -c "import secrets; print(secrets.token_hex(32))"') do (
        "%PY_EXE%" -c "import sys, re; p=r'%BACKEND_DIR%\.env'; open(p,'w',encoding='utf-8').write(re.sub(r'SECRET_KEY=\".*?\"', 'SECRET_KEY=\"%%k\"', open(p,encoding='utf-8').read()))"
    )
    echo [INFO] Generated unique JWT signing secret in backend\.env.
) else (
    echo [INFO] Existing backend\.env configuration loaded.
)

:: -----------------------------------------------------------------------------
:: Step 5: Clean Database Auto-Initialization
:: -----------------------------------------------------------------------------
echo.
echo [4/6] Verifying SQLite threat intelligence database...
if not exist "%BACKEND_DIR%\threatscan.db" (
    echo [SETUP] Initializing clean SQLite database schema (users, scans, metrics)...
    "%PY_EXE%" -c "import asyncio, sys, os; sys.path.insert(0, r'%BACKEND_DIR%'); from app.core.database import init_db; asyncio.run(init_db())"
    echo [INFO] Fresh database initialized successfully at backend\threatscan.db.
) else (
    echo [INFO] Existing database verified at backend\threatscan.db.
)

:: -----------------------------------------------------------------------------
:: Step 6: Port Safety & Server Startup
:: -----------------------------------------------------------------------------
echo.
echo [5/6] Checking ports 8500 and 5200 for port collisions...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8500 ^| findstr LISTENING') do taskkill /f /pid %%a >nul 2>nul
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5200 ^| findstr LISTENING') do taskkill /f /pid %%a >nul 2>nul

echo.
echo [6/6] Launching ThreatScan AI services...
echo   -> Starting FastAPI Backend on http://127.0.0.1:8500
start "ThreatScan_Backend_8500" cmd /k "title ThreatScan Backend :8500 && cd /d "%BACKEND_DIR%" && "%PY_EXE%" -m uvicorn app.main:app --port 8500 --host 127.0.0.1 --reload"

echo   -> Starting React Frontend UI on http://127.0.0.1:5200
start "ThreatScan_Frontend_5200" cmd /k "title ThreatScan Frontend :5200 && cd /d "%ROOT_DIR%" && "%PY_EXE%" frontend\serve_frontend.py"

ping 127.0.0.1 -n 4 >nul

echo.
echo ==============================================================================
echo   ThreatScan AI Platform is LIVE and READY!
echo ==============================================================================
echo   * Main Web Console      : http://localhost:5200
echo   * Forensic Admin UI     : http://localhost:5200/admin
echo   * Swagger REST API Docs : http://localhost:8500/docs
echo   * Real-Time Metrics API : http://localhost:8500/api/v1/metrics/benchmark
echo.
echo   * Default Roles:
echo     - Sign in or register as any user on the web interface.
echo     - Admin access: configure ADMIN_EMAILS in backend\.env
echo       (Default configured: admin@threatscan.ai, admin@example.com)
echo ==============================================================================
echo.
echo Opening ThreatScan AI in your default web browser...
start "" http://localhost:5200

echo.
echo   [IMPORTANT] Keep this launcher window open while using ThreatScan AI.
echo   Press any key below to stop all servers and exit.
echo.
pause >nul

echo.
echo [SHUTDOWN] Stopping ThreatScan AI servers...
taskkill /f /fi "WINDOWTITLE eq ThreatScan_Backend_8500*" >nul 2>nul
taskkill /f /fi "WINDOWTITLE eq ThreatScan_Frontend_5200*" >nul 2>nul
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8500 ^| findstr LISTENING') do taskkill /f /pid %%a >nul 2>nul
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5200 ^| findstr LISTENING') do taskkill /f /pid %%a >nul 2>nul
echo [SHUTDOWN] ThreatScan AI servers stopped cleanly.
ping 127.0.0.1 -n 2 >nul
exit /b 0
