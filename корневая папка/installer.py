#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
MidiGenerator Installer
Простой установщик в один клик
"""

import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys
import subprocess
import shutil
import urllib.request
import zipfile
import tempfile
from pathlib import Path

class SimpleInstaller:
    def __init__(self, root):
        self.root = root
        self.root.title("MidiGenerator Setup")
        self.root.geometry("500x400")
        self.root.configure(bg='#1a1a1a')
        
        # Центрируем окно
        self.center_window()
        
        # Запрещаем закрытие во время установки
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Пути
        self.install_path = Path.home() / "AppData" / "Local" / "MidiGenerator"
        self.desktop_path = Path.home() / "Desktop"
        
        # Статус
        self.installing = False
        
        self.create_widgets()
        self.set_icon()
    
    def center_window(self):
        self.root.update_idletasks()
        width = 500
        height = 400
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def set_icon(self):
        try:
            if os.path.exists("icon.ico"):
                self.root.iconbitmap("icon.ico")
        except:
            pass
    
    def on_closing(self):
        if not self.installing:
            self.root.destroy()
        else:
            messagebox.showwarning("Warning", "Please wait for installation to complete")
    
    def create_widgets(self):
        # Логотип
        title_label = tk.Label(self.root,
                               text="🎵 MIDIGENERATOR",
                               font=('Helvetica', 24, 'bold'),
                               fg='#00ff88',
                               bg='#1a1a1a')
        title_label.pack(pady=(30, 5))
        
        subtitle = tk.Label(self.root,
                           text="by temaprikolov",
                           font=('Helvetica', 10),
                           fg='#888888',
                           bg='#1a1a1a')
        subtitle.pack(pady=(0, 20))
        
        # Прогресс
        self.progress = ttk.Progressbar(self.root, 
                                        length=400,
                                        mode='determinate',
                                        style="green.Horizontal.TProgressbar")
        self.progress.pack(pady=20)
        
        # Статус
        self.status_label = tk.Label(self.root,
                                     text="Ready to install",
                                     font=('Helvetica', 11),
                                     fg='#888888',
                                     bg='#1a1a1a')
        self.status_label.pack(pady=10)
        
        # Текущее действие
        self.action_label = tk.Label(self.root,
                                     text="",
                                     font=('Helvetica', 9),
                                     fg='#00ff88',
                                     bg='#1a1a1a')
        self.action_label.pack(pady=5)
        
        # Кнопки
        button_frame = tk.Frame(self.root, bg='#1a1a1a')
        button_frame.pack(pady=20)
        
        self.install_btn = tk.Button(button_frame,
                                     text="🚀 INSTALL",
                                     font=('Helvetica', 14, 'bold'),
                                     bg='#00ff88',
                                     fg='black',
                                     padx=40,
                                     pady=10,
                                     relief='flat',
                                     cursor='hand2',
                                     command=self.start_install)
        self.install_btn.pack()
        
        # Информация
        info_text = """✓ One-click installation
✓ Desktop shortcut will be created
✓ All dependencies included
✓ No additional setup needed"""
        
        info_label = tk.Label(self.root,
                             text=info_text,
                             font=('Helvetica', 9),
                             fg='#666666',
                             bg='#1a1a1a',
                             justify=tk.LEFT)
        info_label.pack(pady=20)
    
    def update_status(self, text, progress=None, action=""):
        """Обновление статуса"""
        self.status_label.config(text=text)
        self.action_label.config(text=action)
        if progress is not None:
            self.progress['value'] = progress
        self.root.update()
    
    def start_install(self):
        """Запуск установки"""
        self.installing = True
        self.install_btn.config(state=tk.DISABLED, text="INSTALLING...")
        self.root.after(100, self.install)
    
    def install(self):
        """Процесс установки"""
        try:
            # Шаг 1: Создание папки
            self.update_status("Creating installation directory...", 10, "📁 Creating folder")
            self.install_path.mkdir(parents=True, exist_ok=True)
            
            # Шаг 2: Копирование файлов
            self.update_status("Copying files...", 20, "📋 Copying application files")
            
            # Копируем основной файл
            main_file = os.path.join(os.path.dirname(__file__), "midi_generator.py")
            if os.path.exists(main_file):
                shutil.copy2(main_file, self.install_path / "midi_generator.py")
            
            # Копируем иконку
            icon_file = os.path.join(os.path.dirname(__file__), "icon.ico")
            if os.path.exists(icon_file):
                shutil.copy2(icon_file, self.install_path / "icon.ico")
            
            # Шаг 3: Проверка Python
            self.update_status("Checking Python...", 30, "🐍 Verifying Python installation")
            try:
                subprocess.run([sys.executable, "--version"], 
                             check=True, 
                             capture_output=True)
            except:
                self.update_status("Python not found!", 30)
                messagebox.showerror("Error", 
                                    "Python is not installed!\n\n"
                                    "Please download and install Python from:\n"
                                    "https://www.python.org/downloads/")
                self.reset_installer()
                return
            
            # Шаг 4: Установка библиотек
            self.update_status("Installing libraries...", 40, "📦 Installing mido and pygame")
            
            # Устанавливаем mido
            self.action_label.config(text="Installing mido...")
            subprocess.run([sys.executable, "-m", "pip", "install", "mido"], 
                         capture_output=True)
            
            # Устанавливаем pygame
            self.action_label.config(text="Installing pygame...")
            subprocess.run([sys.executable, "-m", "pip", "install", "pygame"], 
                         capture_output=True)
            
            # Шаг 5: Установка PyInstaller
            self.update_status("Building executable...", 60, "🔨 Creating application")
            self.action_label.config(text="Installing PyInstaller...")
            subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], 
                         capture_output=True)
            
            # Шаг 6: Сборка EXE
            self.action_label.config(text="Building MidiGenerator.exe...")
            os.chdir(self.install_path)
            
            cmd = [
                sys.executable, "-m", "PyInstaller",
                "--onefile",
                "--windowed",
                "--name", "MidiGenerator",
                "--icon", str(self.install_path / "icon.ico"),
                str(self.install_path / "midi_generator.py")
            ]
            
            result = subprocess.run(cmd, capture_output=True)
            
            if result.returncode != 0:
                raise Exception("Failed to build executable")
            
            # Шаг 7: Копирование EXE
            self.update_status("Finalizing...", 80, "📦 Preparing application")
            exe_source = self.install_path / "dist" / "MidiGenerator.exe"
            exe_dest = self.install_path / "MidiGenerator.exe"
            
            if exe_source.exists():
                shutil.copy2(exe_source, exe_dest)
            
            # Шаг 8: Создание ярлыка на рабочем столе
            self.update_status("Creating desktop shortcut...", 90, "🔗 Creating shortcut")
            self.create_shortcut(exe_dest)
            
            # Шаг 9: Очистка
            self.update_status("Cleaning up...", 95, "🧹 Cleaning temporary files")
            build_dir = self.install_path / "build"
            dist_dir = self.install_path / "dist"
            spec_file = self.install_path / "MidiGenerator.spec"
            
            if build_dir.exists():
                shutil.rmtree(build_dir)
            if dist_dir.exists():
                shutil.rmtree(dist_dir)
            if spec_file.exists():
                spec_file.unlink()
            
            # Завершение
            self.update_status("Installation complete!", 100, "✅ Done!")
            
            messagebox.showinfo("Success", 
                               "✅ MidiGenerator installed successfully!\n\n"
                               f"📍 Location: {self.install_path}\n"
                               f"🖥️  Shortcut created on desktop\n\n"
                               "Click OK to launch the application.")
            
            # Запускаем приложение
            if exe_dest.exists():
                subprocess.Popen([str(exe_dest)])
            
            self.root.quit()
            
        except Exception as e:
            self.update_status("Installation failed!", 0)
            messagebox.showerror("Error", f"Installation failed:\n{str(e)}")
            self.reset_installer()
    
    def create_shortcut(self, target):
        """Создание ярлыка на рабочем столе"""
        shortcut_path = self.desktop_path / "MidiGenerator.lnk"
        
        vbs_content = f'''
        Set WshShell = WScript.CreateObject("WScript.Shell")
        Set oShellLink = WshShell.CreateShortcut("{shortcut_path}")
        oShellLink.TargetPath = "{target}"
        oShellLink.WorkingDirectory = "{self.install_path}"
        oShellLink.Description = "MidiGenerator by temaprikolov"
        oShellLink.IconLocation = "{target}, 0"
        oShellLink.Save()
        '''
        
        vbs_path = self.install_path / "create_shortcut.vbs"
        with open(vbs_path, 'w') as f:
            f.write(vbs_content)
        
        subprocess.run(['cscript', str(vbs_path)], capture_output=True)
        vbs_path.unlink()
    
    def reset_installer(self):
        """Сброс установщика при ошибке"""
        self.installing = False
        self.install_btn.config(state=tk.NORMAL, text="🚀 TRY AGAIN")
        self.progress['value'] = 0

def main():
    root = tk.Tk()
    app = SimpleInstaller(root)
    root.mainloop()

if __name__ == "__main__":
    main()
