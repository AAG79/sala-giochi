"""Play state - main gameplay state."""

import pygame
import random
from game.states.game_state import GameState
from game.entities.tractor import Tractor
from game.entities.hay_bale import HayBale
from game.entities.obstacle import Obstacle
from game.entities.barn import Barn
from utils.config import *


class PlayState(GameState):
    """Main gameplay state."""
    
    def __init__(self, game_manager, num_players=1):
        """Initialize the play state.
        
        Args:
            game_manager: Reference to the game manager
            num_players (int): Number of players (1 or 2)
        """
        super().__init__(game_manager)
        self.input_manager = game_manager.input_manager
        self.sound_manager = game_manager.sound_manager
        self.num_players = num_players
        
        self.font = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)
        
        # Game objects
        self.tractors = []  # List of tractors (1 or 2)
        self.hay_bales = []
        self.obstacles = []
        self.barn = None
        
        # Game state
        self.score = 0
        self.deliveries = 0
        self.crashes = 0
        
        self.grab_button_held = False
        self.horn_last_played = 0  # Cooldown for horn
        self.horn_cooldown = 500  # milliseconds
        
        # Cooldown timers for new sounds
        self.last_sound_time = {}
        self.sound_cooldown = 300  # milliseconds for most sounds
        
    def enter(self):
        """Called when entering this state."""
        self.reset_game()
        # Start tractor engine sound
        self.sound_manager.start_tractor_engine()
    
    def reset_game(self):
        """Reset the game to initial state."""
        # Create tractors based on number of players
        self.tractors = []
        if self.num_players == 1:
            self.tractors.append(Tractor(PLAYER1_START_X, PLAYER1_START_Y, player_id=1, color=PLAYER1_COLOR))
        else:  # 2 players
            self.tractors.append(Tractor(PLAYER1_START_X, PLAYER1_START_Y, player_id=1, color=PLAYER1_COLOR))
            self.tractors.append(Tractor(PLAYER2_START_X, PLAYER2_START_Y, player_id=2, color=PLAYER2_COLOR))
        
        # Create barn at top-right
        barn_x = SCREEN_WIDTH - 150
        barn_y = 100
        self.barn = Barn(barn_x, barn_y)
        
        # Generate obstacles
        self.obstacles = []
        self.generate_obstacles()
        
        # Create initial hay bale
        self.hay_bales = []
        self.spawn_hay_bale()
        
        # Reset scores
        if self.num_players == 1:
            self.score = 0
            self.deliveries = 0
            self.crashes = 0
        else:
            self.p1_score = 0
            self.p1_deliveries = 0
            self.p1_crashes = 0
            self.p2_score = 0
            self.p2_deliveries = 0
            self.p2_crashes = 0
        
    def generate_obstacles(self):
        """Generate random obstacles avoiding tractor and barn."""
        attempts = 0
        max_attempts = 100
        
        # Define fallback hay position to keep clear
        fallback_x = 200
        fallback_y = SCREEN_HEIGHT - 150
        
        while len(self.obstacles) < NUM_OBSTACLES and attempts < max_attempts:
            x = random.randint(100, SCREEN_WIDTH - 100)
            y = random.randint(100, SCREEN_HEIGHT - 100)
            size = random.randint(OBSTACLE_MIN_SIZE, OBSTACLE_MAX_SIZE)
            
            # Check if position is valid (not too close to tractor or barn)
            valid = True
            
            # Check distance from tractor
            for tractor in self.tractors:
                if ((x - tractor.x) ** 2 + (y - tractor.y) ** 2) ** 0.5 < 150:
                    valid = False
                    break
            
            # Check distance from barn
            if ((x - self.barn.x) ** 2 + (y - self.barn.y) ** 2) ** 0.5 < 150:
                valid = False
                
            # Check distance from fallback hay position
            if ((x - fallback_x) ** 2 + (y - fallback_y) ** 2) ** 0.5 < 200:
                valid = False
            
            # Check overlap with other obstacles
            for obs in self.obstacles:
                if ((x - obs.x) ** 2 + (y - obs.y) ** 2) ** 0.5 < (size + obs.size):
                    valid = False
                    break
            
            if valid:
                self.obstacles.append(Obstacle(x, y, size))
            
            attempts += 1
    
    def spawn_hay_bale(self):
        """Spawn a new hay bale at a random valid position, safely away from obstacles."""
        attempts = 0
        max_attempts = 100
        
        # Minimum safe distance from obstacles (obstacle size + tractor size + buffer)
        SAFE_DISTANCE = 160  # Increased to ensure easy pickup without hitting obstacles
        
        while attempts < max_attempts:
            x = random.randint(HAY_SIZE + 50, SCREEN_WIDTH - HAY_SIZE - 50)
            y = random.randint(HAY_SIZE + 50, SCREEN_HEIGHT - HAY_SIZE - 50)
            
            # Check if position is valid
            valid = True
            
            # Check distance from barn (give more space)
            if ((x - self.barn.x) ** 2 + (y - self.barn.y) ** 2) ** 0.5 < 150:
                valid = False
            
            # Check distance from tractor (don't spawn on player)
            for tractor in self.tractors:
                if ((x - tractor.x) ** 2 + (y - tractor.y) ** 2) ** 0.5 < 150:
                    valid = False
                    break
            
            # Check safe distance from obstacles - must be far enough for safe pickup
            for obs in self.obstacles:
                distance = ((x - obs.x) ** 2 + (y - obs.y) ** 2) ** 0.5
                min_safe_distance = obs.size + SAFE_DISTANCE
                if distance < min_safe_distance:
                    valid = False
                    break
            
            if valid:
                self.hay_bales.append(HayBale(x, y))
                return
            
            attempts += 1
        
        # Fallback position - safe open area in bottom left (protected in generate_obstacles)
        self.hay_bales.append(HayBale(200, SCREEN_HEIGHT - 150))
    
    def handle_event(self, event):
        """Handle pygame events.
        
        Args:
            event (pygame.Event): Event to handle
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.sound_manager.stop_tractor_engine()
                self.game_manager.change_state('menu')
            elif event.key == pygame.K_r:
                self.sound_manager.stop_tractor_engine()
                self.reset_game()
                self.sound_manager.start_tractor_engine()
    
    def update(self, dt):
        """Update the play state.
        
        Args:
            dt (float): Delta time in seconds
        """
        # Update each tractor
        for i, tractor in enumerate(self.tractors):
            player_num = i + 1
            
            # Get input for this player's joypad
            if self.num_players == 1:
                horizontal, vertical = self.input_manager.get_movement()
                horn_pressed = self.input_manager.get_horn_pressed()
            else:
                horizontal, vertical = self.input_manager.get_movement(joypad_id=i)
                horn_pressed = self.input_manager.get_horn_pressed(joypad_id=i)
            
            # Update tractor
            tractor.update(horizontal, vertical, dt)
            
            # Update tractor engine sound based on movement (only for player 1 to avoid double sound)
            if i == 0:
                is_moving = abs(horizontal) > 0.1 or abs(vertical) > 0.1
                speed_factor = abs(vertical) if abs(vertical) > abs(horizontal) else abs(horizontal)
                self.sound_manager.update_tractor_engine(is_moving, speed_factor)
            
            # Check for horn button
            current_time = pygame.time.get_ticks()
            if horn_pressed:
                if current_time - self.horn_last_played > self.horn_cooldown:
                    self.sound_manager.play_sound('horn')
                    self.horn_last_played = current_time
            
            # Check for other button sounds (buttons 2-7)
            button_sounds = [
                (2, 'lights', pygame.K_l),      # Button 2 or L key
                (3, 'reverse_beep', pygame.K_b), # Button 3 or B key
                (4, 'turbo', pygame.K_t),        # Button 4 or T key
                (5, 'bell', pygame.K_n),         # Button 5 or N key
                (6, 'radio', pygame.K_i),        # Button 6 or I key
                (7, 'wiper', pygame.K_p),        # Button 7 or P key
            ]
            
            for button_id, sound_name, keyboard_key in button_sounds:
                button_pressed = self.input_manager.get_button_pressed(button_id, joypad_id=i)
                
                # Keyboard fallback for player 1
                if i == 0:
                    keys = pygame.key.get_pressed()
                    button_pressed = button_pressed or keys[keyboard_key]
                
                if button_pressed:
                    sound_key = f'{sound_name}_{i}'
                    last_time = self.last_sound_time.get(sound_key, 0)
                    if current_time - last_time > self.sound_cooldown:
                        # Use different sounds for player 2
                        actual_sound = sound_name + '2' if player_num == 2 else sound_name
                        self.sound_manager.play_sound(actual_sound)
                        self.last_sound_time[sound_key] = current_time
            
            # Check for hay pickup (automatic on contact)
            if not tractor.carrying_hay and not tractor.is_crashed:
                for hay in self.hay_bales:
                    if not hay.is_carried:
                        # Check distance to front of tractor
                        front_x, front_y = tractor.get_front_position()
                        dist = ((hay.x - front_x) ** 2 + (hay.y - front_y) ** 2) ** 0.5
                        
                        if dist < HAY_SIZE:
                            tractor.pickup_hay(hay)
                            self.sound_manager.play_sound("pickup")
                            break
            
            # Check for delivery
            if tractor.carrying_hay:
                if tractor.rect.colliderect(self.barn.rect):
                    # Deliver the hay
                    delivered_hay = tractor.release_hay()
                    if delivered_hay:
                        self.hay_bales.remove(delivered_hay)
                        if self.num_players == 1:
                            self.score += SCORE_DELIVERY
                            self.deliveries += 1
                        else:
                            if player_num == 1:
                                self.p1_score += SCORE_DELIVERY
                                self.p1_deliveries += 1
                            else:
                                self.p2_score += SCORE_DELIVERY
                                self.p2_deliveries += 1
                        self.sound_manager.play_sound("delivery")
                        
                        # Spawn new hay bale
                        self.spawn_hay_bale()
            
            # Check for obstacle collisions
            if not tractor.is_crashed:
                for obs in self.obstacles:
                    if tractor.rect.colliderect(obs.rect):
                        tractor.crash()
                        
                        # Trigger vibration on the player's joypad
                        self.input_manager.rumble(joypad_id=i, low_frequency=0.7, high_frequency=0.9, duration=400)
                        
                        if self.num_players == 1:
                            self.score = max(0, self.score - SCORE_CRASH_PENALTY)
                            self.crashes += 1
                        else:
                            if player_num == 1:
                                self.p1_score = max(0, self.p1_score - SCORE_CRASH_PENALTY)
                                self.p1_crashes += 1
                            else:
                                self.p2_score = max(0, self.p2_score - SCORE_CRASH_PENALTY)
                                self.p2_crashes += 1
                        self.sound_manager.play_sound("crash")
                        
                        # Drop hay if carrying
                        if tractor.carrying_hay:
                            tractor.release_hay()
                        break
            
            # Restart engine and respawn tractor after crash recovery
            if tractor.update_crash():
                # Respawn near barn (safe area)
                respawn_x = self.barn.x - 100
                respawn_y = self.barn.y + 80 + (player_num - 1) * 60
                tractor.respawn(respawn_x, respawn_y)
                if i == 0:
                    self.sound_manager.start_tractor_engine()
    
    def draw(self):
        """Draw the play state."""
        # Draw grass background
        self.screen.fill((120, 180, 80))
        
        # Draw dirt paths (optional)
        pygame.draw.rect(self.screen, (139, 90, 43), 
                        (0, SCREEN_HEIGHT // 2 - 30, SCREEN_WIDTH, 60))
        
        # Draw barn
        self.barn.draw(self.screen)
        
        # Draw obstacles
        for obs in self.obstacles:
            obs.draw(self.screen)
        
        # Draw hay bales
        for hay in self.hay_bales:
            hay.draw(self.screen)
        
        # Draw tractors
        for tractor in self.tractors:
            tractor.draw(self.screen)
        
        # Draw HUD
        self.draw_hud()
    
    def draw_hud(self):
        """Draw the heads-up display."""
        if self.num_players == 1:
            # Single player HUD
            score_text = self.font.render(f"Score: {self.score}", True, WHITE)
            score_rect = score_text.get_rect(topleft=(10, 10))
            pygame.draw.rect(self.screen, BLACK, score_rect.inflate(10, 5))
            self.screen.blit(score_text, score_rect)
            
            delivery_text = self.font_small.render(f"Deliveries: {self.deliveries}", True, WHITE)
            delivery_rect = delivery_text.get_rect(topleft=(10, 50))
            pygame.draw.rect(self.screen, BLACK, delivery_rect.inflate(10, 5))
            self.screen.blit(delivery_text, delivery_rect)
            
            crash_text = self.font_small.render(f"Crashes: {self.crashes}", True, WHITE)
            crash_rect = crash_text.get_rect(topleft=(10, 80))
            pygame.draw.rect(self.screen, BLACK, crash_rect.inflate(10, 5))
            self.screen.blit(crash_text, crash_rect)
            
            if self.tractors[0].carrying_hay:
                status_text = self.font_small.render("Carrying HAY - Deliver to BARN!", True, YELLOW)
            else:
                status_text = self.font_small.render("Find and collect HAY", True, WHITE)
            
            status_rect = status_text.get_rect(topleft=(10, SCREEN_HEIGHT - 40))
            pygame.draw.rect(self.screen, BLACK, status_rect.inflate(10, 5))
            self.screen.blit(status_text, status_rect)
        else:
            # 2-Player HUD - split display
            # Player 1 (left side)
            p1_text = self.font.render("P1", True, PLAYER1_COLOR)
            p1_rect = p1_text.get_rect(topleft=(10, 10))
            pygame.draw.rect(self.screen, BLACK, p1_rect.inflate(10, 5))
            self.screen.blit(p1_text, p1_rect)
            
            p1_score = self.font_small.render(f"Score: {self.p1_score}", True, WHITE)
            p1_score_rect = p1_score.get_rect(topleft=(10, 50))
            pygame.draw.rect(self.screen, BLACK, p1_score_rect.inflate(10, 5))
            self.screen.blit(p1_score, p1_score_rect)
            
            p1_del = self.font_small.render(f"Delivered: {self.p1_deliveries}", True, WHITE)
            p1_del_rect = p1_del.get_rect(topleft=(10, 80))
            pygame.draw.rect(self.screen, BLACK, p1_del_rect.inflate(10, 5))
            self.screen.blit(p1_del, p1_del_rect)
            
            # Player 2 (right side)
            p2_text = self.font.render("P2", True, PLAYER2_COLOR)
            p2_rect = p2_text.get_rect(topright=(SCREEN_WIDTH - 10, 10))
            pygame.draw.rect(self.screen, BLACK, p2_rect.inflate(10, 5))
            self.screen.blit(p2_text, p2_rect)
            
            p2_score = self.font_small.render(f"Score: {self.p2_score}", True, WHITE)
            p2_score_rect = p2_score.get_rect(topright=(SCREEN_WIDTH - 10, 50))
            pygame.draw.rect(self.screen, BLACK, p2_score_rect.inflate(10, 5))
            self.screen.blit(p2_score, p2_score_rect)
            
            p2_del = self.font_small.render(f"Delivered: {self.p2_deliveries}", True, WHITE)
            p2_del_rect = p2_del.get_rect(topright=(SCREEN_WIDTH - 10, 80))
            pygame.draw.rect(self.screen, BLACK, p2_del_rect.inflate(10, 5))
            self.screen.blit(p2_del, p2_del_rect)
        
        # Controls hint
        hint_text = self.font_small.render("ESC: Menu | R: Restart", True, WHITE)
        hint_rect = hint_text.get_rect(topright=(SCREEN_WIDTH - 10, 10))
        pygame.draw.rect(self.screen, BLACK, hint_rect.inflate(10, 5))
        self.screen.blit(hint_text, hint_rect)
