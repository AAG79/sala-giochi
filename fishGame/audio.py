"""Small subset of the DynoEscavators / DynoSchool procedural synthesis."""

import logging

import numpy as np
import pygame

RATE = 22050


def _tone(frequency, duration, volume=0.25):
    t = np.linspace(0, duration, int(duration * RATE), False)
    wave = (np.sin(2 * np.pi * frequency * t)
            + 0.4 * np.sin(2 * np.pi * frequency * 2 * t)
            + 0.2 * np.sin(2 * np.pi * frequency * 3 * t))
    return wave * np.exp(-5 * t / duration) * volume * 32767


class Sounds:
    def __init__(self):
        self.enabled = True
        self.sounds = {}
        try:
            pygame.mixer.init(frequency=RATE, size=-16, channels=2, buffer=512)
            for name, notes in {
                "select": (523,), "match": (659, 784), "invalid": (196, 147),
                "win": (262, 330, 392, 523, 659), "lose": (392, 330, 262),
                "purchase": (523, 659, 784), "shuffle": (330, 392, 523),
            }.items():
                mono = np.concatenate([_tone(note, 0.09) for note in notes])
                pcm = np.clip(mono, -32768, 32767).astype(np.int16)
                self.sounds[name] = pygame.sndarray.make_sound(np.column_stack([pcm, pcm]))
        except (pygame.error, ValueError) as exc:
            logging.getLogger("fishGame").warning("Audio non disponibile: %s", exc)
            self.enabled = False

    def play(self, name):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()
