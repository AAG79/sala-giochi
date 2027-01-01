"""
Drawing Canvas - Main painting surface with layers and history
"""

import pygame
import os
from datetime import datetime

class Canvas:
    """Drawing canvas with layers and undo/redo"""
    
    def __init__(self, config):
        self.config = config
        self.width = config.CANVAS_WIDTH
        self.height = config.CANVAS_HEIGHT
        
        # Main drawing surface
        self.surface = pygame.Surface((self.width, self.height))
        self.surface.fill(config.WHITE)
        
        # Undo history
        self.history = []
        self.history_index = -1
        self.max_history = config.MAX_UNDO_HISTORY
        
        # Save initial state
        self.save_state()
        
        # Last draw position for line interpolation
        self.last_draw_pos = None
    
    def save_state(self):
        """Save current canvas state to history"""
        # Remove any states after current position
        self.history = self.history[:self.history_index + 1]
        
        # Save current state
        state = self.surface.copy()
        self.history.append(state)
        
        # Limit history size
        if len(self.history) > self.max_history:
            self.history.pop(0)
        else:
            self.history_index += 1
    
    def undo(self):
        """Undo last action"""
        if self.history_index > 0:
            self.history_index -= 1
            self.surface = self.history[self.history_index].copy()
            return True
        return False
    
    def redo(self):
        """Redo last undone action"""
        if self.history_index < len(self.history) - 1:
            self.history_index += 1
            self.surface = self.history[self.history_index].copy()
            return True
        return False
    
    def clear(self):
        """Clear canvas"""
        self.surface.fill(self.config.WHITE)
        self.save_state()
        self.last_draw_pos = None
    
    def draw_point(self, pos, color, size, tool_type='pencil'):
        """Draw a single point"""
        x, y = pos
        
        # Adjust position relative to canvas
        canvas_x = x - self.config.CANVAS_X
        canvas_y = y - self.config.CANVAS_Y
        
        # Check if within canvas bounds
        if not (0 <= canvas_x < self.width and 0 <= canvas_y < self.height):
            return
        
        if tool_type == 'eraser':
            # Draw white circle for eraser
            pygame.draw.circle(self.surface, self.config.WHITE, (canvas_x, canvas_y), size)
        else:
            # Draw colored circle for pencil
            pygame.draw.circle(self.surface, color, (canvas_x, canvas_y), size)
    
    def draw_line(self, start_pos, end_pos, color, size, tool_type='pencil'):
        """Draw a line with interpolation"""
        start_x = start_pos[0] - self.config.CANVAS_X
        start_y = start_pos[1] - self.config.CANVAS_Y
        end_x = end_pos[0] - self.config.CANVAS_X
        end_y = end_pos[1] - self.config.CANVAS_Y
        
        # Check if within canvas bounds
        if not (0 <= start_x < self.width and 0 <= start_y < self.height):
            return
        if not (0 <= end_x < self.width and 0 <= end_y < self.height):
            return
        
        draw_color = self.config.WHITE if tool_type == 'eraser' else color
        
        # Draw line
        pygame.draw.line(self.surface, draw_color, (start_x, start_y), (end_x, end_y), size * 2)
        
        # Draw circles at endpoints for smooth look
        pygame.draw.circle(self.surface, draw_color, (start_x, start_y), size)
        pygame.draw.circle(self.surface, draw_color, (end_x, end_y), size)
    
    def draw_stamp(self, pos, stamp_surface):
        """Draw a stamp at position"""
        x, y = pos
        canvas_x = x - self.config.CANVAS_X
        canvas_y = y - self.config.CANVAS_Y
        
        # Center the stamp
        stamp_rect = stamp_surface.get_rect(center=(canvas_x, canvas_y))
        
        # Check if within canvas bounds
        if stamp_rect.left < 0 or stamp_rect.right > self.width:
            return
        if stamp_rect.top < 0 or stamp_rect.bottom > self.height:
            return
        
        # Draw stamp
        self.surface.blit(stamp_surface, stamp_rect)
    
    def fill_area(self, pos, color):
        """Fill an area with color (flood fill)"""
        x, y = pos
        canvas_x = x - self.config.CANVAS_X
        canvas_y = y - self.config.CANVAS_Y
        
        # Check if within canvas bounds
        if not (0 <= canvas_x < self.width and 0 <= canvas_y < self.height):
            return
        
        # Get target color
        target_color = self.surface.get_at((canvas_x, canvas_y))[:3]
        
        # Don't fill if same color
        if target_color == color:
            return
        
        # Flood fill using scanline algorithm
        pixels_to_fill = [(canvas_x, canvas_y)]
        visited = set()
        
        while pixels_to_fill:
            px, py = pixels_to_fill.pop(0)
            
            if (px, py) in visited:
                continue
            
            if not (0 <= px < self.width and 0 <= py < self.height):
                continue
            
            current_color = self.surface.get_at((px, py))[:3]
            if current_color != target_color:
                continue
            
            # Fill this pixel
            self.surface.set_at((px, py), color)
            visited.add((px, py))
            
            # Add neighbors
            pixels_to_fill.extend([
                (px + 1, py), (px - 1, py),
                (px, py + 1), (px, py - 1)
            ])
            
            # Limit to prevent infinite loop
            if len(visited) > 100000:
                break
    
    def save_to_file(self, filename=None):
        """Save canvas to file"""
        if not os.path.exists(self.config.SAVE_DIRECTORY):
            os.makedirs(self.config.SAVE_DIRECTORY)
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"painting_{timestamp}.png"
        
        filepath = os.path.join(self.config.SAVE_DIRECTORY, filename)
        pygame.image.save(self.surface, filepath)
        return filepath
    
    def load_from_file(self, filepath):
        """Load canvas from file"""
        try:
            loaded_surface = pygame.image.load(filepath)
            # Scale if needed
            if loaded_surface.get_size() != (self.width, self.height):
                loaded_surface = pygame.transform.scale(loaded_surface, (self.width, self.height))
            self.surface = loaded_surface
            self.save_state()
            return True
        except:
            return False
    
    def get_surface(self):
        """Get the drawing surface"""
        return self.surface
    
    def reset_draw_position(self):
        """Reset last draw position"""
        self.last_draw_pos = None
    
    def set_last_draw_pos(self, pos):
        """Set last draw position"""
        self.last_draw_pos = pos
    
    def get_last_draw_pos(self):
        """Get last draw position"""
        return self.last_draw_pos
