@echo off
title ThreatScan AI — Retrain URL Phishing Machine Learning Model
color 0A
cls

echo ============================================================
echo   ThreatScan AI  -  URL Risk Model Training Pipeline
echo   Dataset: pirocheto/phishing-url (11,430 Real URLs)
echo ============================================================
echo.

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
where python >nul 2>nul
if %ERRORLEVEL% equ 0 (
    set "PY_EXE=python"
    goto :PYTHON_READY
)

echo [ERROR] Python not found.
pause
exit /b 1

:PYTHON_READY
cd /d "%~dp0"
echo [INFO] Running URL Risk Model training script...
echo.
"%PY_EXE%" ml_training\train_url_model.py
echo.
echo ============================================================
echo   Training Completed! Model and dataset updated:
echo   - ml_training\models\url_risk_model.json
echo   - ml_training\models\feature_schema.json
echo   - Real_URLs_Phishing_Dataset.xlsx
echo ============================================================
echo.
pause
