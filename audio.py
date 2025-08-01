# audio.py
import pygame, os

class AudioManager:
    def __init__(self):
        pygame.mixer.init()
        base = os.path.join("assets","sounds")
        self.sounds = {
            'eat':   pygame.mixer.Sound(os.path.join(base,'eat.wav')),
            'death': pygame.mixer.Sound(os.path.join(base,'death.wav')),
            'move':  pygame.mixer.Sound(os.path.join(base,'move.wav')),
        }
        music_base = os.path.join("assets","music")
        self.tracks = [
            os.path.join(music_base,'track1.mp3'),
            os.path.join(music_base,'track2.mp3'),
            os.path.join(music_base,'track3.mp3'),
        ]
        self.track_index = 0
        self.volume      = 0.5
        self.muted       = False
        for s in self.sounds.values():
            s.set_volume(self.volume)
        pygame.mixer.music.set_volume(self.volume)
        pygame.mixer.music.load(self.tracks[self.track_index])
        pygame.mixer.music.play(-1)
        self.move_counter = 0

    def play(self, key):
        if not self.muted and key in self.sounds:
            self.sounds[key].play()

    def update_music(self, score):
        idx = min(score // 10, len(self.tracks)-1)
        if idx != self.track_index:
            self.track_index = idx
            pygame.mixer.music.load(self.tracks[idx])
            pygame.mixer.music.play(-1)

    def on_move(self):
        self.move_counter += 1
        if self.move_counter >= 5:
            self.move_counter = 0
            self.play('move')

    def adjust_volume(self, delta):
        self.volume = max(0.0, min(1.0, self.volume + delta))
        if not self.muted:
            pygame.mixer.music.set_volume(self.volume)
            for s in self.sounds.values():
                s.set_volume(self.volume)

    def toggle_mute(self):
        self.muted = not self.muted
        if self.muted:
            pygame.mixer.music.set_volume(0)
            for s in self.sounds.values():
                s.set_volume(0)
        else:
            pygame.mixer.music.set_volume(self.volume)
            for s in self.sounds.values():
                s.set_volume(self.volume)
