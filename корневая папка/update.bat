@echo off
chcp 65001 >nul
title Обновление MidiGenerator
color 0A

echo Обновление MidiGenerator...
echo.

:: Обновление библиотек
pip install --upgrade mido pygame

:: Пересборка EXE
if exist "icon.ico" (
    pyinstaller --onefile --windowed --icon=icon.ico --name "MidiGenerator" midi_generator.py
) else (
    pyinstaller --onefile --windowed --name "MidiGenerator" midi_generator.py
)

echo.
echo Обновление завершено!
pause