"""Musica e segnali originali generati una volta, senza dipendenze esterne."""

from array import array
import logging
import math

import pygame

RATE = 22050


def melody(notes, duration, volume):
    samples = array("h")
    count = int(RATE * duration)
    for frequency in notes:
        for i in range(count):
            envelope = min(1.0, i / 200, (count - i) / 400)
            samples.append(int(volume * envelope * math.sin(2 * math.pi * frequency * i / RATE)))
    return samples.tobytes()


class Audio:
    def __init__(self):
        self.enabled = False
        self.muted = False
        self.sounds = {}
        self.music = None
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=RATE, size=-16, channels=1, buffer=512, allowedchanges=0)
            if pygame.mixer.get_init() != (RATE, -16, 1):
                raise pygame.error("formato mixer inatteso")
            for name, notes in {
                "jump": (480, 620), "attack": (400, 310),
                "calm": (520, 660), "hit": (180, 130),
                "capture": (440, 554, 659, 880), "confirm": (550, 690),
                "heal": (440, 660, 880),
            }.items():
                self.sounds[name] = pygame.mixer.Sound(buffer=melody(notes, 0.07, 4500))
            tune = melody((262, 330, 392, 330, 294, 349, 440, 349), 0.24, 1800)
            self.music = pygame.mixer.Sound(buffer=tune)
            pygame.mixer.set_num_channels(max(8, pygame.mixer.get_num_channels()))
            pygame.mixer.set_reserved(1)
            self.channel = pygame.mixer.Channel(0)
            self.enabled = True
            self.channel.play(self.music, loops=-1)
        except pygame.error as error:
            logging.warning("Audio non disponibile; gioco silenzioso: %s", error)

    def play(self, name):
        if self.enabled and not self.muted:
            try:
                self.sounds[name].play()
            except pygame.error as error:
                logging.warning("Riproduzione audio non disponibile: %s", error)
                self.enabled = False

    def toggle(self):
        self.muted = not self.muted
        if self.enabled:
            try:
                self.channel.set_volume(0.0 if self.muted else 1.0)
                if self.muted:
                    for sound in self.sounds.values():
                        sound.stop()
            except pygame.error as error:
                logging.warning("Controllo audio non disponibile: %s", error)
                self.enabled = False
