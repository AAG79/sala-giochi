"""
Paint State - Main painting screen
"""

import pygame
from game.tools.canvas import Canvas
from utils.stamp_generator import StampGenerator

class PaintState:
    """Main painting state"""
    
    def __init__(self, game_manager):
        self.game_manager = game_manager
        self.config = game_manager.config
        self.screen = game_manager.screen
        self.input_manager = game_manager.input_manager
        self.sound_manager = game_manager.sound_manager
        
        # Canvas
        self.canvas = Canvas(self.config)
        
        # Drawing state
        self.current_color_index = 0
        self.current_color = self.config.PALETTE_COLORS[0][1]
        self.brush_size = self.config.DEFAULT_BRUSH_SIZE
        self.current_tool = self.config.TOOL_PENCIL
        self.current_stamp = 0
        
        # Drawing state
        self.is_drawing = False
        self.last_mouse_state = False
        
        # Fonts
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)
        self.title_font = pygame.font.Font(None, 36)
        
        # UI elements
        self.show_controls = True
        self.feedback_text = ""
        self.feedback_timer = 0
        
        # Button hold detection
        self.button_hold_frames = {}
    
    def enter(self):
        """Called when entering this state"""
        pygame.mouse.set_visible(True)
    
    def exit(self):
        """Called when exiting this state"""
        pass
    
    def update(self, events):
        """Update paint state"""
        # Update input manager
        self.input_manager.update()
        
        # Handle events
        for event in events:
            self.input_manager.handle_event(event)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.game_manager.change_state('menu')
                elif event.key == pygame.K_s and pygame.key.get_mods() & pygame.KMOD_CTRL:
                    self.save_painting()
                elif event.key == pygame.K_z and pygame.key.get_mods() & pygame.KMOD_CTRL:
                    self.undo()
                elif event.key == pygame.K_c:
                    self.clear_canvas()
        
        # Handle joypad input
        self.handle_joypad_input()
        
        # Handle drawing
        self.handle_drawing()
        
        # Update feedback timer
        if self.feedback_timer > 0:
            self.feedback_timer -= 1
    
    def handle_joypad_input(self):
        """Handle joypad button presses"""
        # A button - Cycle color
        if self.input_manager.is_button_just_pressed(self.config.JOY_BUTTON_A):
            self.cycle_color()
        
        # B button - Toggle eraser
        if self.input_manager.is_button_just_pressed(self.config.JOY_BUTTON_B):
            self.toggle_eraser()
        
        # X button - Cycle color (alternate)
        if self.input_manager.is_button_just_pressed(self.config.JOY_BUTTON_X):
            self.cycle_color()
        
        # Y button - Cycle color (alternate)
        if self.input_manager.is_button_just_pressed(self.config.JOY_BUTTON_Y):
            self.cycle_color()
        
        # Start button - Menu
        if self.input_manager.is_button_just_pressed(self.config.JOY_BUTTON_START):
            self.open_menu()
        
        # Back/Select button - Undo
        if self.input_manager.is_button_just_pressed(self.config.JOY_BUTTON_BACK):
            self.undo()
        
        # Right stick X - Change brush size
        right_stick_x = self.input_manager.get_right_stick_x()
        if abs(right_stick_x) > 0:
            self.adjust_brush_size(right_stick_x)
        
        # D-pad - Stamps
        if self.input_manager.is_hat_just_changed():
            hat = self.input_manager.get_hat()
            if hat != (0, 0):
                self.place_stamp(hat)
    
    def handle_drawing(self):
        """Handle drawing on canvas"""
        cursor_pos = self.input_manager.get_cursor_pos()
        
        # Check if cursor is on canvas
        if not self.is_on_canvas(cursor_pos):
            self.canvas.reset_draw_position()
            self.is_drawing = False
            return
        
        # Check if drawing (mouse button or trigger)
        mouse_buttons = pygame.mouse.get_pressed()
        is_mouse_down = mouse_buttons[0]
        
        # Or use right trigger for drawing
        right_trigger = self.input_manager.get_right_trigger()
        is_trigger_down = right_trigger > 0.5
        
        is_currently_drawing = is_mouse_down or is_trigger_down
        
        if is_currently_drawing:
            if not self.is_drawing:
                # Just started drawing
                self.is_drawing = True
                self.canvas.set_last_draw_pos(cursor_pos)
                self.canvas.draw_point(cursor_pos, self.current_color, self.brush_size, self.current_tool)
                
                # Play sound
                if self.current_tool == self.config.TOOL_ERASER:
                    self.sound_manager.play_erase()
                else:
                    self.sound_manager.play_draw()
                
                # Vibration feedback
                self.input_manager.vibrate(0.1, 0.1, 30)
            else:
                # Continue drawing
                last_pos = self.canvas.get_last_draw_pos()
                if last_pos:
                    self.canvas.draw_line(last_pos, cursor_pos, self.current_color, self.brush_size, self.current_tool)
                else:
                    self.canvas.draw_point(cursor_pos, self.current_color, self.brush_size, self.current_tool)
                
                self.canvas.set_last_draw_pos(cursor_pos)
        else:
            if self.is_drawing:
                # Just stopped drawing
                self.canvas.save_state()
                self.canvas.reset_draw_position()
                self.is_drawing = False
    
    def cycle_color(self):
        """Cycle to next color in palette"""
        self.current_color_index = (self.current_color_index + 1) % len(self.config.PALETTE_COLORS)
        color_name, color = self.config.PALETTE_COLORS[self.current_color_index]
        self.current_color = color
        self.current_tool = self.config.TOOL_PENCIL
        
        self.show_feedback(f"Color: {color_name}")
        self.sound_manager.play_color()
        self.input_manager.vibrate(0.3, 0.3, 100)
    
    def toggle_eraser(self):
        """Toggle between pencil and eraser"""
        if self.current_tool == self.config.TOOL_ERASER:
            self.current_tool = self.config.TOOL_PENCIL
            self.show_feedback("Pencil")
        else:
            self.current_tool = self.config.TOOL_ERASER
            self.show_feedback("Eraser")
        
        self.sound_manager.play_tool()
        self.input_manager.vibrate(0.4, 0.4, 80)
    
    def adjust_brush_size(self, direction):
        """Adjust brush size"""
        change = int(direction * self.config.BRUSH_SIZE_STEP)
        self.brush_size += change
        self.brush_size = max(self.config.MIN_BRUSH_SIZE, 
                              min(self.config.MAX_BRUSH_SIZE, self.brush_size))
    
    def place_stamp(self, hat_direction):
        """Place a stamp based on D-pad direction"""
        # Map D-pad directions to stamps
        stamp_map = {
            (0, 1): 0,    # Up - star
            (1, 0): 1,    # Right - heart
            (0, -1): 2,   # Down - smiley
            (-1, 0): 3,   # Left - house
        }
        
        stamp_index = stamp_map.get(hat_direction, 0)
        if stamp_index < len(self.config.STAMPS):
            stamp_type = self.config.STAMPS[stamp_index]
            cursor_pos = self.input_manager.get_cursor_pos()
            
            if self.is_on_canvas(cursor_pos):
                # Generate stamp
                stamp_size = self.brush_size * 4
                stamp = StampGenerator.generate_stamp(stamp_type, stamp_size, self.current_color)
                
                if stamp:
                    self.canvas.draw_stamp(cursor_pos, stamp)
                    self.canvas.save_state()
                    
                    self.show_feedback(f"Stamp: {stamp_type.capitalize()}")
                    self.sound_manager.play_stamp()
                    self.input_manager.vibrate(0.6, 0.6, 150)
    
    def undo(self):
        """Undo last action"""
        if self.canvas.undo():
            self.show_feedback("Undo")
            self.sound_manager.play_undo()
            self.input_manager.vibrate(0.3, 0.3, 80)
    
    def clear_canvas(self):
        """Clear the canvas"""
        self.canvas.clear()
        self.show_feedback("Canvas Cleared!")
        self.sound_manager.play_clear()
        self.input_manager.vibrate(0.7, 0.7, 200)
    
    def save_painting(self):
        """Save the painting"""
        filepath = self.canvas.save_to_file()
        self.show_feedback(f"Saved: {filepath}")
        self.sound_manager.play_save()
        self.input_manager.vibrate(0.5, 0.5, 150)
    
    def open_menu(self):
        """Open menu"""
        self.game_manager.change_state('menu')
        self.sound_manager.play_tick()
    
    def is_on_canvas(self, pos):
        """Check if position is on canvas"""
        x, y = pos
        return (self.config.CANVAS_X <= x < self.config.CANVAS_X + self.config.CANVAS_WIDTH and
                self.config.CANVAS_Y <= y < self.config.CANVAS_Y + self.config.CANVAS_HEIGHT)
    
    def show_feedback(self, text):
        """Show feedback message"""
        self.feedback_text = text
        self.feedback_timer = 120  # 2 seconds at 60 FPS
    
    def draw(self):
        """Draw paint state"""
        # Background
        self.screen.fill(self.config.LIGHT_GRAY)
        
        # Draw canvas
        canvas_rect = pygame.Rect(self.config.CANVAS_X, self.config.CANVAS_Y,
                                  self.config.CANVAS_WIDTH, self.config.CANVAS_HEIGHT)
        self.screen.blit(self.canvas.get_surface(), (self.config.CANVAS_X, self.config.CANVAS_Y))
        pygame.draw.rect(self.screen, self.config.BLACK, canvas_rect, 3)
        
        # Draw UI
        self.draw_ui()
        
        # Draw cursor
        self.draw_cursor()
        
        # Draw feedback
        if self.feedback_timer > 0:
            self.draw_feedback()
    
    def draw_ui(self):
        """Draw UI elements"""
        # Title
        title = self.title_font.render("🎨 Joypad Painter", True, self.config.BLACK)
        self.screen.blit(title, (20, 20))
        
        # Current tool and color
        y_offset = 20
        
        # Tool info
        tool_text = f"Tool: {self.current_tool.capitalize()}"
        tool_surf = self.font.render(tool_text, True, self.config.BLACK)
        self.screen.blit(tool_surf, (self.config.CANVAS_X + self.config.CANVAS_WIDTH + 30, y_offset))
        y_offset += 35
        
        # Color swatch
        if self.current_tool != self.config.TOOL_ERASER:
            color_name = self.config.PALETTE_COLORS[self.current_color_index][0]
            color_surf = self.font.render(f"Color: {color_name}", True, self.config.BLACK)
            self.screen.blit(color_surf, (self.config.CANVAS_X + self.config.CANVAS_WIDTH + 30, y_offset))
            y_offset += 30
            
            # Color swatch box
            swatch_rect = pygame.Rect(self.config.CANVAS_X + self.config.CANVAS_WIDTH + 30, y_offset, 50, 50)
            pygame.draw.rect(self.screen, self.current_color, swatch_rect)
            pygame.draw.rect(self.screen, self.config.BLACK, swatch_rect, 2)
            y_offset += 65
        
        # Brush size
        size_text = f"Size: {self.brush_size}"
        size_surf = self.font.render(size_text, True, self.config.BLACK)
        self.screen.blit(size_surf, (self.config.CANVAS_X + self.config.CANVAS_WIDTH + 30, y_offset))
        y_offset += 35
        
        # Controls hint
        if self.show_controls:
            controls = [
                "Controls:",
                "Left Stick = Move",
                "Right Stick = Size",
                "A/X/Y = Color",
                "B = Eraser",
                "D-Pad = Stamps",
                "RT = Draw",
                "Back = Undo",
                "Start = Menu"
            ]
            
            y_offset += 20
            for control in controls:
                surf = self.small_font.render(control, True, self.config.DARK_GRAY)
                self.screen.blit(surf, (self.config.CANVAS_X + self.config.CANVAS_WIDTH + 30, y_offset))
                y_offset += 22
    
    def draw_cursor(self):
        """Draw cursor"""
        cursor_pos = self.input_manager.get_cursor_pos()
        
        # Draw brush preview
        if self.current_tool == self.config.TOOL_ERASER:
            # White circle with black outline for eraser
            pygame.draw.circle(self.screen, self.config.WHITE, cursor_pos, self.brush_size)
            pygame.draw.circle(self.screen, self.config.BLACK, cursor_pos, self.brush_size, 2)
        else:
            # Colored circle for brush
            pygame.draw.circle(self.screen, self.current_color, cursor_pos, self.brush_size)
            pygame.draw.circle(self.screen, self.config.BLACK, cursor_pos, self.brush_size, 1)
        
        # Crosshair
        pygame.draw.line(self.screen, self.config.BLACK, 
                        (cursor_pos[0] - 15, cursor_pos[1]), 
                        (cursor_pos[0] + 15, cursor_pos[1]), 1)
        pygame.draw.line(self.screen, self.config.BLACK, 
                        (cursor_pos[0], cursor_pos[1] - 15), 
                        (cursor_pos[0], cursor_pos[1] + 15), 1)
    
    def draw_feedback(self):
        """Draw feedback message"""
        feedback_surf = self.title_font.render(self.feedback_text, True, self.config.BLUE)
        feedback_rect = feedback_surf.get_rect(center=(self.config.SCREEN_WIDTH // 2, 50))
        
        # Background
        bg_rect = feedback_rect.inflate(40, 20)
        pygame.draw.rect(self.screen, self.config.WHITE, bg_rect, border_radius=10)
        pygame.draw.rect(self.screen, self.config.BLUE, bg_rect, 3, border_radius=10)
        
        self.screen.blit(feedback_surf, feedback_rect)
