#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
MidiGenerator by temaprikolov - Рабочая версия
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import random
import os
import sys
import tempfile
import threading
import time

# Пытаемся импортировать MIDI библиотеки
try:
    import mido
    from mido import MidiFile, MidiTrack, Message
    MIDO_AVAILABLE = True
except ImportError:
    MIDO_AVAILABLE = False
    print("Библиотека mido не установлена. Установите: pip install mido")

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False
    print("Библиотека pygame не установлена. Установите: pip install pygame")

class MidiGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MidiGenerator")
        self.root.geometry("800x600")
        self.root.configure(bg='#1a1a1a')
        
        # Центрируем окно
        self.center_window()
        
        # Отключаем изменение размера
        self.root.resizable(False, False)
        
        # Переменные
        self.current_type = tk.StringVar(value="melody")
        self.current_midi = None
        self.temp_file = None
        self.is_playing = False
        
        # Стили
        self.setup_styles()
        
        # Создаем интерфейс
        self.create_widgets()
        
        # Инициализируем pygame если доступен
        if PYGAME_AVAILABLE:
            try:
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            except:
                pass
    
    def center_window(self):
        """Центрирование окна"""
        self.root.update_idletasks()
        width = 800
        height = 600
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_styles(self):
        """Настройка минималистичных стилей"""
        self.colors = {
            'bg': '#1a1a1a',
            'surface': '#2a2a2a',
            'primary': '#00ff88',
            'secondary': '#ff3366',
            'text': '#ffffff',
            'text_secondary': '#888888',
            'border': '#333333'
        }
        
        style = ttk.Style()
        style.theme_use('clam')
        
        # Настройка стилей для ttk виджетов
        style.configure('Title.TLabel', 
                       font=('Helvetica', 28, 'bold'),
                       foreground=self.colors['primary'],
                       background=self.colors['bg'])
        
        style.configure('Subtitle.TLabel',
                       font=('Helvetica', 10),
                       foreground=self.colors['text_secondary'],
                       background=self.colors['bg'])
    
    def create_widgets(self):
        """Создание минималистичного интерфейса"""
        
        # Главный контейнер
        main_frame = tk.Frame(self.root, bg=self.colors['bg'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=30)
        
        # Заголовок
        title_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        title_frame.pack(pady=(0, 30))
        
        title = tk.Label(title_frame, 
                        text="MIDI GENERATOR",
                        font=('Helvetica', 32, 'bold'),
                        fg=self.colors['primary'],
                        bg=self.colors['bg'])
        title.pack()
        
        subtitle = tk.Label(title_frame,
                           text="by temaprikolov",
                           font=('Helvetica', 11),
                           fg=self.colors['text_secondary'],
                           bg=self.colors['bg'])
        subtitle.pack()
        
        # Селектор типа (минималистичные кнопки)
        type_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        type_frame.pack(pady=20)
        
        self.type_buttons = {}
        types = [
            ("Melody", "melody", 0),
            ("Drums", "drums", 1),
            ("Bass", "bass", 2),
            ("Chords", "chords", 3)
        ]
        
        for text, value, col in types:
            btn = tk.Button(type_frame,
                           text=text,
                           font=('Helvetica', 12),
                           width=10,
                           height=2,
                           bg=self.colors['surface'],
                           fg=self.colors['text'],
                           activebackground=self.colors['primary'],
                           activeforeground=self.colors['bg'],
                           relief='flat',
                           command=lambda v=value: self.select_type(v))
            btn.grid(row=0, column=col, padx=5)
            self.type_buttons[value] = btn
        
        # Выделяем выбранный тип
        self.select_type("melody")
        
        # Кнопка генерации
        self.generate_btn = tk.Button(main_frame,
                                      text="GENERATE",
                                      font=('Helvetica', 14, 'bold'),
                                      bg=self.colors['primary'],
                                      fg=self.colors['bg'],
                                      activebackground=self.colors['secondary'],
                                      activeforeground=self.colors['bg'],
                                      width=20,
                                      height=2,
                                      relief='flat',
                                      cursor='hand2',
                                      command=self.generate_midi)
        self.generate_btn.pack(pady=30)
        
        # Панель предпросмотра
        preview_frame = tk.Frame(main_frame,
                                bg=self.colors['surface'],
                                relief='flat',
                                bd=1)
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Информация о треке
        self.info_label = tk.Label(preview_frame,
                                   text="No MIDI generated",
                                   font=('Helvetica', 11),
                                   fg=self.colors['text_secondary'],
                                   bg=self.colors['surface'])
        self.info_label.pack(pady=15)
        
        # Минималистичная визуализация
        self.canvas = tk.Canvas(preview_frame,
                               height=100,
                               bg='#000000',
                               highlightthickness=0,
                               relief='flat')
        self.canvas.pack(fill=tk.X, padx=20, pady=10)
        
        # Кнопки управления
        control_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        control_frame.pack(pady=20)
        
        button_style = {
            'font': ('Helvetica', 10),
            'width': 12,
            'height': 1,
            'bg': self.colors['surface'],
            'fg': self.colors['text'],
            'activebackground': self.colors['primary'],
            'activeforeground': self.colors['bg'],
            'relief': 'flat'
        }
        
        self.preview_btn = tk.Button(control_frame,
                                     text="▶ PLAY",
                                     **button_style,
                                     state=tk.DISABLED,
                                     command=self.preview_midi)
        self.preview_btn.grid(row=0, column=0, padx=5)
        
        self.regenerate_btn = tk.Button(control_frame,
                                       text="↻ REGENERATE",
                                       **button_style,
                                       state=tk.DISABLED,
                                       command=self.generate_midi)
        self.regenerate_btn.grid(row=0, column=1, padx=5)
        
        self.save_btn = tk.Button(control_frame,
                                 text="💾 SAVE",
                                 **button_style,
                                 state=tk.DISABLED,
                                 command=self.save_midi)
        self.save_btn.grid(row=0, column=2, padx=5)
        
        # Статус бар
        status_frame = tk.Frame(main_frame, bg=self.colors['bg'], height=20)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, pady=(10, 0))
        
        self.status_label = tk.Label(status_frame,
                                    text="Ready",
                                    font=('Helvetica', 9),
                                    fg=self.colors['text_secondary'],
                                    bg=self.colors['bg'],
                                    anchor='w')
        self.status_label.pack(fill=tk.X)
    
    def select_type(self, value):
        """Выбор типа генерации"""
        self.current_type.set(value)
        
        # Обновляем стили кнопок
        for btn_value, btn in self.type_buttons.items():
            if btn_value == value:
                btn.config(bg=self.colors['primary'], fg=self.colors['bg'])
            else:
                btn.config(bg=self.colors['surface'], fg=self.colors['text'])
        
        self.status_label.config(text=f"Selected: {value}")
    
    def generate_midi(self):
        """Генерация MIDI файла"""
        if not MIDO_AVAILABLE:
            messagebox.showerror("Error", 
                                "MIDI library not installed.\nPlease install: pip install mido")
            return
        
        midi_type = self.current_type.get()
        
        # Генерируем MIDI
        try:
            if midi_type == "melody":
                self.current_midi = self.generate_melody()
            elif midi_type == "drums":
                self.current_midi = self.generate_drums()
            elif midi_type == "bass":
                self.current_midi = self.generate_bass()
            elif midi_type == "chords":
                self.current_midi = self.generate_chords()
            
            # Сохраняем во временный файл
            self.temp_file = os.path.join(tempfile.gettempdir(), f"midi_preview_{random.randint(1000,9999)}.mid")
            self.current_midi.save(self.temp_file)
            
            # Обновляем интерфейс
            self.info_label.config(text=f"Generated: {midi_type} pattern #{random.randint(1000, 9999)}",
                                  fg=self.colors['primary'])
            
            self.preview_btn.config(state=tk.NORMAL)
            self.regenerate_btn.config(state=tk.NORMAL)
            self.save_btn.config(state=tk.NORMAL)
            
            # Рисуем визуализацию
            self.draw_preview(midi_type)
            
            self.status_label.config(text=f"MIDI generated successfully")
            
        except Exception as e:
            messagebox.showerror("Error", f"Generation failed: {str(e)}")
            self.status_label.config(text="Generation failed")
    
    def generate_melody(self):
        """Генерация простой мелодии"""
        mid = MidiFile()
        track = MidiTrack()
        mid.tracks.append(track)
        
        # Нота в C major
        notes = [60, 62, 64, 65, 67, 69, 71, 72]  # C4-C5
        track.append(Message('program_change', program=1, time=0))
        
        time = 0
        for i in range(16):
            note = random.choice(notes)
            duration = random.choice([240, 480])
            velocity = random.randint(70, 100)
            
            track.append(Message('note_on', note=note, velocity=velocity, time=time))
            track.append(Message('note_off', note=note, velocity=velocity, time=duration))
            time = 0
        
        return mid
    
    def generate_drums(self):
        """Генерация драм-паттерна"""
        mid = MidiFile()
        track = MidiTrack()
        mid.tracks.append(track)
        
        # Стандартные драм-ноты
        kick = 36
        snare = 38
        hihat = 42
        
        # Простой паттерн
        for i in range(16):
            time = 120 if i > 0 else 0
            
            # Kick on 1, 5, 9, 13
            if i in [0, 4, 8, 12]:
                track.append(Message('note_on', channel=9, note=kick, velocity=100, time=time))
                track.append(Message('note_off', channel=9, note=kick, velocity=100, time=60))
            # Snare on 4, 8, 12, 16
            elif i in [3, 7, 11, 15]:
                track.append(Message('note_on', channel=9, note=snare, velocity=90, time=time))
                track.append(Message('note_off', channel=9, note=snare, velocity=90, time=60))
            # Hihat on all
            else:
                track.append(Message('note_on', channel=9, note=hihat, velocity=70, time=time))
                track.append(Message('note_off', channel=9, note=hihat, velocity=70, time=60))
        
        return mid
    
    def generate_bass(self):
        """Генерация басовой линии"""
        mid = MidiFile()
        track = MidiTrack()
        mid.tracks.append(track)
        
        # Басовые ноты (на октаву ниже)
        notes = [36, 38, 40, 41, 43, 45, 47, 48]
        track.append(Message('program_change', program=33, time=0))
        
        time = 0
        for i in range(16):
            note = random.choice(notes)
            track.append(Message('note_on', note=note, velocity=90, time=time))
            track.append(Message('note_off', note=note, velocity=90, time=480))
            time = 0
        
        return mid
    
    def generate_chords(self):
        """Генерация аккордов"""
        mid = MidiFile()
        track = MidiTrack()
        mid.tracks.append(track)
        
        # Простые мажорные аккорды
        chords = [
            [60, 64, 67],  # C
            [62, 66, 69],  # D
            [64, 67, 71],  # E
            [65, 69, 72],  # F
            [67, 71, 74],  # G
        ]
        
        track.append(Message('program_change', program=1, time=0))
        
        time = 0
        for i in range(8):
            chord = random.choice(chords)
            # Играем аккорд
            for note in chord:
                track.append(Message('note_on', note=note, velocity=70, time=time))
                track.append(Message('note_off', note=note, velocity=70, time=960))
                time = 0
            time = 960
        
        return mid
    
    def draw_preview(self, midi_type):
        """Минималистичная визуализация"""
        self.canvas.delete("all")
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        
        if width < 10:
            width = 700
            height = 100
        
        # Очистка
        self.canvas.create_rectangle(0, 0, width, height, fill='#000000', outline='')
        
        # Рисуем визуализацию в зависимости от типа
        if midi_type == "melody":
            for i in range(12):
                x = 50 + i * 50
                h = random.randint(20, 80)
                self.canvas.create_rectangle(x-10, height-h, x+10, height-10,
                                           fill=self.colors['primary'], outline='')
        
        elif midi_type == "drums":
            for i in range(16):
                x = 20 + i * 40
                if i % 4 == 0:
                    self.canvas.create_oval(x-10, height-40, x+10, height-20,
                                           fill=self.colors['secondary'], outline='')
                elif i % 4 == 2:
                    self.canvas.create_oval(x-10, height-60, x+10, height-40,
                                           fill=self.colors['primary'], outline='')
                else:
                    self.canvas.create_line(x, height-20, x, height-60,
                                          fill='#ffffff', width=3)
        
        elif midi_type == "bass":
            for i in range(8):
                x = 50 + i * 80
                self.canvas.create_rectangle(x-20, height-80, x+20, height-20,
                                           fill=self.colors['primary'], outline='')
        
        elif midi_type == "chords":
            for i in range(4):
                x = 100 + i * 150
                for j in range(3):
                    self.canvas.create_rectangle(x-30 + j*20, height-70, x-20 + j*20, height-20,
                                               fill=self.colors['primary'], outline='')
    
    def preview_midi(self):
        """Прослушивание MIDI"""
        if not PYGAME_AVAILABLE:
            messagebox.showinfo("Preview", 
                              "Preview requires pygame.\nInstall: pip install pygame")
            return
        
        if not self.temp_file or not os.path.exists(self.temp_file):
            return
        
        if self.is_playing:
            pygame.mixer.music.stop()
            self.is_playing = False
            self.preview_btn.config(text="▶ PLAY")
            return
        
        try:
            pygame.mixer.music.load(self.temp_file)
            pygame.mixer.music.play()
            self.is_playing = True
            self.preview_btn.config(text="⏸ STOP")
            
            # Проверяем когда закончится
            def check_playing():
                while pygame.mixer.music.get_busy():
                    time.sleep(0.1)
                self.is_playing = False
                self.preview_btn.config(text="▶ PLAY")
            
            thread = threading.Thread(target=check_playing)
            thread.daemon = True
            thread.start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Playback failed: {str(e)}")
    
    def save_midi(self):
        """Сохранение MIDI файла"""
        if not self.current_midi:
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".mid",
            filetypes=[("MIDI files", "*.mid"), ("All files", "*.*")],
            initialfile=f"{self.current_type.get()}_pattern_{random.randint(1000, 9999)}.mid"
        )
        
        if filename:
            try:
                self.current_midi.save(filename)
                messagebox.showinfo("Success", f"MIDI saved to:\n{filename}")
                self.status_label.config(text=f"Saved: {os.path.basename(filename)}")
            except Exception as e:
                messagebox.showerror("Error", f"Save failed: {str(e)}")

def main():
    root = tk.Tk()
    app = MidiGeneratorApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
