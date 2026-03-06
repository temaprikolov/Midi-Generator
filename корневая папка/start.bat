@echo off
chcp 65001 >nul
title MidiGenerator by temaprikolov
color 0A

echo ========================================
echo      MidiGenerator by temaprikolov
echo ========================================
echo.

:: Проверка наличия Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo Please install Python from python.org
    pause
    exit /b 1
)

:: Запуск программы
echo Starting MidiGenerator...
python midi_generator_fixed.py

if errorlevel 1 (
    echo.
    echo [ERROR] Failed to start. Installing dependencies...
    pip install mido pygame
    echo.
    echo Try again...
    python midi_generator_fixed.py
)

pause