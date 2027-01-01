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
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        # Load sounds (using generated tones since we don't have audio files)
        self.create_sound_effects()
    
    def create_sound_effects(self):
        """Create simple sound effects using pygame's sound generation"""
        # Note: In a real game, you would load actual audio files
        # For now, we'll create placeholder sound effects
        
        try:
            # Create simple beep sounds with different frequencies
            self.sounds['collect'] = self.generate_tone(440, 0.1)  # A note
            self.sounds['wrong'] = self.generate_tone(220, 0.2)    # Lower note
            self.sounds['jump'] = self.generate_tone(330, 0.15)    # E note
            self.sounds['levelup'] = self.generate_tone(523, 0.3)  # C note
            self.sounds['gameover'] = self.generate_tone(196, 0.5) # G note
        except:
            # If sound generation fails, create empty sound dict
            self.sounds = {
                'collect': None,
                'wrong': None,
                'jump': None,
                'levelup': None,
                'gameover': None
            }
    
    def generate_tone(self, frequency, duration):
        """Generate a simple tone"""
        try:
            sample_rate = 22050
            n_samples = int(round(duration * sample_rate))
            
            # Create a simple sine wave
            buf = []
            for i in range(n_samples):
                value = int(4096 * ((i % int(sample_rate / frequency)) / 
                                   (sample_rate / frequency)))
                buf.append(value)
            
            # Convert to pygame sound
            sound = pygame.sndarray.make_sound(buf)
            return sound
        except:
            return None
    
    def play_sound(self, sound_name):
        """Play a sound effect"""
        if not self.sfx_enabled:
            return
        
        if sound_name in self.sounds and self.sounds[sound_name]:
            try:
                self.sounds[sound_name].set_volume(self.config.SFX_VOLUME)
                self.sounds[sound_name].play()
            except:
                pass
    
    def play_collect_sound(self):
        """Play letter collection sound"""
        self.play_sound('collect')
    
    def play_wrong_sound(self):
        """Play wrong answer sound"""
        self.play_sound('wrong')
    
    def play_jump_sound(self):
        """Play jump sound"""
        self.play_sound('jump')
    
    def play_levelup_sound(self):
        """Play level up sound"""
        self.play_sound('levelup')
    
    def play_gameover_sound(self):
        """Play game over sound"""
        self.play_sound('gameover')
    
    def toggle_music(self):
        """Toggle background music"""
        self.music_enabled = not self.music_enabled
        if not self.music_enabled:
            pygame.mixer.music.pause()
        else:
            pygame.mixer.music.unpause()
    
    def toggle_sfx(self):
        """Toggle sound effects"""
        self.sfx_enabled = not self.sfx_enabled
    
    def stop_all(self):
        """Stop all sounds"""
        pygame.mixer.stop()
        pygame.mixer.music.stop()
