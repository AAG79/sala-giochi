"""
Sound Manager - Handles audio playback with procedural sound generation
"""

import pygame

class SoundManager:
    """Manages game audio and sound effects"""
    
    def __init__(self, config):
        self.config = config
        self.sounds = {}
        self.sound_available = True
        
        # Initialize sound system
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        except:
            self.sound_available = False
            print("Warning: Sound system not available")
            return
        
        self.create_sound_effects()
    
    def create_sound_effects(self):
        """Create procedural sound effects"""
        try:
            import numpy as np
            
            # Draw sound - soft brush stroke
            self.sounds['draw'] = self.generate_tone(440, 0.05, 'sine')
            
            # Erase sound - softer whoosh
            self.sounds['erase'] = self.generate_tone(220, 0.05, 'sine')
            
            # Color change - pleasant chime
            self.sounds['color'] = self.generate_melody([523, 659], 0.08)
            
            # Tool change - click
            self.sounds['tool'] = self.generate_tone(800, 0.04, 'square')
            
            # Stamp - satisfying plop
            self.sounds['stamp'] = self.generate_bass_tone(200, 0.15)
            
            # Undo - reverse sound
            self.sounds['undo'] = self.generate_melody([659, 523], 0.08)
            
            # Clear - sweep
            self.sounds['clear'] = self.generate_sweep(440, 220, 0.3)
            
            # Save - success chime
            self.sounds['save'] = self.generate_melody([523, 659, 784], 0.12)
            
            # Button press - tick
            self.sounds['tick'] = self.generate_tone(1200, 0.03, 'sine')
            
            # Fill - swoosh
            self.sounds['fill'] = self.generate_sweep(220, 880, 0.2)
            
        except Exception as e:
            print(f"Warning: Could not generate sound effects: {e}")
            self.sounds = {}
    
    def generate_tone(self, frequency, duration, wave_type='sine'):
        """Generate a tone"""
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
            envelope = np.exp(-5 * t / duration)
            wave = wave * envelope
            
            # Scale to 16-bit
            wave = (wave * 32767 * 0.5).astype(np.int16)
            stereo_wave = np.column_stack((wave, wave))
            
            return pygame.sndarray.make_sound(stereo_wave)
        except:
            return None
    
    def generate_bass_tone(self, frequency, duration):
        """Generate a tone with bass layer"""
        try:
            import numpy as np
            sample_rate = 22050
            n_samples = int(duration * sample_rate)
            
            t = np.linspace(0, duration, n_samples, False)
            
            # Main frequency
            wave = np.sin(2 * np.pi * frequency * t) * 0.5
            
            # Bass layer
            bass = np.sin(2 * np.pi * (frequency / 2) * t) * 0.5
            
            # Combine
            combined = wave + bass
            
            # Apply envelope
            envelope = np.exp(-4 * t / duration)
            combined = combined * envelope
            
            # Scale to 16-bit
            combined = (combined * 32767 * 0.6).astype(np.int16)
            stereo_wave = np.column_stack((combined, combined))
            
            return pygame.sndarray.make_sound(stereo_wave)
        except:
            return None
    
    def generate_melody(self, notes, note_duration):
        """Generate a melody"""
        try:
            import numpy as np
            sample_rate = 22050
            
            full_wave = np.array([], dtype=np.int16)
            
            for freq in notes:
                n_samples = int(note_duration * sample_rate)
                t = np.linspace(0, note_duration, n_samples, False)
                wave = np.sin(2 * np.pi * freq * t)
                
                envelope = np.exp(-3 * t / note_duration)
                wave = wave * envelope
                wave = (wave * 32767 * 0.4).astype(np.int16)
                full_wave = np.concatenate([full_wave, wave])
            
            stereo_wave = np.column_stack((full_wave, full_wave))
            return pygame.sndarray.make_sound(stereo_wave)
        except:
            return None
    
    def generate_sweep(self, start_freq, end_freq, duration):
        """Generate a frequency sweep"""
        try:
            import numpy as np
            sample_rate = 22050
            n_samples = int(duration * sample_rate)
            
            t = np.linspace(0, duration, n_samples, False)
            
            # Frequency sweep
            freq_sweep = np.linspace(start_freq, end_freq, n_samples)
            phase = np.cumsum(2 * np.pi * freq_sweep / sample_rate)
            wave = np.sin(phase)
            
            # Apply envelope
            envelope = np.exp(-2 * t / duration)
            wave = wave * envelope
            
            # Scale to 16-bit
            wave = (wave * 32767 * 0.5).astype(np.int16)
            stereo_wave = np.column_stack((wave, wave))
            
            return pygame.sndarray.make_sound(stereo_wave)
        except:
            return None
    
    def play_sound(self, sound_name):
        """Play a sound effect"""
        if not self.sound_available:
            return
        
        if sound_name in self.sounds and self.sounds[sound_name]:
            try:
                channel = self.sounds[sound_name].play()
                if channel:
                    channel.set_volume(self.config.SFX_VOLUME)
            except:
                pass
    
    def play_draw(self):
        """Play draw sound"""
        self.play_sound('draw')
    
    def play_erase(self):
        """Play erase sound"""
        self.play_sound('erase')
    
    def play_color(self):
        """Play color change sound"""
        self.play_sound('color')
    
    def play_tool(self):
        """Play tool change sound"""
        self.play_sound('tool')
    
    def play_stamp(self):
        """Play stamp sound"""
        self.play_sound('stamp')
    
    def play_undo(self):
        """Play undo sound"""
        self.play_sound('undo')
    
    def play_clear(self):
        """Play clear sound"""
        self.play_sound('clear')
    
    def play_save(self):
        """Play save sound"""
        self.play_sound('save')
    
    def play_tick(self):
        """Play tick sound"""
        self.play_sound('tick')
    
    def play_fill(self):
        """Play fill sound"""
        self.play_sound('fill')
