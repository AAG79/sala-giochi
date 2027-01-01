"""
Input Manager - Handles joypad and keyboard/mouse input
"""

import pygame

class InputManager:
    """Manages all input from joypad, keyboard, and mouse"""
    
    def __init__(self, config):
        self.config = config
        self.joystick = None
        self.has_joystick = False
        self.has_rumble = False
        
        # Cursor position
        self.cursor_x = config.SCREEN_WIDTH // 2
        self.cursor_y = config.SCREEN_HEIGHT // 2
        
        # Button states
        self.buttons_pressed = {}
        self.buttons_just_pressed = {}
        
        # Hat state
        self.hat_state = (0, 0)
        self.hat_just_changed = False
        
        # Initialize joystick
        self._init_joystick()
    
    def _init_joystick(self):
        """Initialize joystick if available"""
        pygame.joystick.init()
        
        if pygame.joystick.get_count() > 0:
            self.joystick = pygame.joystick.Joystick(0)
            self.joystick.init()
            self.has_joystick = True
            print(f"Joystick connected: {self.joystick.get_name()}")
            
            # Check for rumble support
            try:
                if hasattr(self.joystick, 'rumble'):
                    self.has_rumble = True
                    print("✓ Vibration support available")
            except:
                self.has_rumble = False
        else:
            print("No joystick detected - using keyboard/mouse")
    
    def update(self):
        """Update input state"""
        # Reset just_pressed states
        self.buttons_just_pressed = {}
        self.hat_just_changed = False
        
        if not self.has_joystick:
            # Use mouse for cursor
            self.cursor_x, self.cursor_y = pygame.mouse.get_pos()
            return
        
        # Update cursor from left stick
        left_x = self.joystick.get_axis(self.config.JOY_AXIS_LX)
        left_y = self.joystick.get_axis(self.config.JOY_AXIS_LY)
        
        # Apply deadzone
        if abs(left_x) > self.config.CURSOR_DEADZONE:
            self.cursor_x += left_x * self.config.CURSOR_SPEED
        if abs(left_y) > self.config.CURSOR_DEADZONE:
            self.cursor_y += left_y * self.config.CURSOR_SPEED
        
        # Clamp cursor to screen
        self.cursor_x = max(0, min(self.config.SCREEN_WIDTH - 1, self.cursor_x))
        self.cursor_y = max(0, min(self.config.SCREEN_HEIGHT - 1, self.cursor_y))
    
    def handle_event(self, event):
        """Handle pygame events"""
        if event.type == pygame.JOYBUTTONDOWN:
            self.buttons_pressed[event.button] = True
            self.buttons_just_pressed[event.button] = True
        elif event.type == pygame.JOYBUTTONUP:
            self.buttons_pressed[event.button] = False
        elif event.type == pygame.JOYHATMOTION:
            old_hat = self.hat_state
            self.hat_state = event.value
            if old_hat != self.hat_state:
                self.hat_just_changed = True
    
    def is_button_pressed(self, button):
        """Check if button is currently pressed"""
        return self.buttons_pressed.get(button, False)
    
    def is_button_just_pressed(self, button):
        """Check if button was just pressed this frame"""
        return self.buttons_just_pressed.get(button, False)
    
    def get_axis(self, axis):
        """Get axis value"""
        if not self.has_joystick:
            return 0.0
        return self.joystick.get_axis(axis)
    
    def get_hat(self):
        """Get D-pad hat state"""
        if not self.has_joystick:
            return (0, 0)
        return self.hat_state
    
    def is_hat_just_changed(self):
        """Check if hat direction just changed"""
        return self.hat_just_changed
    
    def get_cursor_pos(self):
        """Get cursor position"""
        return (int(self.cursor_x), int(self.cursor_y))
    
    def get_right_stick_x(self):
        """Get right stick X with deadzone"""
        if not self.has_joystick:
            return 0.0
        value = self.joystick.get_axis(self.config.JOY_AXIS_RX)
        return value if abs(value) > self.config.CURSOR_DEADZONE else 0.0
    
    def get_left_trigger(self):
        """Get left trigger value (0.0 to 1.0)"""
        if not self.has_joystick:
            return 0.0
        # Triggers usually range from -1 to 1, convert to 0 to 1
        value = self.joystick.get_axis(self.config.JOY_AXIS_LT)
        return (value + 1.0) / 2.0
    
    def get_right_trigger(self):
        """Get right trigger value (0.0 to 1.0)"""
        if not self.has_joystick:
            return 0.0
        value = self.joystick.get_axis(self.config.JOY_AXIS_RT)
        return (value + 1.0) / 2.0
    
    def vibrate(self, low_frequency, high_frequency, duration):
        """Trigger controller vibration"""
        if not self.has_rumble:
            return
        
        try:
            self.joystick.rumble(low_frequency, high_frequency, duration)
        except:
            pass
    
    def stop_vibration(self):
        """Stop controller vibration"""
        if not self.has_rumble:
            return
        
        try:
            self.joystick.stop_rumble()
        except:
            pass
