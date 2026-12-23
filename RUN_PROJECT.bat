@echo off
title ThreatScan AI Platform Launcher
color 0B
cls

echo ============================================================
echo       ThreatScan AI  -  Full Stack Platform Launcher
echo       Course: 221601907 Capstone Project - II
echo ============================================================
echo.

echo [SETUP] Checking ports 8500 and 5200...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8500 ^| findstr LISTENING') do taskkill /f /pid %%a >nul 2>nul
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5200 ^| findstr LISTENING') do taskkill /f /pid %%a >nul 2>nul

set "PY_EXE="
if exist "%~dp0backend\venv\Scripts\python.exe" (
    set "PY_EXE=%~dp0backend\venv\Scripts\python.exe"
    goto :PYTHON_READY
)
if exist "C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\backend\venv\Scripts\python.exe" (
    set "PY_EXE=C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\backend\venv\Scripts\python.exe"
    goto :PYTHON_READY
)
if exist "%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe" (
    set "PY_EXE=%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe"
    goto :PYTHON_READY
)
if exist "C:\Users\yashu\AppData\Local\Python\pythoncore-3.14-64\python.exe" (
    set "PY_EXE=C:\Users\yashu\AppData\Local\Python\pythoncore-3.14-64\python.exe"
    goto :PYTHON_READY
)
if exist "%LOCALAPPDATA%\Programs\Python\Python314\python.exe" (
    set "PY_EXE=%LOCALAPPDATA%\Programs\Python\Python314\python.exe"
    goto :PYTHON_READY
)
if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" (
    set "PY_EXE=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
    goto :PYTHON_READY
)
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set "PY_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    goto :PYTHON_READY
)
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
    set "PY_EXE=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    goto :PYTHON_READY
)
if exist "%LOCALAPPDATA%\Programs\Python\Python310\python.exe" (
    set "PY_EXE=%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
    goto :PYTHON_READY
)
if exist "%ProgramFiles%\Python314\python.exe" (
    set "PY_EXE=%ProgramFiles%\Python314\python.exe"
    goto :PYTHON_READY
)
if exist "%ProgramFiles%\Python313\python.exe" (
    set "PY_EXE=%ProgramFiles%\Python313\python.exe"
    goto :PYTHON_READY
)
if exist "%ProgramFiles%\Python312\python.exe" (
    set "PY_EXE=%ProgramFiles%\Python312\python.exe"
    goto :PYTHON_READY
)
if exist "%ProgramFiles%\Python311\python.exe" (
    set "PY_EXE=%ProgramFiles%\Python311\python.exe"
    goto :PYTHON_READY
)
if exist "%ProgramFiles%\Python310\python.exe" (
    set "PY_EXE=%ProgramFiles%\Python310\python.exe"
    goto :PYTHON_READY
)
where python >nul 2>nul
if %ERRORLEVEL% equ 0 (
    set "PY_EXE=python"
    goto :PYTHON_READY
)
where py >nul 2>nul
if %ERRORLEVEL% equ 0 (
    set "PY_EXE=py"
    goto :PYTHON_READY
)

echo.
echo [ERROR] Python was not found on your system!
echo Please install Python 3.10+ from https://www.python.org/
echo Be sure to check 'Add Python to PATH' during installation.
echo.
pause
exit /b 1

:PYTHON_READY
echo [INFO] Python environment found.
echo.
echo [1/2] Starting ThreatScan Backend API on port 8500...
start "ThreatScan_Backend_8500" cmd /k "title ThreatScan Backend :8500 && cd /d "%~dp0backend" && "%PY_EXE%" -m uvicorn app.main:app --port 8500 --host 127.0.0.1 --reload"

ping 127.0.0.1 -n 4 >nul

echo [2/2] Starting ThreatScan Frontend UI on port 5200...
start "ThreatScan_Frontend_5200" cmd /k "title ThreatScan Frontend :5200 && cd /d "%~dp0" && "%PY_EXE%" frontend\serve_frontend.py"

ping 127.0.0.1 -n 3 >nul

echo.
echo ============================================================
echo   ThreatScan AI Platform is LIVE and RUNNING!
echo   ----------------------------------------------------------
echo   * Main Web Application  : http://localhost:5200
echo   * Admin Dashboard       : http://localhost:5200/admin
echo   * Swagger API Docs      : http://localhost:8500/docs
echo.
echo   * Demo logins (first run once:  python backend\seed_demo.py):
echo     - Admin : admin@threatscan.test   password  Admin@123
echo     - User  : user@threatscan.test    password  User@1234
echo ============================================================
echo.
echo Launching browser at http://localhost:5200/admin ...
start "" http://localhost:5200/admin

echo.
echo   [IMPORTANT] Keep this launcher window OPEN while using ThreatScan AI.
echo   Press any key below to stop all servers and exit.
echo.
pause

echo.
echo [SHUTDOWN] Stopping ThreatScan AI servers...
taskkill /f /fi "WINDOWTITLE eq ThreatScan_Backend_8500*" >nul 2>nul
taskkill /f /fi "WINDOWTITLE eq ThreatScan_Frontend_5200*" >nul 2>nul
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8500 ^| findstr LISTENING') do taskkill /f /pid %%a >nul 2>nul
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5200 ^| findstr LISTENING') do taskkill /f /pid %%a >nul 2>nul
echo [SHUTDOWN] Servers stopped successfully.
ping 127.0.0.1 -n 2 >nul
