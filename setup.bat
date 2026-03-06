@echo off
title MidiGenerator Setup
color 0A

echo Starting MidiGenerator Installer...
python installer.py

if errorlevel 1 (
    echo.
    echo Error: Python not found!
    echo.
    pause
)