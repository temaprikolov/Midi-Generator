@echo off
chcp 65001 >nul
title Установка библиотек MidiGenerator
color 0A

echo ========================================
echo    Установка библиотек MidiGenerator
echo ========================================
echo.

:: Установка библиотек
echo Установка mido...
pip install mido

echo Установка pygame...
pip install pygame

echo Установка tkinter (обычно уже установлен)...
echo.

:: Проверка установки
echo Проверка установленных библиотек:
echo.
pip list | findstr mido
pip list | findstr pygame

echo.
echo ========================================
echo    Установка завершена!
echo ========================================
echo.
pause