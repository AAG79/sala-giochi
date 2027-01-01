"""Small procedural marine cues, adapted from fishGame and DynoSchool."""

import logging

import numpy as np
import pygame

RATE = 22050


class Sounds:
    def __init__(self):
        self.available = self.enabled = False
        self.sounds = {}
        try:
            pygame.mixer.init(frequency=RATE, size=-16, channels=2, buffer=512)
            for name, notes in {
                "select": (523,), "eat": (659, 880), "warning": (330,),
                "boss": (262, 330, 392), "win": (523, 659, 784, 1047),
                "lose": (392, 330, 220),
            }.items():
                chunks = []
                for note in notes:
                    t = np.linspace(0, 0.085, round(RATE * 0.085), False)
                    wave = (np.sin(2 * np.pi * note * t)
                            + 0.25 * np.sin(2 * np.pi * note * 2 * t))
                    chunks.append(wave * np.exp(-5 * t / 0.085) * 5500)
                pcm = np.clip(np.concatenate(chunks), -32768, 32767).astype(np.int16)
                sound = pygame.sndarray.make_sound(np.column_stack([pcm, pcm]))
                sound.set_volume(0.4 if name == "warning" else 0.75)
                self.sounds[name] = sound
            self.available = self.enabled = True
        except (pygame.error, ValueError) as exc:
            logging.getLogger("Acquarium").warning("Audio non disponibile: %s", exc)

    def play(self, name):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()
