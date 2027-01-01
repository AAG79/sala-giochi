"""Attract mode state - automated demo gameplay."""

import pygame
import random
import math
from game.states.game_state import GameState
from game.entities.tractor import Tractor
from game.entities.hay_bale import HayBale
from game.entities.obstacle import Obstacle
from game.entities.barn import Barn
from utils.config import *


class AttractState(GameState):
    """Attract mode with automated demo gameplay."""
    
    def __init__(self, game_manager):
        """Initialize the attract state.
        
        Args:
            game_manager: Reference to the game manager
        """
        super().__init__(game_manager)
        self.font_large = pygame.font.Font(None, 64)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 28)
        
        # Demo game objects
        self.demo_tractor = None
        self.demo_hay = None
        self.demo_obstacles = []
        self.demo_barn = None
        
        # Animation state
        self.demo_time = 0
        self.demo_phase = 0  # 0: moving to hay, 1: carrying to barn, 2: delivered
        self.phase_start_time = 0
        
        # Flashing text animation
        self.flash_time = 0
        self.show_press_start = True
        
    def enter(self):
        """Called when entering this state."""
        self.setup_demo()
        
    def setup_demo(self):
        """Setup demo entities."""
        # Create demo barn
        self.demo_barn = Barn(SCREEN_WIDTH - 150, 100)
        
        # Create demo tractor
        self.demo_tractor = Tractor(150, SCREEN_HEIGHT // 2)
        
        # Create some obstacles
        self.demo_obstacles = [
            Obstacle(400, 200, 60),
            Obstacle(600, 400, 50),
            Obstacle(350, 500, 70),
            Obstacle(900, 300, 55),
        ]
        
        # Create hay bale
        self.demo_hay = HayBale(500, 350)
        
        self.demo_time = 0
        self.demo_phase = 0
        self.phase_start_time = 0
        
    def handle_event(self, event):
        """Handle pygame events.
        
        Args:
            event (pygame.Event): Event to handle
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                self.game_manager.change_state('menu')
            elif event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                self.game_manager.running = False
        
        # Joypad support - any button goes to menu
        if event.type == pygame.JOYBUTTONDOWN:
            self.game_manager.change_state('menu')
    
    def update(self, dt):
        """Update the attract mode.
        
        Args:
            dt (float): Delta time in seconds
        """
        self.demo_time += dt
        self.flash_time += dt
        
        # Toggle "PRESS START" text
        if self.flash_time > 0.5:
            self.show_press_start = not self.show_press_start
            self.flash_time = 0
        
        # Auto-advance through demo phases
        phase_time = self.demo_time - self.phase_start_time
        
        if self.demo_phase == 0:
            # Move towards hay bale
            self._move_towards(self.demo_tractor, self.demo_hay.x, self.demo_hay.y, dt)
            
            # Check if reached hay
            dx = self.demo_tractor.x - self.demo_hay.x
            dy = self.demo_tractor.y - self.demo_hay.y
            dist = (dx**2 + dy**2) ** 0.5
            
            if dist < 50:
                self.demo_tractor.pickup_hay(self.demo_hay)
                self.demo_phase = 1
                self.phase_start_time = self.demo_time
                
        elif self.demo_phase == 1:
            # Carry hay to barn
            self._move_towards(self.demo_tractor, self.demo_barn.x, self.demo_barn.y, dt)
            
            # Check if reached barn
            dx = self.demo_tractor.x - self.demo_barn.x
            dy = self.demo_tractor.y - self.demo_barn.y
            dist = (dx**2 + dy**2) ** 0.5
            
            if dist < 80:
                self.demo_tractor.release_hay()
                self.demo_phase = 2
                self.phase_start_time = self.demo_time
                
        elif self.demo_phase == 2:
            # Wait a moment then restart demo
            if phase_time > 2.0:
                self.setup_demo()
        
        # Update tractor
        self.demo_tractor.update(0, 0, dt)
        
    def _move_towards(self, tractor, target_x, target_y, dt):
        """Move tractor towards a target position.
        
        Args:
            tractor (Tractor): Tractor to move
            target_x (float): Target x position
            target_y (float): Target y position
            dt (float): Delta time
        """
        dx = target_x - tractor.x
        dy = target_y - tractor.y
        dist = (dx**2 + dy**2) ** 0.5
        
        if dist > 5:
            # Normalize and scale by speed
            move_x = (dx / dist) * tractor.speed
            move_y = (dy / dist) * tractor.speed
            
            # Update tractor with normalized movement
            horizontal = move_x / tractor.speed
            vertical = move_y / tractor.speed
            tractor.update(horizontal, vertical, dt)
    
    def draw(self):
        """Draw the attract screen."""
        # Draw grass background
        self.screen.fill((100, 200, 100))
        
        # Draw demo gameplay
        self.demo_barn.draw(self.screen)
        
        for obstacle in self.demo_obstacles:
            obstacle.draw(self.screen)
        
        if not self.demo_hay.is_carried:
            self.demo_hay.draw(self.screen)
        
        self.demo_tractor.draw(self.screen)
        
        # Draw semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        self.screen.blit(overlay, (0, 0))
        
        # Draw title
        title = self.font_large.render("TRACTOR SIM", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 80))
        shadow = self.font_large.render("TRACTOR SIM", True, BLACK)
        shadow_rect = shadow.get_rect(center=(SCREEN_WIDTH // 2 + 3, 83))
        self.screen.blit(shadow, shadow_rect)
        self.screen.blit(title, title_rect)
        
        # Draw feature highlights
        features = [
            "🚜 Farm Simulation Gameplay",
            "🌾 Collect Hay Bales",
            "🏠 Deliver to Barn",
            "🗿 Avoid Obstacles",
            "🎮 Full Analog Joypad Support",
            "👥 2-Player Simultaneous Action!"
        ]
        
        y = 180
        for feature in features:
            text = self.font_small.render(feature, True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y))
            self.screen.blit(text, text_rect)
            y += 40
        
        # Draw instructions
        y = SCREEN_HEIGHT - 120
        
        controls = [
            "Analog Stick / Arrows = Move  •  Button 0 = Grab  •  Button 1 = Horn"
        ]
        
        for line in controls:
            text = self.font_small.render(line, True, (200, 200, 200))
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y))
            self.screen.blit(text, text_rect)
            y += 35
        
        # Flashing "PRESS START"
        if self.show_press_start:
            press_start = self.font_medium.render("PRESS ANY BUTTON TO START", True, YELLOW)
            press_rect = press_start.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
            self.screen.blit(press_start, press_rect)
