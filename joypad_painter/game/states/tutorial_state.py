"""
Tutorial State - Interactive tutorial for learning controls
"""

import pygame
import math

class TutorialState:
    """Tutorial state for learning joypad controls"""
    
    def __init__(self, game_manager):
        self.game_manager = game_manager
        self.config = game_manager.config
        self.screen = game_manager.screen
        self.input_manager = game_manager.input_manager
        self.sound_manager = game_manager.sound_manager
        
        # Tutorial steps
        self.current_step = 0
        self.steps_completed = [False] * len(self.config.TUTORIAL_STEPS)
        
        # Test canvas for tutorial
        self.test_surface = pygame.Surface((400, 300))
        self.test_surface.fill(self.config.WHITE)
        self.test_color = self.config.RED
        self.test_size = 10
        
        # Fonts
        self.title_font = pygame.font.Font(None, 48)
        self.text_font = pygame.font.Font(None, 32)
        self.small_font = pygame.font.Font(None, 24)
        
        # Animation
        self.arrow_pulse = 0
    
    def enter(self):
        """Called when entering this state"""
        pygame.mouse.set_visible(True)
        self.current_step = 0
        self.test_surface.fill(self.config.WHITE)
    
    def exit(self):
        """Called when exiting this state"""
        pass
    
    def update(self, events):
        """Update tutorial state"""
        self.input_manager.update()
        
        for event in events:
            self.input_manager.handle_event(event)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.game_manager.change_state('menu')
                elif event.key == pygame.K_SPACE:
                    self.next_step()
        
        # Check for tutorial completion
        self.check_step_completion()
        
        # Handle tutorial interactions
        self.handle_tutorial_interaction()
        
        # Update animation
        self.arrow_pulse += 0.1
    
    def check_step_completion(self):
        """Check if current step is completed"""
        step = self.current_step
        
        if step == 0:  # Move left stick
            if abs(self.input_manager.get_axis(self.config.JOY_AXIS_LX)) > 0.5 or \
               abs(self.input_manager.get_axis(self.config.JOY_AXIS_LY)) > 0.5:
                self.complete_step()
        
        elif step == 1:  # Press A for color
            if self.input_manager.is_button_just_pressed(self.config.JOY_BUTTON_A):
                self.test_color = self.config.BLUE
                self.complete_step()
        
        elif step == 2:  # Press B for eraser
            if self.input_manager.is_button_just_pressed(self.config.JOY_BUTTON_B):
                self.complete_step()
        
        elif step == 3:  # Press D-pad for stamp
            if self.input_manager.is_hat_just_changed():
                hat = self.input_manager.get_hat()
                if hat != (0, 0):
                    self.complete_step()
        
        elif step == 4:  # Move right stick for size
            if abs(self.input_manager.get_right_stick_x()) > 0.5:
                self.test_size = min(30, max(5, self.test_size + int(self.input_manager.get_right_stick_x() * 2)))
                self.complete_step()
        
        elif step == 5:  # Press Start
            if self.input_manager.is_button_just_pressed(self.config.JOY_BUTTON_START):
                self.complete_step()
        
        elif step == 6:  # Press Back/Select
            if self.input_manager.is_button_just_pressed(self.config.JOY_BUTTON_BACK):
                self.complete_step()
    
    def handle_tutorial_interaction(self):
        """Handle drawing during tutorial"""
        cursor_pos = self.input_manager.get_cursor_pos()
        
        # Simple drawing on test surface
        right_trigger = self.input_manager.get_right_trigger()
        if right_trigger > 0.5:
            # Draw on test surface
            test_x = (cursor_pos[0] - 300) 
            test_y = (cursor_pos[1] - 250)
            
            if 0 <= test_x < 400 and 0 <= test_y < 300:
                pygame.draw.circle(self.test_surface, self.test_color, (int(test_x), int(test_y)), self.test_size)
    
    def complete_step(self):
        """Mark current step as complete and move to next"""
        if not self.steps_completed[self.current_step]:
            self.steps_completed[self.current_step] = True
            self.sound_manager.play_save()
            self.input_manager.vibrate(0.5, 0.5, 150)
    
    def next_step(self):
        """Move to next tutorial step"""
        if self.current_step < len(self.config.TUTORIAL_STEPS) - 1:
            if self.steps_completed[self.current_step]:
                self.current_step += 1
                self.sound_manager.play_tick()
        else:
            # Tutorial complete
            if all(self.steps_completed):
                self.game_manager.change_state('paint')
    
    def draw(self):
        """Draw tutorial state"""
        # Background
        self.screen.fill(self.config.LIGHT_GRAY)
        
        # Title
        title = self.title_font.render("🎮 Joypad Tutorial", True, self.config.BLACK)
        title_rect = title.get_rect(center=(self.config.SCREEN_WIDTH // 2, 40))
        self.screen.blit(title, title_rect)
        
        # Current step
        step_text = f"Step {self.current_step + 1} of {len(self.config.TUTORIAL_STEPS)}"
        step_surf = self.text_font.render(step_text, True, self.config.DARK_GRAY)
        step_rect = step_surf.get_rect(center=(self.config.SCREEN_WIDTH // 2, 90))
        self.screen.blit(step_surf, step_rect)
        
        # Instruction
        instruction = self.config.TUTORIAL_STEPS[self.current_step]
        inst_surf = self.text_font.render(instruction, True, self.config.BLUE)
        inst_rect = inst_surf.get_rect(center=(self.config.SCREEN_WIDTH // 2, 140))
        
        # Highlight box
        box_rect = inst_rect.inflate(40, 20)
        pygame.draw.rect(self.screen, self.config.WHITE, box_rect, border_radius=10)
        pygame.draw.rect(self.screen, self.config.BLUE, box_rect, 3, border_radius=10)
        self.screen.blit(inst_surf, inst_rect)
        
        # Completion indicator
        if self.steps_completed[self.current_step]:
            check = self.title_font.render("✓", True, self.config.GREEN)
            check_rect = check.get_rect(center=(self.config.SCREEN_WIDTH // 2, 190))
            self.screen.blit(check, check_rect)
            
            # Next button hint
            next_hint = self.small_font.render("Press SPACE to continue", True, self.config.GREEN)
            next_rect = next_hint.get_rect(center=(self.config.SCREEN_WIDTH // 2, 230))
            self.screen.blit(next_hint, next_rect)
        
        # Test canvas
        canvas_x = 300
        canvas_y = 250
        self.screen.blit(self.test_surface, (canvas_x, canvas_y))
        pygame.draw.rect(self.screen, self.config.BLACK, 
                        pygame.Rect(canvas_x, canvas_y, 400, 300), 3)
        
        # Canvas label
        label = self.small_font.render("Practice Area", True, self.config.DARK_GRAY)
        label_rect = label.get_rect(center=(canvas_x + 200, canvas_y - 15))
        self.screen.blit(label, label_rect)
        
        # Progress indicators
        self.draw_progress()
        
        # Cursor
        cursor_pos = self.input_manager.get_cursor_pos()
        pygame.draw.circle(self.screen, self.test_color, cursor_pos, self.test_size)
        pygame.draw.circle(self.screen, self.config.BLACK, cursor_pos, self.test_size, 2)
        
        # Exit hint
        exit_hint = self.small_font.render("Press ESC to return to menu", True, self.config.DARK_GRAY)
        exit_rect = exit_hint.get_rect(center=(self.config.SCREEN_WIDTH // 2, self.config.SCREEN_HEIGHT - 30))
        self.screen.blit(exit_hint, exit_rect)
    
    def draw_progress(self):
        """Draw progress indicators for all steps"""
        y_start = 280
        x_start = 50
        
        for i, completed in enumerate(self.steps_completed):
            x = x_start
            y = y_start + i * 40
            
            # Circle indicator
            color = self.config.GREEN if completed else self.config.GRAY
            pygame.draw.circle(self.screen, color, (x, y), 12)
            pygame.draw.circle(self.screen, self.config.BLACK, (x, y), 12, 2)
            
            # Step number or checkmark
            if completed:
                check = self.small_font.render("✓", True, self.config.WHITE)
            else:
                check = self.small_font.render(str(i + 1), True, self.config.WHITE)
            
            check_rect = check.get_rect(center=(x, y))
            self.screen.blit(check, check_rect)
            
            # Current step indicator
            if i == self.current_step and not completed:
                # Pulsing arrow
                arrow_offset = int(abs(math.sin(self.arrow_pulse)) * 10)
                arrow = self.text_font.render("→", True, self.config.BLUE)
                arrow_rect = arrow.get_rect(center=(x - 30 - arrow_offset, y))
                self.screen.blit(arrow, arrow_rect)
