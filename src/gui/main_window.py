import tkinter as tk
from tkinter import ttk
from ..generators import MelodyGenerator, DrumsGenerator, BassGenerator, ChordsGenerator
from ..audio.player import MidiPlayer
from .styles import FlStudioStyle
from .widgets.piano_roll import PianoRoll
import os

class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("MidiGenerator by temaprikolov")
        self.root.geometry("900x700")
        
        # Загружаем стили
        self.style = FlStudioStyle()
        self.style.apply(root)
        
        # Инициализируем компоненты
        self.player = MidiPlayer()
        self.current_midi = None
        self.current_type = None
        
        # Словарь генераторов
        self.generators = {
            "melody": MelodyGenerator(),
            "drums": DrumsGenerator(),
            "bass": BassGenerator(),
            "chords": ChordsGenerator()
        }
        
        self.setup_ui()
        
    def setup_ui(self):
        """Настройка интерфейса"""
        # Здесь будет код интерфейса
        pass
