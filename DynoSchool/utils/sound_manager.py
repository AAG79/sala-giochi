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
    return (wave * vol * 32767)


def _melody(notes: list, note_dur: float, decay: float = 5.0) -> pygame.mixer.Sound:
    parts = []
    for freq in notes:
        parts.append(_tone(freq, note_dur, decay))
    full = np.concatenate(parts)
    return pygame.sndarray.make_sound(_stereo(full))


def _buzz(duration: float = 0.25) -> pygame.mixer.Sound:
    n = int(duration * _SR)
    t = np.linspace(0, duration, n, False)
    wave  = np.sign(np.sin(2 * np.pi * 160 * t)) * 0.6   # square-wave buzz
    wave += np.sin(2 * np.pi * 80 * t) * 0.4
    wave *= np.exp(-6 * t / duration)
    return pygame.sndarray.make_sound(_stereo(wave * 28000))


def _make_music_loop(theme: str = 'default') -> pygame.mixer.Sound:
    """Adventure theme with level mood variations: playful, bright, energetic, calm, focused, gentle."""
    theme_cfg = {
        'default':         {'bpm': 108, 'roots': (65, 98, 110, 87), 'lead': (262, 330, 392, 440), 'vol': 0.86, 'mood': 'adventure'},
        'letter_hunt':     {'bpm': 108, 'roots': (65, 98, 110, 87), 'lead': (262, 330, 392, 440), 'vol': 0.88, 'mood': 'playful'},
        'color_match':     {'bpm': 112, 'roots': (82, 98, 123, 110), 'lead': (330, 392, 494, 523), 'vol': 0.90, 'mood': 'bright'},
        'math_puzzle':     {'bpm': 120, 'roots': (65, 73, 98, 110), 'lead': (294, 349, 392, 523), 'vol': 0.92, 'mood': 'energetic'},
        'shape_match':     {'bpm': 96,  'roots': (65, 82, 98, 110), 'lead': (196, 262, 330, 392), 'vol': 0.82, 'mood': 'calm'},
        'number_sequence': {'bpm': 126, 'roots': (73, 98, 110, 123), 'lead': (294, 440, 523, 587), 'vol': 0.94, 'mood': 'focused'},
        'phonics_match':   {'bpm': 100, 'roots': (82, 98, 110, 123), 'lead': (220, 262, 330, 392), 'vol': 0.84, 'mood': 'gentle'},
        'target_shooter':  {'bpm': 132, 'roots': (65, 82, 98, 110),  'lead': (330, 392, 494, 587), 'vol': 0.92, 'mood': 'action'},
        'gem_catch':       {'bpm': 118, 'roots': (82, 98, 123, 110), 'lead': (330, 440, 523, 659), 'vol': 0.90, 'mood': 'joyful'},
    }[theme]

    bpm  = theme_cfg['bpm']
    beat = 60.0 / bpm
    bar  = beat * 4
    half = beat / 2
    roots = theme_cfg['roots']
    lead  = theme_cfg['lead']
    BARS    = 16
    total_n = int(BARS * bar * _SR)
    track   = np.zeros(total_n, dtype=np.float64)
    _rng    = np.random.default_rng(7 + len(roots))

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

    def _kick(t0, vol=0.68):
        dur = 0.55
        s = int(t0 * _SR)
        n = int(dur * _SR)
        e = min(s + n, total_n)
        if e <= s:
            return
        a = e - s
        t = np.linspace(0, dur * a / n, a, False)
        fenv = 110 * np.exp(-18 * t) + 48
        phase = np.cumsum(2 * np.pi * fenv / _SR)
        env = np.exp(-9 * t / (dur * a / n))
        track[s:e] += np.sin(phase[:a]) * env[:a] * vol

    def _snare(t0, vol=0.16):
        dur = 0.10
        s = int(t0 * _SR)
        n = int(dur * _SR)
        e = min(s + n, total_n)
        if e <= s:
            return
        a = e - s
        t = np.linspace(0, dur * a / n, a, False)
        noise = _rng.uniform(-1, 1, a)
        env = np.exp(-22 * t / (dur * a / n))
        track[s:e] += noise * env * vol

    for bi in range(BARS):
        t0 = bi * bar
        _kick(t0)
        _snare(t0 + beat)
        _kick(t0 + beat * 2)
        _snare(t0 + beat * 3)

    for bi in range(BARS):
        root = roots[bi % len(roots)]
        fifth = roots[(bi + 1) % len(roots)]
        t0 = bi * bar
        _place(root, t0, beat * 1.1, 0.38, 5.0)
        _place(fifth, t0 + beat * 2, beat * 0.9, 0.26, 6.0)

    for i, freq in enumerate(lead * 4):
        pos = (i * beat * 1.5) % (BARS * bar)
        _place(freq, pos, beat, 0.18, 8.0)

    for bi in range(BARS):
        step = lead[bi % len(lead)]
        t0 = bi * bar + beat * (1 + (bi % 2))
        _place(step, t0, beat * 0.85, 0.22, 6.0)
        if bi % 4 == 0:
            _place(step * 0.5, t0, beat * 1.3, 0.14, 7.0)

    final = np.clip(track, -1.0, 1.0)
    return pygame.sndarray.make_sound(_stereo(final * 32767 * theme_cfg['vol']))


class SoundManager:
    """Procedurally generated sounds — no external audio files required."""

    def __init__(self):
        self._ok = False
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._music_ch: pygame.mixer.Channel | None = None
        self._music_theme = 'default'
        self._music_mood = 'adventure'
        self._music_tracks: dict[str, pygame.mixer.Sound] = {}
        try:
            pygame.mixer.init(frequency=_SR, size=-16, channels=2, buffer=512)
            self._ok = True
            self._build()
            logger.info("SoundManager initialized successfully (%d sound effects, %d music themes)",
                        len(self._sounds), len(self._music_tracks))
        except Exception as e:
            logger.error("SoundManager audio mixer initialization failed: %s", e)

    def _build(self) -> None:
        C4, D4, E4, F4, G4, A4, B4, C5 = 262, 294, 330, 349, 392, 440, 494, 523

        self._sounds['pickup']   = _melody([E4, G4, C5],          0.10, decay=6)
        self._sounds['wrong']    = _buzz(0.25)
        self._sounds['complete'] = _melody([C4, E4, G4, C5, E5 := 659], 0.13, decay=5)
        self._sounds['timeout']  = _melody([C5, A4, F4, C4],      0.20, decay=3)
        self._sounds['level_in'] = _melody([G4, C5],               0.12, decay=6)

        for theme in ['default', 'letter_hunt', 'color_match', 'math_puzzle', 'shape_match', 'number_sequence', 'phonics_match', 'target_shooter', 'gem_catch']:
            self._music_tracks[theme] = _make_music_loop(theme)

        self._music_ch = pygame.mixer.Channel(7)  # reserve channel 7 for music
        self._music_snd = self._music_tracks['default']

    def set_music_theme(self, theme_name: str | None = None) -> None:
        if not self._ok or not self._music_ch:
            return
        key = (theme_name or self._music_theme).lower()
        self._music_theme = key
        if key not in self._music_tracks:
            key = 'default'
        theme_cfg = {
            'default': {'mood': 'adventure'},
            'letter_hunt': {'mood': 'playful'},
            'color_match': {'mood': 'bright'},
            'math_puzzle': {'mood': 'energetic'},
            'shape_match': {'mood': 'calm'},
            'number_sequence': {'mood': 'focused'},
            'phonics_match': {'mood': 'gentle'},
            'target_shooter': {'mood': 'action'},
            'gem_catch': {'mood': 'joyful'},
        }.get(key, {'mood': 'adventure'})
        self._music_mood = theme_cfg['mood']
        self._music_snd = self._music_tracks[key]
        self._music_ch.play(self._music_snd, loops=-1)

    def play(self, name: str) -> None:
        if not self._ok:
            return
        snd = self._sounds.get(name)
        if snd:
            snd.play()

    def start_music(self, theme_name: str | None = None) -> None:
        if self._ok and self._music_ch:
            self.set_music_theme(theme_name)

    def stop_music(self) -> None:
        if self._ok and self._music_ch:
            self._music_ch.stop()
