"""
Sound Manager - Handles audio playback
"""

import pygame
import os

class SoundManager:
    """Manages game audio and sound effects"""
    
    def __init__(self, config):
        self.config = config
        self.sounds = {}
        self.music_enabled = True
        self.sfx_enabled = True
        
        # Initialize sound system
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            self.sound_available = True
        except:
            self.sound_available = False
            print("Warning: Sound system not available")
        
        if self.sound_available:
            self.create_sound_effects()
    
    def create_sound_effects(self):
        """Create simple sound effects using tone generation"""
        try:
            # Create sound effects with different frequencies
            self.sounds['shoot'] = self.generate_tone(440, 0.1, 'square')  # Player shoot
            self.sounds['enemy_shoot'] = self.generate_tone(220, 0.15, 'sine')  # Enemy shoot
            self.sounds['explosion'] = self.generate_noise(0.2)  # Explosion
            self.sounds['hit'] = self.generate_tone(180, 0.25, 'square')  # Player hit
            self.sounds['level_complete'] = self.generate_melody()  # Victory
            self.sounds['game_over'] = self.generate_tone(110, 0.5, 'sine')  # Game over
        except:
            print("Warning: Could not generate sound effects")
            self.sounds = {}
    
    def generate_tone(self, frequency, duration, wave_type='sine'):
        """Generate a tone with specified frequency and wave type"""
        try:
            import numpy as np
            sample_rate = 22050
            n_samples = int(duration * sample_rate)
            
            t = np.linspace(0, duration, n_samples, False)
            
            if wave_type == 'sine':
                wave = np.sin(2 * np.pi * frequency * t)
            elif wave_type == 'square':
                wave = np.sign(np.sin(2 * np.pi * frequency * t))
            else:
                wave = np.sin(2 * np.pi * frequency * t)
            
            # Apply envelope
            envelope = np.exp(-3 * t / duration)
            wave = wave * envelope
            
            # Scale to 16-bit range
            wave = (wave * 32767).astype(np.int16)
            
            # Stereo
            stereo_wave = np.column_stack((wave, wave))
            
            return pygame.sndarray.make_sound(stereo_wave)
        except:
            return None
    
    def generate_noise(self, duration):
        """Generate noise for explosion effect"""
        try:
            import numpy as np
            sample_rate = 22050
            n_samples = int(duration * sample_rate)
            
            # White noise
            wave = np.random.uniform(-1, 1, n_samples)
            
            # Apply envelope for explosion effect
            t = np.linspace(0, duration, n_samples, False)
            envelope = np.exp(-5 * t / duration)
            wave = wave * envelope
            
            # Scale to 16-bit range
            wave = (wave * 32767).astype(np.int16)
            
            # Stereo
            stereo_wave = np.column_stack((wave, wave))
            
            return pygame.sndarray.make_sound(stereo_wave)
        except:
            return None
    
    def generate_melody(self):
        """Generate a simple victory melody"""
        try:
            import numpy as np
            sample_rate = 22050
            
            # Victory notes: C-E-G-C
            notes = [523, 659, 784, 1047]
            note_duration = 0.15
            
            full_wave = np.array([], dtype=np.int16)
            
            for freq in notes:
                n_samples = int(note_duration * sample_rate)
                t = np.linspace(0, note_duration, n_samples, False)
                wave = np.sin(2 * np.pi * freq * t)
                
                # Envelope
                envelope = np.exp(-2 * t / note_duration)
                wave = wave * envelope
                
                wave = (wave * 32767).astype(np.int16)
                full_wave = np.concatenate([full_wave, wave])
            
            # Stereo
            stereo_wave = np.column_stack((full_wave, full_wave))
            
            return pygame.sndarray.make_sound(stereo_wave)
        except:
            return None
    
    def play_sound(self, sound_name):
        """Play a sound effect"""
        if not self.sfx_enabled or not self.sound_available:
            return
        
        if sound_name in self.sounds and self.sounds[sound_name]:
            try:
                channel = self.sounds[sound_name].play()
                if channel:
                    channel.set_volume(self.config.SFX_VOLUME)
            except:
                pass
    
    def play_shoot(self):
        """Play shoot sound"""
        self.play_sound('shoot')
    
    def play_enemy_shoot(self):
        """Play enemy shoot sound"""
        self.play_sound('enemy_shoot')
    
    def play_explosion(self):
        """Play explosion sound"""
        self.play_sound('explosion')
    
    def play_hit(self):
        """Play player hit sound"""
        self.play_sound('hit')
    
    def play_level_complete(self):
        """Play level complete sound"""
        self.play_sound('level_complete')
    
    def play_game_over(self):
        """Play game over sound"""
        self.play_sound('game_over')
    
    def toggle_music(self):
        """Toggle background music"""
        self.music_enabled = not self.music_enabled
    
    def toggle_sfx(self):
        """Toggle sound effects"""
        self.sfx_enabled = not self.sfx_enabled
    
    def stop_all(self):
        """Stop all sounds"""
        if self.sound_available:
            pygame.mixer.stop()
