"""Procedurally generated audio — no external sound files required.

Reuses the synthesis approach pioneered in DynoSchool's sound_manager: pure
numpy waveform generation turned into pygame Sound objects via sndarray.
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
    wave += 0.4 * np.sin(2 * np.pi * freq * 2 * t)   # first harmonic
    wave += 0.2 * np.sin(2 * np.pi * freq * 3 * t)   # second harmonic
    wave *= np.exp(-decay * t / duration)
    return wave * vol * 32767


def _melody(notes: list, note_dur: float, decay: float = 5.0) -> pygame.mixer.Sound:
    parts = [_tone(freq, note_dur, decay) for freq in notes]
    full = np.concatenate(parts)
    return pygame.sndarray.make_sound(_stereo(full))


def _blip(freq: float, duration: float = 0.07, decay: float = 10.0) -> pygame.mixer.Sound:
    return pygame.sndarray.make_sound(_stereo(_tone(freq, duration, decay, vol=0.55)))


def _sweep(f0: float, f1: float, duration: float, vol: float = 0.5) -> pygame.mixer.Sound:
    """Frequency sweep (jump whoosh, stomp thump)."""
    n = int(duration * _SR)
    t = np.linspace(0, duration, n, False)
    freq = np.linspace(f0, f1, n)
    phase = np.cumsum(2 * np.pi * freq / _SR)
    env = np.exp(-5 * t / duration)
    return pygame.sndarray.make_sound(_stereo(np.sin(phase) * env * vol * 32767))


def _thud(duration: float = 0.12) -> pygame.mixer.Sound:
    n = int(duration * _SR)
    t = np.linspace(0, duration, n, False)
    fenv = 180 * np.exp(-30 * t) + 55
    phase = np.cumsum(2 * np.pi * fenv / _SR)
    env = np.exp(-14 * t / duration)
    return pygame.sndarray.make_sound(_stereo(np.sin(phase) * env * 24000))


def _make_music_loop(tempo_band: str = 'default') -> pygame.mixer.Sound:
    """Chiptune-style loop; tempo/intensity rises with the tempo_band to mirror level speed-up."""
    band_cfg = {
        'default': {'bpm': 104, 'roots': (65, 98, 73, 87),  'lead': (262, 330, 392, 440), 'vol': 0.80},
        'brisk':   {'bpm': 122, 'roots': (73, 98, 82, 110), 'lead': (294, 349, 440, 494), 'vol': 0.85},
        'intense': {'bpm': 140, 'roots': (82, 110, 98, 123),'lead': (330, 392, 494, 587), 'vol': 0.90},
        'frenzy':  {'bpm': 160, 'roots': (98, 123, 110, 147),'lead': (392, 440, 587, 659),'vol': 0.95},
    }[tempo_band]

    bpm  = band_cfg['bpm']
    beat = 60.0 / bpm
    bar  = beat * 4
    roots = band_cfg['roots']
    lead  = band_cfg['lead']
    BARS    = 8
    total_n = int(BARS * bar * _SR)
    track   = np.zeros(total_n, dtype=np.float64)
    _rng    = np.random.default_rng(13)

    def _place(freq, t0, dur, vol, decay):
        s = int(t0 * _SR)
        n = int(dur * _SR)
        e = min(s + n, total_n)
        if e <= s:
            return
        a = e - s
        t = np.linspace(0, dur * a / n, a, False)
        w = (np.sin(2 * np.pi * freq * t)
             + 0.42 * np.sin(2 * np.pi * freq * 2 * t)
             + 0.18 * np.sin(2 * np.pi * freq * 3 * t))
        w /= 1.6
        env = np.exp(-decay * t / (dur * a / n))
        track[s:e] += w * env * vol

    def _kick(t0, vol=0.62):
        dur = 0.4
        s = int(t0 * _SR)
        n = int(dur * _SR)
        e = min(s + n, total_n)
        if e <= s:
            return
        a = e - s
        t = np.linspace(0, dur * a / n, a, False)
        fenv = 100 * np.exp(-20 * t) + 45
        phase = np.cumsum(2 * np.pi * fenv / _SR)
        env = np.exp(-10 * t / (dur * a / n))
        track[s:e] += np.sin(phase[:a]) * env[:a] * vol

    def _hat(t0, vol=0.08):
        dur = 0.05
        s = int(t0 * _SR)
        n = int(dur * _SR)
        e = min(s + n, total_n)
        if e <= s:
            return
        a = e - s
        t = np.linspace(0, dur * a / n, a, False)
        env = np.exp(-32 * t / (dur * a / n))
        track[s:e] += _rng.uniform(-1, 1, a) * env * vol

    for bi in range(BARS):
        t0 = bi * bar
        _kick(t0)
        _kick(t0 + beat * 2)
        for sub in range(4):
            _hat(t0 + sub * beat)

    for bi in range(BARS):
        root = roots[bi % len(roots)]
        t0 = bi * bar
        _place(root, t0, beat * 1.4, 0.34, 5.0)
        _place(root * 1.5, t0 + beat * 2, beat * 1.0, 0.22, 6.0)

    for i, freq in enumerate(lead * (BARS // 2)):
        pos = (i * beat) % (BARS * bar)
        _place(freq, pos, beat * 0.8, 0.20, 8.0)

    final = np.clip(track, -1.0, 1.0)
    return pygame.sndarray.make_sound(_stereo(final * 32767 * band_cfg['vol']))


class SoundManager:
    """Procedurally generated sound effects and music — no external audio assets."""

    def __init__(self):
        self._ok = False
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._music_ch: pygame.mixer.Channel | None = None
        self._music_tracks: dict[str, pygame.mixer.Sound] = {}
        self._music_band = 'default'
        try:
            pygame.mixer.init(frequency=_SR, size=-16, channels=2, buffer=512)
            self._ok = True
            self._build()
            logger.info("SoundManager initialized successfully (%d sound effects, %d music bands)",
                        len(self._sounds), len(self._music_tracks))
        except (pygame.error, ValueError) as e:
            self._ok = False
            logger.error("SoundManager audio mixer initialization failed: %s", e)

    def _build(self) -> None:
        C4, D4, E4, F4, G4, A4, C5, E5, G5 = 262, 294, 330, 349, 392, 440, 523, 659, 784

        self._sounds['jump']          = _sweep(280, 620, 0.16, vol=0.45)
        self._sounds['land']          = _thud(0.07)
        self._sounds['stomp']         = _sweep(500, 140, 0.14, vol=0.6)
        self._sounds['letter']        = _melody([C5, E5], 0.07, decay=8)
        self._sounds['checkpoint']    = _melody([E4, G4, C5], 0.08, decay=7)
        self._sounds['hurt']          = _sweep(400, 120, 0.25, vol=0.6)
        self._sounds['game_over']     = _melody([C5, A4, F4, D4, C4], 0.22, decay=3)
        self._sounds['word_complete'] = _melody([C4, E4, G4, C5, E5, G5], 0.10, decay=4)
        self._sounds['level_up']      = _melody([C4, F4, A4, C5], 0.12, decay=5)
        self._sounds['pause']         = _melody([G4, C4], 0.14, decay=6)
        self._sounds['select']        = _blip(660, 0.06, decay=10)

        for band in ('default', 'brisk', 'intense', 'frenzy'):
            self._music_tracks[band] = _make_music_loop(band)

        self._music_ch = pygame.mixer.Channel(7)  # reserve channel 7 for music

    def play(self, name: str) -> None:
        if not self._ok:
            return
        snd = self._sounds.get(name)
        if snd:
            snd.play()

    def set_music_band(self, band_name: str) -> None:
        """Switch the looping background track; bands rise in tempo with the level."""
        if not self._ok or not self._music_ch:
            return
        band = band_name if band_name in self._music_tracks else 'default'
        if band == self._music_band and self._music_ch.get_busy():
            return
        self._music_band = band
        self._music_ch.play(self._music_tracks[band], loops=-1)

    def band_for_level(self, level: int) -> str:
        if level >= 10:
            return 'frenzy'
        if level >= 7:
            return 'intense'
        if level >= 4:
            return 'brisk'
        return 'default'

    def start_music(self, band_name: str = 'default') -> None:
        if self._ok and self._music_ch:
            self.set_music_band(band_name)

    def stop_music(self) -> None:
        if self._ok and self._music_ch:
            self._music_ch.stop()
