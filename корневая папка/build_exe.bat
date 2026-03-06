@echo off
chcp 65001 >nul
title Сборка MidiGenerator Setup
color 0A

echo ========================================
echo    Сборка установщика MidiGenerator
echo ========================================
echo.

:: Используем полный путь к pyinstaller
set PYINSTALLER_PATH=C:\Users\vvsxl\AppData\Roaming\Python\Python312\Scripts\pyinstaller

:: Проверяем существует ли pyinstaller
if not exist "%PYINSTALLER_PATH%" (
    echo [ERROR] PyInstaller не найден!
    echo.
    echo Установка PyInstaller...
    pip install pyinstaller
)

:: Сборка
echo [1/3] Сборка основного приложения...
python -m PyInstaller --onefile --windowed --icon=icon.ico --name="MidiGenerator" midi_generator.py

echo [2/3] Сборка установщика...
python -m PyInstaller --onefile --windowed --icon=icon.ico --name="MidiGenerator_Setup" setup.py

echo [3/3] Копирование файлов...
if not exist "dist\installer" mkdir dist\installer

:: Копируем все необходимые файлы
copy "midi_generator.py" "dist\installer\" >nul
copy "setup.py" "dist\installer\" >nul
copy "icon.ico" "dist\installer\" >nul
copy "installer.bat" "dist\installer\" >nul
copy "README.md" "dist\installer\" >nul

echo.
echo ========================================
echo    Сборка завершена!
echo ========================================
echo.
echo Файлы установщика в папке: dist\installer
echo Готовый установщик: dist\MidiGenerator_Setup.exe
echo.
pause