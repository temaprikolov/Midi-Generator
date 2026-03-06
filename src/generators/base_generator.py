from abc import ABC, abstractmethod
from mido import MidiFile, MidiTrack, Message
import random

class BaseGenerator(ABC):
    """Базовый класс для всех генераторов MIDI"""
    
    def __init__(self):
        self.tempo = 120
        self.velocity_range = (60, 120)
        
    @abstractmethod
    def generate(self) -> MidiFile:
        """Генерация MIDI файла"""
        pass
    
    def add_notes_to_track(self, track, notes, times):
        """Добавление нот в трек"""
        for note, time in zip(notes, times):
            velocity = random.randint(*self.velocity_range)
            track.append(Message('note_on', note=note, velocity=velocity, time=time))
            track.append(Message('note_off', note=note, velocity=velocity, time=240))
