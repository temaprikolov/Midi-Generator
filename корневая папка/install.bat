@echo off
title Установка MidiGenerator by temaprikolov
color 0A

echo ========================================
echo    Установка MidiGenerator by temaprikolov
echo ========================================
echo.

:: Проверка Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python не найден!
    echo.
    echo Скачайте Python с https://www.python.org/downloads/
    echo При установке отметьте "Add Python to PATH"
    pause
    exit /b 1
)

echo [OK] Python найден

:: Создание папки для приложения
set INSTALL_DIR=%USERPROFILE%\AppData\Local\MidiGenerator
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

:: Копирование файлов
echo Копирование файлов...
xcopy /E /I /Y "%~dp0*" "%INSTALL_DIR%\" >nul

:: Установка зависимостей
echo Установка зависимостей...
cd /d "%INSTALL_DIR%"
pip install -r requirements.txt

:: Создание ярлыка
echo Создание ярлыка...
powershell -Command "$WS = New-Object -ComObject WScript.Shell; $SC = $WS.CreateShortcut('%USERPROFILE%\Desktop\MidiGenerator.lnk'); $SC.TargetPath = '%INSTALL_DIR%\main.py'; $SC.WorkingDirectory = '%INSTALL_DIR%'; $SC.IconLocation = '%INSTALL_DIR%\icon.ico'; $SC.Save()"

echo.
echo ========================================
echo    Установка завершена!
echo ========================================
echo.
echo Ярлык создан на рабочем столе
echo.
pause