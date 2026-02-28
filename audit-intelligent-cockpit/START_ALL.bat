@echo off
REM Audit Intelligence Cockpit - One-Click Startup Script
REM Double-click to start all services

setlocal enabledelayedexpansion

cd /d "%~dp0"

echo.
echo ============================================================
echo   Audit Intelligence Cockpit - One-Click Start
echo ============================================================
echo.

REM Check if PowerShell is available
powershell -Command "exit" >nul 2>&1
if !errorlevel! neq 0 (
    echo [ERROR] PowerShell not found
    echo.
    echo Please ensure Windows PowerShell or PowerShell Core is installed
    pause
    exit /b 1
)

REM Run PowerShell script with proper encoding
chcp 65001 >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0START_ALL.ps1"

pause
