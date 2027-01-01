"""
Input Manager - Handles keyboard and joystick input
"""

import pygame

class InputManager:
    """Manages input from keyboard and joystick/gamepad"""
    
    def __init__(self):
        self.joysticks = []
        self.joystick_enabled = False
        self.initialize_joysticks()
        
        # Button mappings (common gamepad layouts)
        self.BUTTON_A = 0  # Usually bottom button (A/X)
        self.BUTTON_B = 1  # Usually right button (B/Circle)
        self.BUTTON_START = 7  # Start button
        self.BUTTON_SELECT = 6  # Select/Back button
        
        # Axis thresholds
        self.AXIS_THRESHOLD = 0.3
    
    def initialize_joysticks(self):
        """Initialize connected joysticks/gamepads"""
        pygame.joystick.init()
        joystick_count = pygame.joystick.get_count()
        
        if joystick_count > 0:
            print(f"Found {joystick_count} joystick(s)")
            for i in range(joystick_count):
                joystick = pygame.joystick.Joystick(i)
                joystick.init()
                self.joysticks.append(joystick)
                print(f"  Joystick {i}: {joystick.get_name()}")
                print(f"    Axes: {joystick.get_numaxes()}")
                print(f"    Buttons: {joystick.get_numbuttons()}")
                print(f"    Hats: {joystick.get_numhats()}")
            
            self.joystick_enabled = True
        else:
            print("No joysticks found - using keyboard only")
    
    def get_move_direction(self):
        """Get movement direction from keyboard or joystick
        Returns: -1 (left), 0 (none), 1 (right)
        """
        direction = 0
        
        # Keyboard input
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction = -1
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction = 1
        
        # Joystick input (overrides keyboard if connected)
        if self.joystick_enabled and len(self.joysticks) > 0:
            joystick = self.joysticks[0]
            
            # Analog stick (axis 0 is usually left stick X-axis)
            if joystick.get_numaxes() > 0:
                axis_value = joystick.get_axis(0)
                if abs(axis_value) > self.AXIS_THRESHOLD:
                    direction = 1 if axis_value > 0 else -1
            
            # D-pad (hat)
            if joystick.get_numhats() > 0:
                hat = joystick.get_hat(0)
                if hat[0] != 0:
                    direction = hat[0]
        
        return direction
    
    def is_shoot_pressed(self, events):
        """Check if shoot button/key was pressed
        Returns: True if shoot was pressed this frame
        """
        # Check keyboard
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    return True
        
        # Check joystick buttons
        if self.joystick_enabled and len(self.joysticks) > 0:
            for event in events:
                if event.type == pygame.JOYBUTTONDOWN:
                    # A button or any of the face buttons
                    if event.button in [self.BUTTON_A, self.BUTTON_B]:
                        return True
        
        return False
    
    def is_pause_pressed(self, events):
        """Check if pause was pressed
        Returns: True if pause was pressed this frame
        """
        # Check keyboard
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
                    return True
        
        # Check joystick
        if self.joystick_enabled and len(self.joysticks) > 0:
            for event in events:
                if event.type == pygame.JOYBUTTONDOWN:
                    if event.button == self.BUTTON_START:
                        return True
        
        return False
    
    def is_menu_up(self, events):
        """Check if menu up was pressed"""
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP or event.key == pygame.K_w:
                    return True
        
        if self.joystick_enabled and len(self.joysticks) > 0:
            joystick = self.joysticks[0]
            
            # D-pad
            if joystick.get_numhats() > 0:
                for event in events:
                    if event.type == pygame.JOYHATMOTION:
                        if event.value[1] > 0:
                            return True
            
            # Analog stick
            for event in events:
                if event.type == pygame.JOYAXISMOTION:
                    if event.axis == 1:  # Y-axis
                        if event.value < -self.AXIS_THRESHOLD:
                            return True
        
        return False
    
    def is_menu_down(self, events):
        """Check if menu down was pressed"""
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    return True
        
        if self.joystick_enabled and len(self.joysticks) > 0:
            joystick = self.joysticks[0]
            
            # D-pad
            if joystick.get_numhats() > 0:
                for event in events:
                    if event.type == pygame.JOYHATMOTION:
                        if event.value[1] < 0:
                            return True
            
            # Analog stick
            for event in events:
                if event.type == pygame.JOYAXISMOTION:
                    if event.axis == 1:  # Y-axis
                        if event.value > self.AXIS_THRESHOLD:
                            return True
        
        return False
    
    def is_select_pressed(self, events):
        """Check if select/confirm was pressed"""
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    return True
        
        if self.joystick_enabled and len(self.joysticks) > 0:
            for event in events:
                if event.type == pygame.JOYBUTTONDOWN:
                    if event.button in [self.BUTTON_A, self.BUTTON_START]:
                        return True
        
        return False
    
    def get_status_text(self):
        """Get joystick status text for display"""
        if self.joystick_enabled and len(self.joysticks) > 0:
            return f"Gamepad: {self.joysticks[0].get_name()}"
        return "Gamepad: Not connected"
