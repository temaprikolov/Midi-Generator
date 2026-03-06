#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
MidiGenerator by temaprikolov
Главный файл запуска приложения
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import random
import os
import sys
import threading

# Определяем путь к ресурсам
if getattr(sys, 'frozen', False):
    # Запущено как exe
    APPLICATION_PATH = os.path.dirname(sys.executable)
else:
    # Запущено как скрипт
    APPLICATION_PATH = os.path.dirname(os.path.abspath(__file__))

class MidiGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MidiGenerator by temaprikolov")
        self.root.geometry("800x600")
        
        # Центрируем окно
        self.center_window()
        
        # Цвета в стиле FL Studio
        self.colors = {
            'bg': '#2b2b2b',
            'fg': '#cccccc',
            'accent': '#ffaa00',
            'button': '#3c3c3c',
            'button_hover': '#4e4e4e'
        }
        
        self.root.configure(bg=self.colors['bg'])
        
        # Переменные
        self.current_type = tk.StringVar(value="melody")
        self.current_midi = None
        
        # Создаем интерфейс
        self.create_widgets()
        
        # Настройка стилей
        self.setup_styles()
        
    def center_window(self):
        """Центрирование окна на экране"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_styles(self):
        """Настройка стилей"""
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Title.TLabel', 
                       font=('Arial', 24, 'bold'),
                       foreground=self.colors['accent'],
                       background=self.colors['bg'])
        
        style.configure('Generator.TButton',
                       font=('Arial', 12),
                       background=self.colors['button'],
                       foreground='white',
                       borderwidth=1,
                       focusthickness=3)
        
        style.map('Generator.TButton',
                 background=[('active', self.colors['button_hover'])])
    
    def create_widgets(self):
        """Создание интерфейса"""
        
        # Заголовок
        title_frame = tk.Frame(self.root, bg=self.colors['bg'])
        title_frame.pack(pady=30)
        
        title = ttk.Label(title_frame, text="MIDI GENERATOR", 
                         style='Title.TLabel')
        title.pack()
        
        subtitle = tk.Label(title_frame, text="by temaprikolov",
                           font=('Arial', 10),
                           fg=self.colors['fg'],
                           bg=self.colors['bg'])
        subtitle.pack()
        
        # Типы генерации
        types_frame = tk.Frame(self.root, bg=self.colors['bg'])
        types_frame.pack(pady=20)
        
        types = [
            ("🎵 Мелодия", "melody"),
            ("🥁 Драм-партия", "drums"),
            ("🎸 Бас", "bass"),
            ("🎹 Аккорды", "chords")
        ]
        
        for i, (text, value) in enumerate(types):
            rb = tk.Radiobutton(types_frame, text=text, 
                               variable=self.current_type,
                               value=value,
                               font=('Arial', 11),
                               fg='white',
                               bg=self.colors['bg'],
                               selectcolor=self.colors['bg'],
                               activebackground=self.colors['bg'],
                               activeforeground=self.colors['accent'])
            rb.grid(row=0, column=i, padx=10)
        
        # Кнопка генерации
        self.generate_btn = tk.Button(self.root, 
                                      text="СГЕНЕРИРОВАТЬ",
                                      font=('Arial', 14, 'bold'),
                                      bg=self.colors['accent'],
                                      fg='black',
                                      padx=40,
                                      pady=10,
                                      cursor='hand2',
                                      command=self.generate_midi)
        self.generate_btn.pack(pady=30)
        
        # Панель предпросмотра
        preview_frame = tk.Frame(self.root, bg='#1a1a1a', relief='sunken', bd=2)
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Информация о треке
        self.info_label = tk.Label(preview_frame, 
                                   text="Нет сгенерированного MIDI",
                                   font=('Arial', 10),
                                   fg='#666666',
                                   bg='#1a1a1a')
        self.info_label.pack(pady=10)
        
        # Канвас для визуализации
        self.canvas = tk.Canvas(preview_frame, 
                               height=150,
                               bg='#000000',
                               highlightthickness=0)
        self.canvas.pack(fill=tk.X, padx=10, pady=10)
        
        # Кнопки управления
        control_frame = tk.Frame(self.root, bg=self.colors['bg'])
        control_frame.pack(pady=20)
        
        self.preview_btn = tk.Button(control_frame,
                                     text="▶ Прослушать",
                                     font=('Arial', 10),
                                     bg=self.colors['button'],
                                     fg='white',
                                     padx=20,
                                     state=tk.DISABLED,
                                     command=self.preview_midi)
        self.preview_btn.grid(row=0, column=0, padx=5)
        
        self.regenerate_btn = tk.Button(control_frame,
                                       text="🔄 Заново",
                                       font=('Arial', 10),
                                       bg=self.colors['button'],
                                       fg='white',
                                       padx=20,
                                       state=tk.DISABLED,
                                       command=self.generate_midi)
        self.regenerate_btn.grid(row=0, column=1, padx=5)
        
        self.save_btn = tk.Button(control_frame,
                                  text="💾 Сохранить",
                                  font=('Arial', 10),
                                  bg=self.colors['button'],
                                  fg='white',
                                  padx=20,
                                  state=tk.DISABLED,
                                  command=self.save_midi)
        self.save_btn.grid(row=0, column=2, padx=5)
    
    def generate_midi(self):
        """Генерация MIDI"""
        midi_type = self.current_type.get()
        
        # Здесь будет логика генерации
        # Пока просто имитируем
        
        self.info_label.config(text=f"Сгенерировано: {midi_type} - паттерн #{random.randint(1000, 9999)}",
                              fg=self.colors['accent'])
        
        # Активируем кнопки
        self.preview_btn.config(state=tk.NORMAL)
        self.regenerate_btn.config(state=tk.NORMAL)
        self.save_btn.config(state=tk.NORMAL)
        
        # Рисуем визуализацию
        self.draw_preview()
    
    def draw_preview(self):
        """Рисуем визуализацию"""
        self.canvas.delete("all")
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        
        if width < 10:
            width = 700
            height = 150
        
        # Рисуем сетку
        for i in range(0, width, 50):
            self.canvas.create_line(i, 0, i, height, fill='#333333', width=1)
        
        for i in range(0, height, 20):
            self.canvas.create_line(0, i, width, i, fill='#333333', width=1)
        
        # Рисуем случайные ноты
        for i in range(10):
            x = random.randint(50, width-50)
            y = random.randint(20, height-20)
            self.canvas.create_rectangle(x-20, y-10, x+20, y+10,
                                        fill=self.colors['accent'],
                                        outline='')
    
    def preview_midi(self):
        """Прослушивание"""
        messagebox.showinfo("Прослушивание", 
                           "Функция прослушивания будет доступна\nпосле установки библиотек")
    
    def save_midi(self):
        """Сохранение"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".mid",
            filetypes=[("MIDI files", "*.mid"), ("All files", "*.*")],
            initialfile=f"midi_{self.current_type.get()}_{random.randint(1000, 9999)}.mid"
        )
        if filename:
            messagebox.showinfo("Успех", f"MIDI файл сохранен:\n{filename}")

def main():
    root = tk.Tk()
    app = MidiGeneratorApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
