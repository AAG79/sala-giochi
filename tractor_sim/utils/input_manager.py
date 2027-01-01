"""Input manager for handling joypad and keyboard controls."""

import pygame


class InputManager:
    """Manages joypad and keyboard input."""
    
    def __init__(self):
        """Initialize the input manager."""
        self.joysticks = []
        self.axis_biases = {}  # Store bias for each joystick: {joy_id: {axis_idx: bias_value}}
        self.init_joystick()
        
    def init_joystick(self):
        """Initialize all available joysticks."""
        pygame.joystick.init()
        num_joysticks = pygame.joystick.get_count()
        for i in range(num_joysticks):
            joystick = pygame.joystick.Joystick(i)
            joystick.init()
            self.joysticks.append(joystick)
            print(f"Joystick {i} detected: {joystick.get_name()}")
            
            # Calibrate initial axis positions (assuming sticks are centered)
            self.axis_biases[i] = {}
            pygame.event.pump()  # Ensure we have fresh data
            for axis in range(joystick.get_numaxes()):
                val = joystick.get_axis(axis)
                if abs(val) > 0.1:  # If significantly off-center, assume it's a bias
                    self.axis_biases[i][axis] = val
                    print(f"  - Calibrated Axis {axis} bias: {val:.2f}")
        
        if num_joysticks == 0:
            print("No joystick detected. Use arrow keys and SPACE.")
    
    def get_movement(self, joypad_id=0):
        """Get movement input from joypad or keyboard for a specific player.
        
        Args:
            joypad_id (int): Which joypad to read from (0 or 1)
        
        Returns:
            tuple: (horizontal, vertical) movement values (-1 to 1)
        """
        horizontal = 0
        vertical = 0
        
        # Joypad input for this player
        if joypad_id < len(self.joysticks):
            joystick = self.joysticks[joypad_id]
            try:
                # Get raw values
                raw_h = joystick.get_axis(0)
                raw_v = joystick.get_axis(1)
                
                # Apply bias correction if exists
                bias_h = self.axis_biases.get(joypad_id, {}).get(0, 0)
                bias_v = self.axis_biases.get(joypad_id, {}).get(1, 0)
                
                horizontal = raw_h - bias_h
                vertical = raw_v - bias_v
                
                # Apply deadzone
                if abs(horizontal) < 0.15:
                    horizontal = 0
                if abs(vertical) < 0.15:
                    vertical = 0
                    
                # Clamp values to -1.0 to 1.0
                horizontal = max(-1.0, min(1.0, horizontal))
                vertical = max(-1.0, min(1.0, vertical))
            except:
                pass
        
        # Keyboard fallback - only for player 1
        if joypad_id != 0:
            return horizontal, vertical
        
        keys = pygame.key.get_pressed()
        
        # Arrow keys or WASD for player 1
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            horizontal = -1
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            horizontal = 1
            
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            vertical = -1
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            vertical = 1
            
        return horizontal, vertical
    
    def get_horn_pressed(self, joypad_id=0):
        """Check if horn button is pressed for a specific player.
        
        Args:
            joypad_id (int): Which joypad to read from (0 or 1)
        
        Returns:
            bool: True if horn button is pressed
        """
        # Joypad button 1
        if joypad_id < len(self.joysticks):
            joystick = self.joysticks[joypad_id]
            try:
                if joystick.get_button(1):
                    return True
            except:
                pass
        
        # Keyboard fallback - only for player 1
        if joypad_id != 0:
            return False
        keys = pygame.key.get_pressed()
        return keys[pygame.K_h]
    
    def get_grab_pressed(self):
        """Check if grab button is pressed.
        
        Returns:
            bool: True if grab button was just pressed
        """
        # Joypad button 0 (for player 1)
        if len(self.joysticks) > 0:
            joystick = self.joysticks[0]
            try:
                if joystick.get_button(0):
                    return True
            except:
                pass
        
        # Keyboard fallback
        keys = pygame.key.get_pressed()
        return keys[pygame.K_SPACE]
    
    def get_button_pressed(self, button_id, joypad_id=0):
        """Check if a specific button is pressed.
        
        Args:
            button_id (int): Button number to check
            joypad_id (int): Which joypad to read from (0 or 1)
        
        Returns:
            bool: True if button is pressed
        """
        if joypad_id < len(self.joysticks):
            joystick = self.joysticks[joypad_id]
            try:
                if button_id < joystick.get_numbuttons():
                    return joystick.get_button(button_id)
            except:
                pass
        return False
    
    def rumble(self, joypad_id=0, low_frequency=0.5, high_frequency=0.8, duration=500):
        """Trigger vibration/rumble on a joypad.
        
        Args:
            joypad_id (int): Which joypad to rumble (0 or 1)
            low_frequency (float): Low frequency motor intensity (0.0 to 1.0)
            high_frequency (float): High frequency motor intensity (0.0 to 1.0)
            duration (int): Duration in milliseconds
        """
        if joypad_id < len(self.joysticks):
            joystick = self.joysticks[joypad_id]
            try:
                # Check if rumble is supported
                if hasattr(joystick, 'rumble'):
                    joystick.rumble(low_frequency, high_frequency, duration)
            except Exception as e:
                # Silently fail if rumble not supported
                pass
    
    def cleanup(self):
        """Clean up joystick resources."""
        for joystick in self.joysticks:
            joystick.quit()
