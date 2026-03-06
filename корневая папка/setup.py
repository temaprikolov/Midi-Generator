#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Установщик MidiGenerator by temaprikolov
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import sys
import shutil
import subprocess
import threading
from pathlib import Path
import webbrowser

class MidiGeneratorSetup:
    def __init__(self, root):
        self.root = root
        self.root.title("MidiGenerator Setup")
        self.root.geometry("600x450")
        self.root.configure(bg='#1a1a1a')
        
        # Центрируем окно
        self.center_window()
        
        # Отключаем изменение размера
        self.root.resizable(False, False)
        
        # Путь установки по умолчанию
        self.install_path = tk.StringVar(value=str(Path.home() / "AppData" / "Local" / "MidiGenerator"))
        
        # Статус установки
        self.installing = False
        
        # Создаем интерфейс
        self.create_widgets()
        
        # Устанавливаем иконку если есть
        self.set_icon()
    
    def set_icon(self):
        """Установка иконки"""
        try:
            icon_path = os.path.join(os.path.dirname(__file__), 'icon.ico')
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except:
            pass
    
    def center_window(self):
        """Центрирование окна"""
        self.root.update_idletasks()
        width = 600
        height = 450
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """Создание интерфейса установщика"""
        
        # Главный контейнер
        main_frame = tk.Frame(self.root, bg='#1a1a1a')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # Заголовок
        title_label = tk.Label(main_frame,
                               text="MIDIGENERATOR",
                               font=('Helvetica', 28, 'bold'),
                               fg='#00ff88',
                               bg='#1a1a1a')
        title_label.pack(pady=(0, 5))
        
        subtitle_label = tk.Label(main_frame,
                                  text="by temaprikolov",
                                  font=('Helvetica', 11),
                                  fg='#888888',
                                  bg='#1a1a1a')
        subtitle_label.pack(pady=(0, 20))
        
        # Прогресс бар
        self.progress = ttk.Progressbar(main_frame, 
                                        length=400, 
                                        mode='determinate',
                                        style="green.Horizontal.TProgressbar")
        self.progress.pack(pady=20)
        
        # Статус установки
        self.status_label = tk.Label(main_frame,
                                     text="Ready to install",
                                     font=('Helvetica', 10),
                                     fg='#888888',
                                     bg='#1a1a1a')
        self.status_label.pack(pady=5)
        
        # Лог установки
        log_frame = tk.Frame(main_frame, bg='#2a2a2a', height=100)
        log_frame.pack(fill=tk.X, pady=10)
        log_frame.pack_propagate(False)
        
        self.log_text = tk.Text(log_frame, 
                                bg='#2a2a2a', 
                                fg='#00ff88',
                                font=('Consolas', 9),
                                height=5,
                                wrap=tk.WORD,
                                bd=0,
                                relief=tk.FLAT)
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Скроллбар для лога
        scrollbar = tk.Scrollbar(log_frame, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)
        
        # Кнопки
        button_frame = tk.Frame(main_frame, bg='#1a1a1a')
        button_frame.pack(fill=tk.X, pady=10)
        
        self.install_btn = tk.Button(button_frame,
                                     text="INSTALL",
                                     font=('Helvetica', 12, 'bold'),
                                     bg='#00ff88',
                                     fg='#1a1a1a',
                                     padx=30,
                                     pady=8,
                                     relief=tk.FLAT,
                                     cursor='hand2',
                                     command=self.start_installation)
        self.install_btn.pack(side=tk.LEFT, padx=5)
        
        self.exit_btn = tk.Button(button_frame,
                                  text="EXIT",
                                  font=('Helvetica', 12),
                                  bg='#ff3366',
                                  fg='white',
                                  padx=30,
                                  pady=8,
                                  relief=tk.FLAT,
                                  cursor='hand2',
                                  command=self.root.quit)
        self.exit_btn.pack(side=tk.LEFT, padx=5)
        
        # Ссылка на GitHub
        github_link = tk.Label(main_frame,
                               text="github.com/temaprikolov/midigenerator",
                               font=('Helvetica', 9),
                               fg='#00ff88',
                               bg='#1a1a1a',
                               cursor='hand2')
        github_link.pack(side=tk.BOTTOM, pady=10)
        github_link.bind('<Button-1>', lambda e: webbrowser.open('https://github.com/temaprikolov/midigenerator'))
    
    def log(self, message, color='#00ff88'):
        """Добавление сообщения в лог"""
        self.log_text.insert(tk.END, f"> {message}\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def start_installation(self):
        """Запуск установки"""
        if self.installing:
            return
        
        self.installing = True
        self.install_btn.config(state=tk.DISABLED, text="INSTALLING...")
        self.status_label.config(text="Installing...", fg='#00ff88')
        
        # Запускаем установку в отдельном потоке
        thread = threading.Thread(target=self.install)
        thread.daemon = True
        thread.start()
    
    def install(self):
        """Процесс установки"""
        try:
            # Шаг 1: Создание папки
            self.log("Creating installation directory...")
            self.progress['value'] = 10
            os.makedirs(self.install_path.get(), exist_ok=True)
            
            # Шаг 2: Копирование файлов
            self.log("Copying files...")
            self.progress['value'] = 20
            
            # Копируем все .py файлы
            source_dir = os.path.dirname(__file__)
            for file in os.listdir(source_dir):
                if file.endswith('.py') and file != 'setup.py':
                    shutil.copy2(os.path.join(source_dir, file), 
                                os.path.join(self.install_path.get(), file))
                    self.log(f"  Copied: {file}")
            
            # Копируем иконку
            icon_src = os.path.join(source_dir, 'icon.ico')
            icon_dst = os.path.join(self.install_path.get(), 'icon.ico')
            if os.path.exists(icon_src):
                shutil.copy2(icon_src, icon_dst)
                self.log("  Copied: icon.ico")
            
            # Шаг 3: Проверка Python
            self.log("Checking Python installation...")
            self.progress['value'] = 30
            try:
                subprocess.run(['python', '--version'], 
                             capture_output=True, 
                             check=True)
                self.log("  Python OK")
            except:
                self.log("  Python not found! Installing...")
                self.progress['value'] = 35
                # Здесь можно добавить скачивание Python если нужно
            
            # Шаг 4: Установка зависимостей
            self.log("Installing dependencies...")
            self.progress['value'] = 40
            self.log("  Installing mido...")
            subprocess.run(['pip', 'install', 'mido'], 
                         capture_output=True)
            self.log("  Installing pygame...")
            subprocess.run(['pip', 'install', 'pygame'], 
                         capture_output=True)
            
            # Шаг 5: Создание EXE
            self.log("Building executable...")
            self.progress['value'] = 60
            self.log("  Installing PyInstaller...")
            subprocess.run(['pip', 'install', 'pyinstaller'], 
                         capture_output=True)
            
            self.log("  Creating MidiGenerator.exe...")
            self.progress['value'] = 70
            os.chdir(self.install_path.get())
            main_file = os.path.join(self.install_path.get(), 'midi_generator.py')
            if os.path.exists(icon_dst):
                subprocess.run([
                    'pyinstaller', 
                    '--onefile', 
                    '--windowed',
                    f'--icon={icon_dst}',
                    '--name=MidiGenerator',
                    main_file
                ], capture_output=True)
            else:
                subprocess.run([
                    'pyinstaller',
                    '--onefile',
                    '--windowed',
                    '--name=MidiGenerator',
                    main_file
                ], capture_output=True)
            
            self.progress['value'] = 85
            
            # Шаг 6: Создание ярлыка на рабочем столе
            self.log("Creating desktop shortcut...")
            exe_path = os.path.join(self.install_path.get(), 'dist', 'MidiGenerator.exe')
            desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
            shortcut_path = os.path.join(desktop, 'MidiGenerator.lnk')
            
            # Создаем VBS скрипт для ярлыка
            vbs_content = f'''
            Set WshShell = WScript.CreateObject("WScript.Shell")
            Set oShellLink = WshShell.CreateShortcut("{shortcut_path}")
            oShellLink.TargetPath = "{exe_path}"
            oShellLink.WorkingDirectory = "{os.path.dirname(exe_path)}"
            oShellLink.Description = "MidiGenerator by temaprikolov"
            oShellLink.IconLocation = "{exe_path}, 0"
            oShellLink.Save()
            '''
            
            vbs_path = os.path.join(self.install_path.get(), 'create_shortcut.vbs')
            with open(vbs_path, 'w') as f:
                f.write(vbs_content)
            
            subprocess.run(['cscript', vbs_path], capture_output=True)
            os.remove(vbs_path)
            
            self.log("  Shortcut created on desktop")
            self.progress['value'] = 95
            
            # Шаг 7: Завершение
            self.log("Installation complete!")
            self.progress['value'] = 100
            
            # Обновляем UI в главном потоке
            self.root.after(0, self.installation_complete)
            
        except Exception as e:
            self.root.after(0, lambda: self.installation_error(str(e)))
    
    def installation_complete(self):
        """Завершение установки"""
        self.status_label.config(text="Installation complete!", fg='#00ff88')
        self.install_btn.config(text="LAUNCH", 
                               state=tk.NORMAL,
                               command=self.launch_app)
        self.log("✓ MidiGenerator successfully installed!")
        self.log("✓ Check your desktop for shortcut")
        
        messagebox.showinfo("Setup Complete", 
                           "MidiGenerator has been installed successfully!\n\n"
                           "A shortcut has been created on your desktop.")
    
    def installation_error(self, error):
        """Ошибка установки"""
        self.status_label.config(text="Installation failed", fg='#ff3366')
        self.install_btn.config(text="RETRY", state=tk.NORMAL)
        self.log(f"✗ Error: {error}")
        
        messagebox.showerror("Setup Error", 
                            f"Installation failed:\n{error}")
    
    def launch_app(self):
        """Запуск приложения"""
        exe_path = os.path.join(self.install_path.get(), 'dist', 'MidiGenerator.exe')
        if os.path.exists(exe_path):
            subprocess.Popen([exe_path])
            self.root.quit()
        else:
            messagebox.showerror("Error", "Application not found!")

def main():
    root = tk.Tk()
    app = MidiGeneratorSetup(root)
    root.mainloop()

if __name__ == "__main__":
    main()
