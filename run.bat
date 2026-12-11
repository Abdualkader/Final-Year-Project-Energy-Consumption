@echo off
setlocal
title EnerVision — Smart Energy Consumption Prediction System

echo ==========================================================================
echo   EnerVision — Smart Energy Consumption Prediction System
echo   Launching automated setup and application runner...
echo ==========================================================================
echo.

cd /d "%~dp0"

powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup_and_run.ps1" %*

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ==========================================================================
    echo   [!] EnerVision launcher exited with error code %ERRORLEVEL%.
    echo ==========================================================================
    pause
)
