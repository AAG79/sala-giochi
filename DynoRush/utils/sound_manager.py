"""Procedurally generated audio for DynoRush — no external sound files required.

Reuses the numpy waveform synthesis approach from DynoSchool/FallingDyno's
sound_manager. The classic "offline dino game" is nearly silent, so this
manager focuses on short, crisp sound effects plus one very soft ambient
desert-wind drone instead of a full music loop.
"""

import pygame
import numpy as np
from utils.logger import get_logger

logger = get_logger()

_SR = 22050  # sample rate used for all synthesis


def _stereo(mono: np.ndarray) -> np.ndarray:
    clamped = np.clip(mono, -32768, 32767).astype(np.int16)
    return np.column_stack([clamped, clamped])


def _tone(freq: float, duration: float, decay: float = 4.0, vol: float = 0.7) -> np.ndarray:
    n = int(duration * _SR)
    t = np.linspace(0, duration, n, False)
    wave  = np.sin(2 * np.pi * freq * t)
    wave += 0.35 * np.sin(2 * np.pi * freq * 2 * t)
    wave *= np.exp(-decay * t / duration)
    return wave * vol * 32767


def _melody(notes: list, note_dur: float, decay: float = 6.0) -> pygame.mixer.Sound:
    parts = [_tone(freq, note_dur, decay) for freq in notes]
    full = np.concatenate(parts)
    return pygame.sndarray.make_sound(_stereo(full))


def _blip(freq: float, duration: float = 0.06, decay: float = 14.0) -> pygame.mixer.Sound:
    return pygame.sndarray.make_sound(_stereo(_tone(freq, duration, decay, vol=0.55)))


def _thud(duration: float = 0.16) -> pygame.mixer.Sound:
    n = int(duration * _SR)
    t = np.linspace(0, duration, n, False)
    fenv = 170 * np.exp(-22 * t) + 50
    phase = np.cumsum(2 * np.pi * fenv / _SR)
    env = np.exp(-10 * t / duration)
    return pygame.sndarray.make_sound(_stereo(np.sin(phase) * env * 26000))


def _buzz(duration: float = 0.28) -> pygame.mixer.Sound:
    n = int(duration * _SR)
    t = np.linspace(0, duration, n, False)
    wave  = np.sign(np.sin(2 * np.pi * 120 * t)) * 0.55
    wave += np.sin(2 * np.pi * 65 * t) * 0.45
    wave *= np.exp(-5 * t / duration)
    return pygame.sndarray.make_sound(_stereo(wave * 28000))


def _make_wind_drone() -> pygame.mixer.Sound:
    """A very soft, slowly-shifting desert-wind pad; looped at low volume."""
    duration = 8.0
    n = int(duration * _SR)
    t = np.linspace(0, duration, n, False)
    rng = np.random.default_rng(21)
    noise = rng.uniform(-1, 1, n)
    # Low-pass the noise with a simple moving average for a soft "wind" hiss
    window = 60
    kernel = np.ones(window) / window
    hiss = np.convolve(noise, kernel, mode='same')
    pad = (0.5 * np.sin(2 * np.pi * 0.08 * t)
           + 0.3 * np.sin(2 * np.pi * 110 * t)
           + 0.2 * np.sin(2 * np.pi * 165 * t))
    wave = hiss * 0.5 + pad * 0.08
    fade = min(n // 10, 4000)
    env = np.ones(n)
    env[:fade] = np.linspace(0, 1, fade)
    env[-fade:] = np.linspace(1, 0, fade)
    return pygame.sndarray.make_sound(_stereo(wave * env * 9000))


class SoundManager:
    """Procedurally generated sound effects for DynoRush — no external audio assets."""

    def __init__(self):
        self._ok = False
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._wind_ch: pygame.mixer.Channel | None = None
        self._wind_snd: pygame.mixer.Sound | None = None
        try:
            pygame.mixer.init(frequency=_SR, size=-16, channels=2, buffer=512)
            self._ok = True
            self._build()
            logger.info("SoundManager initialized successfully (%d sound effects)", len(self._sounds))
        except Exception as e:
            logger.error("SoundManager audio mixer initialization failed: %s", e)

    def _build(self) -> None:
        C4, E4, G4, C5, E5, G5, C6 = 262, 330, 392, 523, 659, 784, 1047

        self._sounds['jump']      = _blip(440, 0.09, decay=9)
        self._sounds['duck']      = _blip(220, 0.05, decay=16)
        self._sounds['land']      = _blip(180, 0.04, decay=18)
        self._sounds['point']     = _melody([C5, E5], 0.05, decay=10)
        self._sounds['milestone'] = _melody([C5, E5, G5, C6], 0.08, decay=6)
        self._sounds['hit']       = _buzz(0.3)
        self._sounds['game_over'] = _melody([G4, E4, C4], 0.2, decay=4)
        self._sounds['select']    = _blip(330, 0.05, decay=12)
        self._sounds['dash']      = _blip(620, 0.08, decay=10)
        self._sounds['fireball']  = _blip(760, 0.12, decay=7)
        self._sounds['warning']   = _melody([880, 660], 0.07, decay=8)
        self._sounds['explosion'] = _thud(0.35)
        self._sounds['invert']    = _melody([C4, G4], 0.1, decay=5)

        self._wind_snd = _make_wind_drone()
        self._wind_ch  = pygame.mixer.Channel(7)

    def play(self, name: str) -> None:
        if not self._ok:
            return
        snd = self._sounds.get(name)
        if snd:
            snd.play()

    def start_ambience(self) -> None:
        if self._ok and self._wind_ch and not self._wind_ch.get_busy():
            self._wind_ch.set_volume(0.35)
            self._wind_ch.play(self._wind_snd, loops=-1)

    def stop_ambience(self) -> None:
        if self._ok and self._wind_ch:
            self._wind_ch.stop()
