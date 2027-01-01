"""
Menu State - Main menu
"""

import pygame
import math

class MenuState:
    """Main menu state"""
    
    def __init__(self, game_manager):
        self.game_manager = game_manager
        self.config = game_manager.config
        self.screen = game_manager.screen
        self.input_manager = game_manager.input_manager
        self.sound_manager = game_manager.sound_manager
        
        # Menu options
        self.options = [
            ("Start Painting", "paint"),
            ("Tutorial", "tutorial"),
            ("Quit", "quit")
        ]
        self.selected_index = 0
        
        # Fonts
        self.title_font = pygame.font.Font(None, 72)
        self.option_font = pygame.font.Font(None, 48)
        self.subtitle_font = pygame.font.Font(None, 32)
        
        # Animation
        self.pulse = 0
    
    def enter(self):
        """Called when entering this state"""
        pygame.mouse.set_visible(True)
    
    def exit(self):
        """Called when exiting this state"""
        pass
    
    def update(self, events):
        """Update menu state"""
        self.input_manager.update()
        
        for event in events:
            self.input_manager.handle_event(event)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.move_selection(-1)
                elif event.key == pygame.K_DOWN:
                    self.move_selection(1)
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    self.select_option()
                elif event.key == pygame.K_ESCAPE:
                    self.quit_game()
        
        # Handle joypad
        if self.input_manager.is_button_just_pressed(self.config.JOY_BUTTON_A):
            self.select_option()
        
        if self.input_manager.is_button_just_pressed(self.config.JOY_BUTTON_B):
            self.quit_game()
        
        # D-pad navigation
        if self.input_manager.is_hat_just_changed():
            hat = self.input_manager.get_hat()
            if hat[1] > 0:  # Up
                self.move_selection(-1)
            elif hat[1] < 0:  # Down
                self.move_selection(1)
        
        # Update animation
        self.pulse += 0.1
    
    def move_selection(self, direction):
        """Move menu selection"""
        self.selected_index = (self.selected_index + direction) % len(self.options)
        self.sound_manager.play_tick()
        self.input_manager.vibrate(0.2, 0.2, 50)
    
    def select_option(self):
        """Select current menu option"""
        option_name, action = self.options[self.selected_index]
        
        if action == "paint":
            self.game_manager.change_state('paint')
        elif action == "tutorial":
            self.game_manager.change_state('tutorial')
        elif action == "quit":
            self.quit_game()
        
        self.sound_manager.play_tick()
        self.input_manager.vibrate(0.4, 0.4, 100)
    
    def quit_game(self):
        """Quit the game"""
        self.game_manager.running = False
    
    def draw(self):
        """Draw menu state"""
        # Background gradient
        for y in range(self.config.SCREEN_HEIGHT):
            color_value = int(100 + (y / self.config.SCREEN_HEIGHT) * 155)
            pygame.draw.line(self.screen, (color_value, color_value, 255), 
                           (0, y), (self.config.SCREEN_WIDTH, y))
        
        # Title
        title = self.title_font.render("🎨 Joypad Painter", True, self.config.WHITE)
        title_rect = title.get_rect(center=(self.config.SCREEN_WIDTH // 2, 150))
        
        # Shadow
        shadow = self.title_font.render("🎨 Joypad Painter", True, (0, 0, 0))
        shadow_rect = shadow.get_rect(center=(self.config.SCREEN_WIDTH // 2 + 3, 153))
        self.screen.blit(shadow, shadow_rect)
        self.screen.blit(title, title_rect)
        
        # Subtitle
        subtitle = self.subtitle_font.render("Learn to use your gamepad!", True, self.config.YELLOW)
        subtitle_rect = subtitle.get_rect(center=(self.config.SCREEN_WIDTH // 2, 220))
        self.screen.blit(subtitle, subtitle_rect)
        
        # Menu options
        y_offset = 350
        for i, (option_name, _) in enumerate(self.options):
            # Determine color and size based on selection
            if i == self.selected_index:
                # Pulsing effect for selected option
                scale = 1.0 + abs(math.sin(self.pulse)) * 0.1
                color = self.config.YELLOW
                
                # Selection indicator
                indicator = self.option_font.render("→", True, color)
                indicator_rect = indicator.get_rect(center=(self.config.SCREEN_WIDTH // 2 - 150, y_offset + i * 80))
                self.screen.blit(indicator, indicator_rect)
            else:
                scale = 1.0
                color = self.config.WHITE
            
            # Option text
            option_surf = self.option_font.render(option_name, True, color)
            option_rect = option_surf.get_rect(center=(self.config.SCREEN_WIDTH // 2, y_offset + i * 80))
            self.screen.blit(option_surf, option_rect)
        
        # Controls hint
        hint_font = pygame.font.Font(None, 24)
        hints = [
            "Keyboard: Arrow keys + Enter",
            "Gamepad: D-Pad + A button"
        ]
        y = self.config.SCREEN_HEIGHT - 80
        for hint in hints:
            hint_surf = hint_font.render(hint, True, self.config.WHITE)
            hint_rect = hint_surf.get_rect(center=(self.config.SCREEN_WIDTH // 2, y))
            self.screen.blit(hint_surf, hint_rect)
            y += 30
