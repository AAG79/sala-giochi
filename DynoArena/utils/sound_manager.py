"""Procedurally generated audio for DynoArena — no external sound files
required. Reuses the NumPy waveform synthesis approach shared with
DynoSchool/FallingDyno/DynoRush, retuned for melee combat feedback instead
of runner/puzzle cues.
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


def _swoosh(duration: float = 0.12) -> pygame.mixer.Sound:
    """Rising-then-falling filtered noise burst — a weapon swing."""
    n = int(duration * _SR)
    t = np.linspace(0, duration, n, False)
    rng = np.random.default_rng(7)
    noise = rng.uniform(-1, 1, n)
    env = np.sin(np.pi * t / duration)  # rises then falls within the swing
    chirp = np.sin(2 * np.pi * (900 - 500 * (t / duration)) * t)
    wave = (noise * 0.4 + chirp * 0.6) * env
    return pygame.sndarray.make_sound(_stereo(wave * 20000))


def _thud(duration: float = 0.16, base_freq: float = 170.0) -> pygame.mixer.Sound:
    n = int(duration * _SR)
    t = np.linspace(0, duration, n, False)
    fenv = base_freq * np.exp(-22 * t) + 50
    phase = np.cumsum(2 * np.pi * fenv / _SR)
    env = np.exp(-10 * t / duration)
    return pygame.sndarray.make_sound(_stereo(np.sin(phase) * env * 26000))


def _crunch(duration: float = 0.3) -> pygame.mixer.Sound:
    """Noisy, low death/defeat sound for an eliminated enemy."""
    n = int(duration * _SR)
    t = np.linspace(0, duration, n, False)
    rng = np.random.default_rng(13)
    noise = rng.uniform(-1, 1, n)
    wave = noise * np.exp(-6 * t / duration)
    wave += np.sin(2 * np.pi * 90 * t) * np.exp(-8 * t / duration) * 0.6
    return pygame.sndarray.make_sound(_stereo(wave * 24000))


def _boss_roar(duration: float = 1.1) -> pygame.mixer.Sound:
    """Descending guttural roar for the boss intro: a low sine sweep run
    through soft-clipping distortion over a growling noise bed."""
    n = int(duration * _SR)
    t = np.linspace(0, duration, n, False)
    fenv = 190 * np.exp(-2.2 * t) + 45
    phase = np.cumsum(2 * np.pi * fenv / _SR)
    growl = np.sin(phase) + 0.5 * np.sin(2.7 * phase)
    rng = np.random.default_rng(29)
    noise = rng.uniform(-1, 1, n) * np.exp(-2.5 * t / duration)
    wave = np.tanh((growl * 0.8 + noise * 0.35) * 2.2)
    env = np.sin(np.pi * np.minimum(1.0, t / duration) ** 0.7)
    return pygame.sndarray.make_sound(_stereo(wave * env * 30000))


def _thunder(duration: float = 1.4) -> pygame.mixer.Sound:
    """Low rolling thunder rumble following a lightning flash."""
    n = int(duration * _SR)
    t = np.linspace(0, duration, n, False)
    rng = np.random.default_rng(31)
    noise = rng.uniform(-1, 1, n)
    kernel = np.ones(400) / 400  # cheap low-pass: long moving average
    low = np.convolve(noise, kernel, mode='same') * 6
    env = np.exp(-2.5 * t / duration) * np.minimum(1.0, t * 12)
    return pygame.sndarray.make_sound(_stereo(np.clip(low * env, -1, 1) * 30000))


def _heartbeat() -> pygame.mixer.Sound:
    """Lub-dub double thud for the low-health warning."""
    lub = _tone(85, 0.12, decay=10, vol=0.9)
    dub = _tone(70, 0.10, decay=10, vol=0.7)
    gap = np.zeros(int(0.09 * _SR))
    return pygame.sndarray.make_sound(_stereo(np.concatenate([lub, gap, dub])))


def _firework(duration: float = 0.5) -> pygame.mixer.Sound:
    """Celebration firework: a short rising whistle followed by a bright
    crackly pop."""
    n = int(duration * _SR)
    t = np.linspace(0, duration, n, False)
    whistle_env = np.exp(-3.0 * t / 0.18) * (t < 0.18)
    whistle = np.sin(2 * np.pi * (700 + 900 * t / 0.18) * t) * whistle_env * 0.4
    rng = np.random.default_rng(53)
    pop_t = np.maximum(0.0, t - 0.18)
    pop = rng.uniform(-1, 1, n) * np.exp(-9.0 * pop_t / duration) * (t >= 0.18)
    pop += np.sin(2 * np.pi * 220 * pop_t) * np.exp(-12.0 * pop_t / duration) * 0.5 * (t >= 0.18)
    return pygame.sndarray.make_sound(_stereo((whistle + pop) * 22000))


# ---------------------------------------------------------------------------
# Procedural adaptive music — short synthesized loops on a reserved channel,
# crossfaded when the game mood changes (calm / battle / boss).
# ---------------------------------------------------------------------------
def _note(freq: float, duration: float, vol: float = 0.5, harmonics: tuple = (0.3,)) -> np.ndarray:
    n = max(1, int(duration * _SR))
    t = np.linspace(0, duration, n, False)
    wave = np.sin(2 * np.pi * freq * t)
    for i, h in enumerate(harmonics):
        wave += h * np.sin(2 * np.pi * freq * (i + 2) * t)
    wave *= np.exp(-2.5 * t / duration)
    return wave * vol


def _drum(duration: float = 0.18, vol: float = 0.8) -> np.ndarray:
    n = max(1, int(duration * _SR))
    t = np.linspace(0, duration, n, False)
    fenv = 150 * np.exp(-30 * t) + 45
    phase = np.cumsum(2 * np.pi * fenv / _SR)
    rng = np.random.default_rng(41)
    return (np.sin(phase) + rng.uniform(-1, 1, n) * 0.25 * np.exp(-20 * t)) * np.exp(-6 * t / duration) * vol


def _music_loop(mood: str) -> pygame.mixer.Sound:
    """Build one looping bar sequence per mood. calm: slow major pad +
    pentatonic arpeggio; battle: driving eighth-note bass + arpeggio + hat;
    boss: minor key, drums on every beat, faster tempo; fanfare: bright
    major key with drums for the end-of-run celebration."""
    if mood == 'boss':
        bpm, bars, root, scale = 138, 2, 110.0, [1.0, 1.189, 1.335, 1.498, 1.782]  # A minor-ish
        drums = True
    elif mood == 'fanfare':
        bpm, bars, root, scale = 128, 2, 146.8, [1.0, 1.25, 1.5, 1.682, 2.0]      # D major-ish
        drums = True
    elif mood == 'battle':
        bpm, bars, root, scale = 120, 2, 130.8, [1.0, 1.125, 1.335, 1.5, 1.682]    # C major pentatonic
        drums = False
    else:  # calm
        bpm, bars, root, scale = 84, 2, 130.8, [1.0, 1.125, 1.335, 1.5, 1.682]
        drums = False

    beat = 60.0 / bpm
    total = beat * 4 * bars
    n = int(total * _SR)
    mix = np.zeros(n)

    def place(wave: np.ndarray, at: float) -> None:
        start = int(at * _SR)
        end = min(n, start + len(wave))
        if start < n:
            mix[start:end] += wave[:end - start]

    for bar in range(bars):
        bar_at = bar * 4 * beat
        # Bass: root note pattern, eighth notes in battle/boss, half notes when calm.
        steps = 8 if mood != 'calm' else 2
        for s in range(steps):
            deg = scale[(bar * 3 + s) % len(scale)] if (mood != 'calm' and s % 2) else scale[0]
            place(_note(root * deg / 2, beat * (0.45 if steps == 8 else 1.8), vol=0.5), bar_at + s * (4 * beat) / steps)
        # Arpeggio: gentle pentatonic climb, quieter when calm.
        arp_steps = 8 if mood == 'calm' else 16
        for s in range(arp_steps):
            deg = scale[(s * 2 + bar) % len(scale)]
            oct_up = 2 if (s // len(scale)) % 2 else 1
            place(_note(root * deg * oct_up, beat * 0.4, vol=0.16 if mood == 'calm' else 0.22),
                  bar_at + s * (4 * beat) / arp_steps)
        if drums:
            for b in range(4):
                place(_drum(vol=0.9), bar_at + b * beat)
                place(_drum(0.08, vol=0.3), bar_at + b * beat + beat / 2)  # hat-ish offbeat

    # Loop-friendly: crossfade the tail into the head to avoid a click.
    fade = int(0.05 * _SR)
    mix[:fade] += mix[-fade:] * np.linspace(1, 0, fade)
    mix = mix[:-fade]
    mix /= max(1.0, np.max(np.abs(mix)))
    return pygame.sndarray.make_sound(_stereo(mix * 26000))


class SoundManager:
    """Procedurally generated sound effects and adaptive music for
    DynoArena — no external audio assets."""

    def __init__(self):
        self._ok = False
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self.music_mood: str | None = None
        self._music_channel = None
        self._music_cache: dict = {}
        try:
            pygame.mixer.init(frequency=_SR, size=-16, channels=2, buffer=512)
            self._ok = True
            self._build()
            logger.info("SoundManager initialized successfully (%d sound effects)", len(self._sounds))
        except Exception as e:
            logger.error("SoundManager audio mixer initialization failed: %s", e)

    def _build(self) -> None:
        C4, E4, G4, C5, E5, G5, C6 = 262, 330, 392, 523, 659, 784, 1047

        self._sounds['attack']      = _swoosh(0.12)
        self._sounds['dodge']       = _swoosh(0.08)
        self._sounds['hit']         = _thud(0.14, base_freq=220)
        self._sounds['hit_player']  = _thud(0.18, base_freq=140)
        self._sounds['enemy_death'] = _crunch(0.3)
        self._sounds['player_down'] = _melody([G4, E4, C4], 0.2, decay=5)
        self._sounds['wave_clear']  = _melody([C5, E5, G5], 0.1, decay=6)
        self._sounds['pickup']      = _blip(660, 0.07, decay=10)
        self._sounds['heal']        = _melody([E5, G5], 0.08, decay=6)
        self._sounds['victory']     = _melody([C5, E5, G5, C6], 0.12, decay=4)
        self._sounds['game_over']  = _melody([G4, E4, C4, C4], 0.22, decay=4)
        self._sounds['select']      = _blip(330, 0.05, decay=12)
        self._sounds['boss_roar']   = _boss_roar()
        self._sounds['thunder']     = _thunder()
        self._sounds['heartbeat']   = _heartbeat()
        self._sounds['firework']    = _firework()

    def play(self, name: str) -> None:
        if not self._ok:
            return
        snd = self._sounds.get(name)
        if snd:
            snd.play()

    # ------------------------------------------------------------------
    def set_music(self, mood: str) -> None:
        """Crossfade the adaptive music loop to 'calm' | 'battle' | 'boss' |
        'fanfare'.
        Tracks the requested mood even without a working mixer, so callers
        and tests can rely on `music_mood` in headless environments."""
        from utils.config import MUSIC_ENABLED, MUSIC_VOLUME
        if not MUSIC_ENABLED or mood == self.music_mood:
            return
        self.music_mood = mood
        if not self._ok:
            return
        try:
            if self._music_channel is None:
                self._music_channel = pygame.mixer.Channel(7)
            loop = self._music_cache.get(mood)
            if loop is None:
                loop = _music_loop(mood)
                self._music_cache[mood] = loop
            loop.set_volume(MUSIC_VOLUME)
            self._music_channel.play(loop, loops=-1, fade_ms=800)
            logger.info("Music mood -> %s", mood)
        except Exception as e:
            logger.warning("Music playback failed: %s", e)
