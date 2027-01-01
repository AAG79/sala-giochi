"""Sound manager for game audio with procedural sound generation."""

import pygame
import numpy as np


class SoundManager:
    """Manages game sounds and music with procedural audio."""
    
    def __init__(self):
        """Initialize the sound manager."""
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        self.sounds = {}
        self.music_enabled = True
        self.sfx_enabled = True
        self.tractor_channel = None
        self.tractor_sound = None
        self._generate_sounds()
    
    def _generate_sounds(self):
        """Generate procedural sound effects."""
        try:
            # Generate tractor engine sound (low rumble)
            sample_rate = 22050
            duration = 1.0
            
            # Create a low-frequency rumble
            t = np.linspace(0, duration, int(sample_rate * duration))
            # Mix of low frequencies for engine sound
            engine = (np.sin(2 * np.pi * 80 * t) * 0.3 +
                     np.sin(2 * np.pi * 120 * t) * 0.2 +
                     np.sin(2 * np.pi * 60 * t) * 0.2 +
                     np.random.normal(0, 0.1, len(t)))  # Add some noise
            
            # Normalize and convert to 16-bit
            engine = np.clip(engine, -1, 1)
            engine = (engine * 32767).astype(np.int16)
            
            # Create stereo sound
            stereo = np.column_stack((engine, engine))
            self.tractor_sound = pygame.sndarray.make_sound(stereo)
            
            # Generate crash sound (harsh noise burst)
            crash_duration = 0.3
            crash_t = np.linspace(0, crash_duration, int(sample_rate * crash_duration))
            crash = np.random.normal(0, 0.5, len(crash_t))
            # Add some low frequency thump
            crash += np.sin(2 * np.pi * 40 * crash_t) * 0.6
            # Fade out
            fade = np.linspace(1, 0, len(crash))
            crash = crash * fade
            crash = np.clip(crash, -1, 1)
            crash = (crash * 32767).astype(np.int16)
            crash_stereo = np.column_stack((crash, crash))
            self.sounds['crash'] = pygame.sndarray.make_sound(crash_stereo)
            
            # Generate pickup sound (rising tone)
            pickup_duration = 0.2
            pickup_t = np.linspace(0, pickup_duration, int(sample_rate * pickup_duration))
            freq = np.linspace(400, 800, len(pickup_t))
            pickup = np.sin(2 * np.pi * freq * pickup_t / sample_rate)
            # Envelope
            envelope = np.exp(-3 * pickup_t)
            pickup = pickup * envelope * 0.4
            pickup = (pickup * 32767).astype(np.int16)
            pickup_stereo = np.column_stack((pickup, pickup))
            self.sounds['pickup'] = pygame.sndarray.make_sound(pickup_stereo)
            
            # Generate delivery sound (success chime)
            delivery_duration = 0.4
            delivery_t = np.linspace(0, delivery_duration, int(sample_rate * delivery_duration))
            delivery = (np.sin(2 * np.pi * 523 * delivery_t) * 0.3 +  # C
                       np.sin(2 * np.pi * 659 * delivery_t) * 0.3 +  # E
                       np.sin(2 * np.pi * 784 * delivery_t) * 0.3)   # G
            envelope = np.exp(-2 * delivery_t)
            delivery = delivery * envelope
            delivery = np.clip(delivery, -1, 1)
            delivery = (delivery * 32767).astype(np.int16)
            delivery_stereo = np.column_stack((delivery, delivery))
            self.sounds['delivery'] = pygame.sndarray.make_sound(delivery_stereo)
            
            # Generate horn sound (classic tractor horn - two tone)
            horn_duration = 0.5
            horn_t = np.linspace(0, horn_duration, int(sample_rate * horn_duration))
            # Two frequencies for classic "ah-oogah" style
            freq_low = 220   # A3
            freq_high = 330  # E4
            # First half low, second half high
            horn = np.zeros(len(horn_t))
            mid = len(horn_t) // 2
            horn[:mid] = np.sin(2 * np.pi * freq_low * horn_t[:mid]) * 0.6
            horn[mid:] = np.sin(2 * np.pi * freq_high * horn_t[mid:]) * 0.6
            # Add envelope
            envelope = np.ones(len(horn))
            envelope[:100] = np.linspace(0, 1, 100)  # Quick attack
            envelope[-100:] = np.linspace(1, 0, 100)  # Quick release
            horn = horn * envelope
            horn = np.clip(horn, -1, 1)
            horn = (horn * 32767).astype(np.int16)
            horn_stereo = np.column_stack((horn, horn))
            self.sounds['horn'] = pygame.sndarray.make_sound(horn_stereo)
            
            # Generate lights toggle sound (quick click)
            lights_duration = 0.1
            lights_t = np.linspace(0, lights_duration, int(sample_rate * lights_duration))
            lights = np.random.normal(0, 0.3, len(lights_t)) * np.exp(-20 * lights_t)
            lights = np.clip(lights, -1, 1)
            lights = (lights * 32767).astype(np.int16)
            lights_stereo = np.column_stack((lights, lights))
            self.sounds['lights'] = pygame.sndarray.make_sound(lights_stereo)
            
            # Generate reverse beep (warning beep)
            beep_duration = 0.8
            beep_t = np.linspace(0, beep_duration, int(sample_rate * beep_duration))
            # Three beeps
            beep = np.zeros(len(beep_t))
            beep_freq = 800
            for i in range(3):
                start_idx = int(i * len(beep_t) / 3)
                end_idx = int(start_idx + len(beep_t) / 6)
                beep[start_idx:end_idx] = np.sin(2 * np.pi * beep_freq * beep_t[start_idx:end_idx]) * 0.5
            beep = np.clip(beep, -1, 1)
            beep = (beep * 32767).astype(np.int16)
            beep_stereo = np.column_stack((beep, beep))
            self.sounds['reverse_beep'] = pygame.sndarray.make_sound(beep_stereo)
            
            # Generate turbo boost sound (rising whoosh)
            turbo_duration = 0.6
            turbo_t = np.linspace(0, turbo_duration, int(sample_rate * turbo_duration))
            # Rising frequency sweep
            turbo_freq = np.linspace(100, 400, len(turbo_t))
            turbo = np.sin(2 * np.pi * np.cumsum(turbo_freq) / sample_rate) * 0.4
            # Add noise for whoosh effect
            turbo += np.random.normal(0, 0.15, len(turbo)) * np.linspace(0, 1, len(turbo))
            envelope = np.exp(-1.5 * turbo_t)
            turbo = turbo * envelope
            turbo = np.clip(turbo, -1, 1)
            turbo = (turbo * 32767).astype(np.int16)
            turbo_stereo = np.column_stack((turbo, turbo))
            self.sounds['turbo'] = pygame.sndarray.make_sound(turbo_stereo)
            
            # Generate bell sound (ding)
            bell_duration = 0.5
            bell_t = np.linspace(0, bell_duration, int(sample_rate * bell_duration))
            # Bell harmonics
            bell = (np.sin(2 * np.pi * 1200 * bell_t) * 0.5 +
                   np.sin(2 * np.pi * 2400 * bell_t) * 0.3 +
                   np.sin(2 * np.pi * 3600 * bell_t) * 0.2)
            envelope = np.exp(-4 * bell_t)
            bell = bell * envelope
            bell = np.clip(bell, -1, 1)
            bell = (bell * 32767).astype(np.int16)
            bell_stereo = np.column_stack((bell, bell))
            self.sounds['bell'] = pygame.sndarray.make_sound(bell_stereo)
            
            # Generate radio static/switch sound
            radio_duration = 0.3
            radio_t = np.linspace(0, radio_duration, int(sample_rate * radio_duration))
            radio = np.random.normal(0, 0.4, len(radio_t))
            # Add some tone sweep
            radio += np.sin(2 * np.pi * np.linspace(1000, 200, len(radio_t)) * radio_t / sample_rate) * 0.3
            envelope = np.exp(-5 * radio_t)
            radio = radio * envelope
            radio = np.clip(radio, -1, 1)
            radio = (radio * 32767).astype(np.int16)
            radio_stereo = np.column_stack((radio, radio))
            self.sounds['radio'] = pygame.sndarray.make_sound(radio_stereo)
            
            # Generate wiper sound (swish)
            wiper_duration = 0.4
            wiper_t = np.linspace(0, wiper_duration, int(sample_rate * wiper_duration))
            # Low frequency swish
            wiper = (np.sin(2 * np.pi * 150 * wiper_t) * 0.3 +
                    np.random.normal(0, 0.2, len(wiper_t)))
            # Envelope for swish effect
            envelope = np.sin(np.pi * wiper_t / wiper_duration) * 0.8
            wiper = wiper * envelope
            wiper = np.clip(wiper, -1, 1)
            wiper = (wiper * 32767).astype(np.int16)
            wiper_stereo = np.column_stack((wiper, wiper))
            self.sounds['wiper'] = pygame.sndarray.make_sound(wiper_stereo)
            
            # ===== PLAYER 2 ALTERNATIVE SOUNDS =====
            # Generate alternative sounds for player 2 with different characteristics
            
            # Alternative horn (higher pitch, single tone)
            horn2_duration = 0.4
            horn2_t = np.linspace(0, horn2_duration, int(sample_rate * horn2_duration))
            horn2 = np.sin(2 * np.pi * 440 * horn2_t) * 0.6  # A4 note
            envelope = np.ones(len(horn2))
            envelope[:100] = np.linspace(0, 1, 100)
            envelope[-100:] = np.linspace(1, 0, 100)
            horn2 = horn2 * envelope
            horn2 = np.clip(horn2, -1, 1)
            horn2 = (horn2 * 32767).astype(np.int16)
            horn2_stereo = np.column_stack((horn2, horn2))
            self.sounds['horn2'] = pygame.sndarray.make_sound(horn2_stereo)
            
            # Alternative lights (double click)
            lights2_duration = 0.2
            lights2_t = np.linspace(0, lights2_duration, int(sample_rate * lights2_duration))
            click1 = np.random.normal(0, 0.3, int(len(lights2_t) * 0.4)) * np.exp(-30 * lights2_t[:int(len(lights2_t) * 0.4)])
            silence = np.zeros(int(len(lights2_t) * 0.2))
            click2 = np.random.normal(0, 0.3, int(len(lights2_t) * 0.4)) * np.exp(-30 * lights2_t[:int(len(lights2_t) * 0.4)])
            lights2 = np.concatenate([click1, silence, click2])
            lights2 = np.clip(lights2, -1, 1)
            lights2 = (lights2 * 32767).astype(np.int16)
            lights2_stereo = np.column_stack((lights2, lights2))
            self.sounds['lights2'] = pygame.sndarray.make_sound(lights2_stereo)
            
            # Alternative reverse beep (continuous beep)
            beep2_duration = 0.6
            beep2_t = np.linspace(0, beep2_duration, int(sample_rate * beep2_duration))
            beep2 = np.sin(2 * np.pi * 900 * beep2_t) * 0.5
            # Amplitude modulation for beep effect
            beep2 = beep2 * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * beep2_t))
            beep2 = np.clip(beep2, -1, 1)
            beep2 = (beep2 * 32767).astype(np.int16)
            beep2_stereo = np.column_stack((beep2, beep2))
            self.sounds['reverse_beep2'] = pygame.sndarray.make_sound(beep2_stereo)
            
            # Alternative turbo (descending whoosh)
            turbo2_duration = 0.5
            turbo2_t = np.linspace(0, turbo2_duration, int(sample_rate * turbo2_duration))
            turbo2_freq = np.linspace(500, 150, len(turbo2_t))
            turbo2 = np.sin(2 * np.pi * np.cumsum(turbo2_freq) / sample_rate) * 0.4
            turbo2 += np.random.normal(0, 0.12, len(turbo2)) * np.linspace(1, 0, len(turbo2))
            envelope = np.exp(-2 * turbo2_t)
            turbo2 = turbo2 * envelope
            turbo2 = np.clip(turbo2, -1, 1)
            turbo2 = (turbo2 * 32767).astype(np.int16)
            turbo2_stereo = np.column_stack((turbo2, turbo2))
            self.sounds['turbo2'] = pygame.sndarray.make_sound(turbo2_stereo)
            
            # Alternative bell (lower chime)
            bell2_duration = 0.6
            bell2_t = np.linspace(0, bell2_duration, int(sample_rate * bell2_duration))
            bell2 = (np.sin(2 * np.pi * 800 * bell2_t) * 0.5 +
                    np.sin(2 * np.pi * 1600 * bell2_t) * 0.3 +
                    np.sin(2 * np.pi * 2400 * bell2_t) * 0.2)
            envelope = np.exp(-3 * bell2_t)
            bell2 = bell2 * envelope
            bell2 = np.clip(bell2, -1, 1)
            bell2 = (bell2 * 32767).astype(np.int16)
            bell2_stereo = np.column_stack((bell2, bell2))
            self.sounds['bell2'] = pygame.sndarray.make_sound(bell2_stereo)
            
            # Alternative radio (digital beep)
            radio2_duration = 0.2
            radio2_t = np.linspace(0, radio2_duration, int(sample_rate * radio2_duration))
            radio2 = np.sin(2 * np.pi * 1500 * radio2_t) * 0.5
            envelope = np.exp(-10 * radio2_t)
            radio2 = radio2 * envelope
            radio2 = np.clip(radio2, -1, 1)
            radio2 = (radio2 * 32767).astype(np.int16)
            radio2_stereo = np.column_stack((radio2, radio2))
            self.sounds['radio2'] = pygame.sndarray.make_sound(radio2_stereo)
            
            # Alternative wiper (faster swish)
            wiper2_duration = 0.3
            wiper2_t = np.linspace(0, wiper2_duration, int(sample_rate * wiper2_duration))
            wiper2 = (np.sin(2 * np.pi * 200 * wiper2_t) * 0.3 +
                     np.random.normal(0, 0.15, len(wiper2_t)))
            envelope = np.sin(np.pi * wiper2_t / wiper2_duration) ** 2
            wiper2 = wiper2 * envelope
            wiper2 = np.clip(wiper2, -1, 1)
            wiper2 = (wiper2 * 32767).astype(np.int16)
            wiper2_stereo = np.column_stack((wiper2, wiper2))
            self.sounds['wiper2'] = pygame.sndarray.make_sound(wiper2_stereo)
            
        except Exception as e:
            print(f"Warning: Could not generate sounds: {e}")
            # Fallback - no sounds
            self.tractor_sound = None
        
    def play_sound(self, sound_name):
        """Play a sound effect.
        
        Args:
            sound_name (str): Name of the sound to play
        """
        if not self.sfx_enabled:
            return
        
        if sound_name in self.sounds:
            try:
                self.sounds[sound_name].play()
            except:
                pass
    
    def start_tractor_engine(self):
        """Start playing the tractor engine sound loop."""
        if not self.sfx_enabled or not self.tractor_sound:
            return
        
        try:
            if self.tractor_channel is None or not self.tractor_channel.get_busy():
                self.tractor_channel = self.tractor_sound.play(loops=-1)
                self.tractor_channel.set_volume(0.3)
        except:
            pass
    
    def stop_tractor_engine(self):
        """Stop the tractor engine sound."""
        if self.tractor_channel:
            try:
                self.tractor_channel.stop()
            except:
                pass
    
    def update_tractor_engine(self, is_moving, speed_factor=1.0):
        """Update tractor engine sound based on movement.
        
        Args:
            is_moving (bool): Whether tractor is moving
            speed_factor (float): Speed multiplier for pitch
        """
        if not self.sfx_enabled or not self.tractor_channel:
            return
        
        try:
            if is_moving:
                # Increase volume when moving
                volume = min(0.5, 0.3 + speed_factor * 0.2)
                self.tractor_channel.set_volume(volume)
            else:
                # Lower volume when idle
                self.tractor_channel.set_volume(0.2)
        except:
            pass
    
    def play_music(self, music_name):
        """Play background music.
        
        Args:
            music_name (str): Name of the music to play
        """
        if not self.music_enabled:
            return
        # Placeholder for music
        pass
    
    def stop_music(self):
        """Stop currently playing music."""
        pygame.mixer.music.stop()
    
    def toggle_music(self):
        """Toggle music on/off."""
        self.music_enabled = not self.music_enabled
        if not self.music_enabled:
            self.stop_music()
    
    def toggle_sfx(self):
        """Toggle sound effects on/off."""
        self.sfx_enabled = not self.sfx_enabled
