#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Простой установщик MidiGenerator
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import shutil
import subprocess
import sys
from pathlib import Path

class SimpleInstaller:
    def __init__(self, root):
        self.root = root
        self.root.title("MidiGenerator Installer")
        self.root.geometry("500x300")
        self.root.configure(bg='#1a1a1a')
        
        # Центрируем окно
        self.center_window()
        
        # Путь установки
        self.install_path = tk.StringVar(value=str(Path.home() / "AppData" / "Local" / "MidiGenerator"))
        
        self.create_widgets()
    
    def center_window(self):
        self.root.update_idletasks()
        width = 500
        height = 300
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        # Заголовок
        title = tk.Label(self.root, 
                        text="MIDIGENERATOR",
                        font=('Helvetica', 24, 'bold'),
                        fg='#00ff88',
                        bg='#1a1a1a')
        title.pack(pady=20)
        
        # Путь установки
        path_frame = tk.Frame(self.root, bg='#1a1a1a')
        path_frame.pack(pady=20, padx=30, fill=tk.X)
        
        tk.Label(path_frame, 
                text="Installation path:",
                fg='#888888',
                bg='#1a1a1a').pack(anchor='w')
        
        path_entry = tk.Entry(path_frame, 
                             textvariable=self.install_path,
                             bg='#2a2a2a',
                             fg='white',
                             bd=0)
        path_entry.pack(fill=tk.X, pady=5, ipady=5)
        
        # Кнопки
        button_frame = tk.Frame(self.root, bg='#1a1a1a')
        button_frame.pack(pady=30)
        
        install_btn = tk.Button(button_frame,
                               text="INSTALL",
                               bg='#00ff88',
                               fg='black',
                               font=('Helvetica', 12, 'bold'),
                               padx=30,
                               pady=10,
                               cursor='hand2',
                               command=self.install)
        install_btn.pack(side=tk.LEFT, padx=5)
        
        exit_btn = tk.Button(button_frame,
                            text="EXIT",
                            bg='#ff3366',
                            fg='white',
                            font=('Helvetica', 12),
                            padx=30,
                            pady=10,
                            cursor='hand2',
                            command=self.root.quit)
        exit_btn.pack(side=tk.LEFT, padx=5)
    
    def install(self):
        """Установка"""
        try:
            # Создаем папку
            os.makedirs(self.install_path.get(), exist_ok=True)
            
            # Копируем файлы
            source_dir = os.path.dirname(__file__)
            files = ['midi_generator.py', 'icon.ico']
            
            for file in files:
                src = os.path.join(source_dir, file)
                dst = os.path.join(self.install_path.get(), file)
                if os.path.exists(src):
                    shutil.copy2(src, dst)
            
            # Создаем ярлык
            desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
            shortcut_path = os.path.join(desktop, 'MidiGenerator.lnk')
            
            vbs_content = f'''
            Set WshShell = WScript.CreateObject("WScript.Shell")
            Set oShellLink = WshShell.CreateShortcut("{shortcut_path}")
            oShellLink.TargetPath = "python"
            oShellLink.Arguments = "{os.path.join(self.install_path.get(), 'midi_generator.py')}"
            oShellLink.WorkingDirectory = "{self.install_path.get()}"
            oShellLink.Description = "MidiGenerator by temaprikolov"
            oShellLink.IconLocation = "{os.path.join(self.install_path.get(), 'icon.ico')}"
            oShellLink.Save()
            '''
            
            vbs_path = os.path.join(self.install_path.get(), 'create_shortcut.vbs')
            with open(vbs_path, 'w') as f:
                f.write(vbs_content)
            
            subprocess.run(['cscript', vbs_path], capture_output=True)
            os.remove(vbs_path)
            
            # Устанавливаем библиотеки
            subprocess.run(['pip', 'install', 'mido', 'pygame'], capture_output=True)
            
            messagebox.showinfo("Success", 
                              "MidiGenerator installed successfully!\n\n"
                              f"Location: {self.install_path.get()}\n"
                              "Shortcut created on desktop")
            
            self.root.quit()
            
        except Exception as e:
            messagebox.showerror("Error", f"Installation failed:\n{str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SimpleInstaller(root)
    root.mainloop()
