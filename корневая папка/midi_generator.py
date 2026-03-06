#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
MidiGenerator by temaprikolov
Простая рабочая версия
"""

import tkinter as tk
from tkinter import messagebox, filedialog
import random
import os
import sys
import tempfile
import threading
import time

# Определяем путь к ресурсам
if getattr(sys, 'frozen', False):
    APPLICATION_PATH = os.path.dirname(sys.executable)
else:
    APPLICATION_PATH = os.path.dirname(os.path.abspath(__file__))

# Импортируем библиотеки
try:
    import mido
    from mido import MidiFile, MidiTrack, Message
    MIDO_AVAILABLE = True
except ImportError:
    MIDO_AVAILABLE = False

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False

class MidiGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("MidiGenerator")
        self.root.geometry("800x600")
        self.root.configure(bg='#1a1a1a')
        
        # Центрируем окно
        self.center_window()
        
        # Переменные
        self.current_type = "melody"
        self.current_midi = None
        self.temp_file = None
        self.is_playing = False
        
        # Инициализация pygame
        if PYGAME_AVAILABLE:
            try:
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            except:
                pass
        
        # Создаем интерфейс
        self.create_widgets()
        
        # Устанавливаем иконку
        self.set_icon()
    
    def set_icon(self):
        try:
            icon_path = os.path.join(APPLICATION_PATH, 'icon.ico')
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except:
            pass
    
    def center_window(self):
        self.root.update_idletasks()
        width = 800
        height = 600
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        # Заголовок
        title = tk.Label(self.root,
                        text="MIDI GENERATOR",
                        font=('Helvetica', 32, 'bold'),
                        fg='#00ff88',
                        bg='#1a1a1a')
        title.pack(pady=(30, 5))
        
        subtitle = tk.Label(self.root,
                           text="by temaprikolov",
                           font=('Helvetica', 10),
                           fg='#888888',
                           bg='#1a1a1a')
        subtitle.pack(pady=(0, 30))
        
        # Кнопки выбора типа
        type_frame = tk.Frame(self.root, bg='#1a1a1a')
        type_frame.pack(pady=10)
        
        types = [
            ("🎵 Melody", "melody", '#00ff88'),
            ("🥁 Drums", "drums", '#ff3366'),
            ("🎸 Bass", "bass", '#ffaa00'),
            ("🎹 Chords", "chords", '#aa00ff')
        ]
        
        self.type_buttons = {}
        for i, (text, value, color) in enumerate(types):
            btn = tk.Button(type_frame,
                           text=text,
                           font=('Helvetica', 11),
                           width=12,
                           height=2,
                           bg='#2a2a2a',
                           fg='white',
                           activebackground=color,
                           activeforeground='black',
                           relief='flat',
                           bd=0,
                           cursor='hand2',
                           command=lambda v=value: self.select_type(v))
            btn.grid(row=0, column=i, padx=5)
            self.type_buttons[value] = btn
        
        self.select_type("melody")
        
        # Кнопка генерации
        self.generate_btn = tk.Button(self.root,
                                      text="🎲 GENERATE",
                                      font=('Helvetica', 16, 'bold'),
                                      bg='#00ff88',
                                      fg='black',
                                      height=2,
                                      width=20,
                                      relief='flat',
                                      bd=0,
                                      cursor='hand2',
                                      command=self.generate)
        self.generate_btn.pack(pady=30)
        
        # Информация о паттерне
        self.info_label = tk.Label(self.root,
                                   text="Click GENERATE to start",
                                   font=('Helvetica', 11),
                                   fg='#888888',
                                   bg='#1a1a1a')
        self.info_label.pack(pady=5)
        
        # Канвас для визуализации
        self.canvas = tk.Canvas(self.root,
                               height=100,
                               bg='#000000',
                               highlightthickness=0)
        self.canvas.pack(fill=tk.X, padx=40, pady=10)
        
        # Кнопки управления
        control_frame = tk.Frame(self.root, bg='#1a1a1a')
        control_frame.pack(pady=20)
        
        btn_style = {
            'font': ('Helvetica', 11),
            'width': 10,
            'height': 2,
            'bg': '#2a2a2a',
            'fg': 'white',
            'activebackground': '#00ff88',
            'activeforeground': 'black',
            'relief': 'flat',
            'bd': 0,
            'cursor': 'hand2'
        }
        
        self.play_btn = tk.Button(control_frame,
                                  text="▶ PLAY",
                                  **btn_style,
                                  state=tk.DISABLED,
                                  command=self.play)
        self.play_btn.grid(row=0, column=0, padx=5)
        
        self.stop_btn = tk.Button(control_frame,
                                  text="⏹ STOP",
                                  **btn_style,
                                  state=tk.DISABLED,
                                  command=self.stop)
        self.stop_btn.grid(row=0, column=1, padx=5)
        
        self.save_btn = tk.Button(control_frame,
                                  text="💾 SAVE",
                                  **btn_style,
                                  state=tk.DISABLED,
                                  command=self.save)
        self.save_btn.grid(row=0, column=2, padx=5)
        
        # Статус
        self.status_label = tk.Label(self.root,
                                     text="Ready",
                                     font=('Helvetica', 9),
                                     fg='#666666',
                                     bg='#1a1a1a')
        self.status_label.pack(side=tk.BOTTOM, pady=10)
    
    def select_type(self, value):
        self.current_type = value
        colors = {
            'melody': '#00ff88',
            'drums': '#ff3366',
            'bass': '#ffaa00',
            'chords': '#aa00ff'
        }
        
        for btn_value, btn in self.type_buttons.items():
            if btn_value == value:
                btn.config(bg=colors[value], fg='black')
            else:
                btn.config(bg='#2a2a2a', fg='white')
    
    def generate(self):
        if not MIDO_AVAILABLE:
            messagebox.showerror("Error", "Installing libraries...\nPlease wait a moment and try again.")
            return
        
        try:
            if self.current_type == "melody":
                self.current_midi = self.generate_melody()
            elif self.current_type == "drums":
                self.current_midi = self.generate_drums()
            elif self.current_type == "bass":
                self.current_midi = self.generate_bass()
            elif self.current_type == "chords":
                self.current_midi = self.generate_chords()
            
            # Сохраняем временный файл
            self.temp_file = os.path.join(tempfile.gettempdir(), f"preview_{random.randint(1000,9999)}.mid")
            self.current_midi.save(self.temp_file)
            
            # Обновляем интерфейс
            pattern_num = random.randint(1000, 9999)
            self.info_label.config(text=f"✓ {self.current_type.upper()} Pattern #{pattern_num}", fg='#00ff88')
            
            self.play_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.NORMAL)
            self.save_btn.config(state=tk.NORMAL)
            
            self.draw_preview()
            self.status_label.config(text="✓ Generated successfully")
            
        except Exception as e:
            messagebox.showerror("Error", f"Generation failed: {str(e)}")
    
    def generate_melody(self):
        mid = MidiFile()
        track = MidiTrack()
        mid.tracks.append(track)
        
        notes = [60, 62, 64, 65, 67, 69, 71, 72]
        track.append(Message('program_change', program=1, time=0))
        
        time = 0
        for i in range(32):
            note = random.choice(notes)
            duration = random.choice([240, 480])
            velocity = random.randint(70, 100)
            
            track.append(Message('note_on', note=note, velocity=velocity, time=time))
            track.append(Message('note_off', note=note, velocity=velocity, time=duration))
            time = 0
        
        return mid
    
    def generate_drums(self):
        mid = MidiFile()
        track = MidiTrack()
        mid.tracks.append(track)
        
        kick, snare, hat = 36, 38, 42
        
        for i in range(32):
            time = 60 if i > 0 else 0
            
            if i % 8 == 0:  # Kick
                track.append(Message('note_on', channel=9, note=kick, velocity=100, time=time))
                track.append(Message('note_off', channel=9, note=kick, velocity=100, time=30))
            elif i % 8 == 4:  # Snare
                track.append(Message('note_on', channel=9, note=snare, velocity=90, time=time))
                track.append(Message('note_off', channel=9, note=snare, velocity=90, time=30))
            else:  # Hi-hat
                track.append(Message('note_on', channel=9, note=hat, velocity=70, time=time))
                track.append(Message('note_off', channel=9, note=hat, velocity=70, time=30))
        
        return mid
    
    def generate_bass(self):
        mid = MidiFile()
        track = MidiTrack()
        mid.tracks.append(track)
        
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
        mid = MidiFile()
        track = MidiTrack()
        mid.tracks.append(track)
        
        chords = [[60,64,67], [62,66,69], [64,67,71], [65,69,72], [67,71,74]]
        track.append(Message('program_change', program=1, time=0))
        
        time = 0
        for i in range(8):
            chord = random.choice(chords)
            for note in chord:
                track.append(Message('note_on', note=note, velocity=70, time=time))
                track.append(Message('note_off', note=note, velocity=70, time=960))
                time = 0
            time = 960
        
        return mid
    
    def draw_preview(self):
        self.canvas.delete("all")
        width = self.canvas.winfo_width() or 700
        height = self.canvas.winfo_height() or 100
        
        self.canvas.create_rectangle(0, 0, width, height, fill='#000000', outline='')
        
        if self.current_type == "melody":
            for i in range(16):
                x = 30 + i * 40
                if x + 15 < width:
                    h = random.randint(30, 80)
                    self.canvas.create_rectangle(x-10, height-h, x+10, height-10,
                                               fill='#00ff88', outline='')
        
        elif self.current_type == "drums":
            for i in range(16):
                x = 20 + i * 40
                if x < width - 20:
                    if i % 4 == 0:
                        self.canvas.create_oval(x-10, height-30, x+10, height-10,
                                               fill='#ff3366', outline='')
                    elif i % 4 == 2:
                        self.canvas.create_oval(x-10, height-50, x+10, height-30,
                                               fill='#00ff88', outline='')
                    else:
                        self.canvas.create_line(x, height-20, x, height-50,
                                              fill='#ffffff', width=3)
        
        elif self.current_type == "bass":
            for i in range(8):
                x = 50 + i * 75
                if x + 30 < width:
                    self.canvas.create_rectangle(x-20, height-60, x+20, height-10,
                                               fill='#ffaa00', outline='')
        
        elif self.current_type == "chords":
            for i in range(4):
                x = 80 + i * 140
                if x + 50 < width:
                    for j in range(3):
                        self.canvas.create_rectangle(x-20 + j*15, height-50,
                                                   x-10 + j*15, height-10,
                                                   fill='#aa00ff', outline='')
    
    def play(self):
        if not PYGAME_AVAILABLE:
            return
        
        try:
            pygame.mixer.music.load(self.temp_file)
            pygame.mixer.music.play()
            self.is_playing = True
            self.play_btn.config(text="⏸ PLAYING", state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.status_label.config(text="▶ Playing...")
            
            def check():
                while pygame.mixer.music.get_busy():
                    time.sleep(0.1)
                self.is_playing = False
                self.root.after(0, lambda: self.play_btn.config(text="▶ PLAY", state=tk.NORMAL))
                self.root.after(0, lambda: self.stop_btn.config(state=tk.DISABLED))
                self.root.after(0, lambda: self.status_label.config(text="✓ Playback finished"))
            
            threading.Thread(target=check, daemon=True).start()
            
        except:
            pass
    
    def stop(self):
        if PYGAME_AVAILABLE:
            pygame.mixer.music.stop()
            self.is_playing = False
            self.play_btn.config(text="▶ PLAY", state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            self.status_label.config(text="⏹ Stopped")
    
    def save(self):
        if not self.current_midi:
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".mid",
            filetypes=[("MIDI files", "*.mid")],
            initialfile=f"{self.current_type}_{random.randint(1000,9999)}.mid"
        )
        
        if filename:
            try:
                self.current_midi.save(filename)
                self.status_label.config(text=f"✓ Saved to {os.path.basename(filename)}")
                messagebox.showinfo("Success", f"MIDI saved to:\n{filename}")
            except:
                self.status_label.config(text="✗ Save failed")

def main():
    root = tk.Tk()
    app = MidiGenerator(root)
    root.mainloop()

if __name__ == "__main__":
    main()
