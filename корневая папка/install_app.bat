@echo off
chcp 65001 >nul
title Установка MidiGenerator by temaprikolov
color 0A

echo ========================================
echo    Установка MidiGenerator by temaprikolov
echo ========================================
echo.

:: Проверка прав администратора
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo Запустите файл от имени администратора!
    echo Нажмите правой кнопкой мыши - "Запуск от имени администратора"
    pause
    exit /b 1
)

echo [1/5] Проверка Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python не найден!
    echo Скачайте Python с https://www.python.org/downloads/
    echo При установке отметьте "Add Python to PATH"
    pause
    start https://www.python.org/downloads/
    exit /b 1
)
echo [OK] Python найден

echo [2/5] Установка библиотек...
pip install mido pygame
if errorlevel 1 (
    echo [ERROR] Ошибка установки библиотек
    pause
    exit /b 1
)
echo [OK] Библиотеки установлены

echo [3/5] Установка PyInstaller...
pip install pyinstaller
if errorlevel 1 (
    echo [WARNING] PyInstaller не установлен
)

echo [4/5] Создание EXE файла...
if exist "icon.ico" (
    pyinstaller --onefile --windowed --icon=icon.ico --name "MidiGenerator" midi_generator.py
) else (
    pyinstaller --onefile --windowed --name "MidiGenerator" midi_generator.py
)

if not exist "dist\MidiGenerator.exe" (
    echo [ERROR] Ошибка создания EXE
    pause
    exit /b 1
)
echo [OK] EXE файл создан

echo [5/5] Создание ярлыка на рабочем столе...
set SCRIPT="%TEMP%\create_shortcut.vbs"
(
    echo Set WshShell = WScript.CreateObject("WScript.Shell"^)
    echo strDesktop = WshShell.SpecialFolders("Desktop"^)
    echo Set oShellLink = WshShell.CreateShortcut(strDesktop ^& "\MidiGenerator.lnk"^)
    echo oShellLink.TargetPath = "%CD%\dist\MidiGenerator.exe"
    echo oShellLink.WorkingDirectory = "%CD%\dist"
    echo oShellLink.Description = "MidiGenerator by temaprikolov"
    echo oShellLink.IconLocation = "%CD%\dist\MidiGenerator.exe, 0"
    echo oShellLink.Save()
) > %SCRIPT%
cscript /nologo %SCRIPT%
del %SCRIPT%
echo [OK] Ярлык создан

echo.
echo ========================================
echo    Установка завершена!
echo ========================================
echo.
echo Файлы установлены в: %CD%\dist
echo Ярлык создан на рабочем столе
echo.
echo Нажмите любую кнопку для запуска...
pause >nul

:: Запуск приложения
start "" "%CD%\dist\MidiGenerator.exe"