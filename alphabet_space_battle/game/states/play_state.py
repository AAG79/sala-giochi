"""
Play State - Main gameplay
"""

import pygame
import random
from game.states.game_state import GameState
from game.entities.player import Player, Bullet, EnemyBullet
from game.entities.enemy import EnemyFormation

class PlayState(GameState):
    """Main gameplay state"""
    
    def __init__(self, game_manager):
        super().__init__(game_manager)
        self.player = None
        self.bullets = []
        self.enemy_bullets = []
        self.enemies = None
        self.paused = False
        self.font = None
        self.big_font = None
        self.star_positions = []
        self.particles = []
        self.level_start_timer = 0
        self.game_over_timer = 0
        self.sound_manager = game_manager.sound_manager
        self.input_manager = game_manager.input_manager
    
    def enter(self):
        """Initialize gameplay"""
        # Fonts
        self.font = pygame.font.Font(None, 32)
        self.big_font = pygame.font.Font(None, 60)
        
        # Create player
        player_x = self.config.SCREEN_WIDTH // 2 - self.config.PLAYER_WIDTH // 2
        player_y = self.config.SCREEN_HEIGHT - 80
        self.player = Player(player_x, player_y, self.config)
        
        # Create enemies
        self.enemies = EnemyFormation(self.config, self.game_manager.level)
        
        # Reset bullets
        self.bullets = []
        self.enemy_bullets = []
        
        # Create starfield
        self.star_positions = [(random.randint(0, self.config.SCREEN_WIDTH),
                               random.randint(0, self.config.SCREEN_HEIGHT))
                              for _ in range(150)]
        
        self.paused = False
        self.particles = []
        self.level_start_timer = 90  # Show "LEVEL X" for 1.5 seconds
        self.game_over_timer = 0
    
    def update(self, events):
        """Update gameplay"""
        # Handle pause
        if self.input_manager.is_pause_pressed(events):
            self.paused = not self.paused
        
        if self.paused:
            return
        
        # Level start countdown
        if self.level_start_timer > 0:
            self.level_start_timer -= 1
            return
        
        # Game over timer
        if self.game_over_timer > 0:
            self.game_over_timer -= 1
            if self.game_over_timer == 0:
                self.game_manager.change_state('game_over')
            return
        
        # Handle shooting
        if self.input_manager.is_shoot_pressed(events):
            self.shoot()
        
        # Get movement from input manager
        move_direction = self.input_manager.get_move_direction()
        if move_direction < 0:
            self.player.move_left()
        elif move_direction > 0:
            self.player.move_right()
        
        # Update player
        self.player.update()
        
        # Update bullets
        for bullet in self.bullets[:]:
            bullet.update()
            if not bullet.active:
                self.bullets.remove(bullet)
        
        # Update enemy bullets
        for bullet in self.enemy_bullets[:]:
            bullet.update()
            if not bullet.active:
                self.enemy_bullets.remove(bullet)
        
        # Update enemies
        self.enemies.update()
        
        # Enemy shooting
        if random.random() < self.config.ENEMY_SHOOT_CHANCE:
            shooter = self.enemies.get_random_shooter()
            if shooter:
                pos = shooter.get_bullet_spawn_position()
                self.enemy_bullets.append(EnemyBullet(pos[0], pos[1], self.config))
                self.sound_manager.play_enemy_shoot()
        
        # Check collisions
        self.check_collisions()
        
        # Update particles
        for particle in self.particles[:]:
            particle.update()
            if not particle.alive:
                self.particles.remove(particle)
        
        # Check win condition
        if self.enemies.all_destroyed():
            self.game_manager.next_level()
            self.game_manager.change_state('victory')
        
        # Check lose condition
        if self.enemies.check_reached_bottom():
            self.trigger_game_over()
    
    def shoot(self):
        """Player shoots"""
        if len(self.bullets) < self.config.MAX_BULLETS:
            pos = self.player.get_gun_position()
            self.bullets.append(Bullet(pos[0], pos[1], self.config))
            self.sound_manager.play_shoot()
    
    def check_collisions(self):
        """Check all collisions"""
        # Player bullets vs enemies
        for bullet in self.bullets[:]:
            if not bullet.active:
                continue
            
            bullet_rect = bullet.get_rect()
            
            for enemy in self.enemies.enemies:
                if not enemy.alive:
                    continue
                
                if bullet_rect.colliderect(enemy.get_rect()):
                    # Hit!
                    bullet.active = False
                    enemy.alive = False
                    self.game_manager.add_score(self.config.POINTS_PER_ENEMY)
                    self.create_explosion(enemy.x + enemy.width // 2, 
                                        enemy.y + enemy.height // 2,
                                        enemy.color)
                    self.sound_manager.play_explosion()
                    break
        
        # Enemy bullets vs player
        if not self.player.is_invincible():
            player_rect = self.player.get_rect()
            
            for bullet in self.enemy_bullets[:]:
                if not bullet.active:
                    continue
                
                if bullet.get_rect().colliderect(player_rect):
                    bullet.active = False
                    self.hit_player()
                    break
    
    def hit_player(self):
        """Player got hit"""
        self.create_explosion(self.player.x + self.player.width // 2,
                            self.player.y + self.player.height // 2,
                            self.config.CYAN)
        self.sound_manager.play_hit()
        
        game_over = self.game_manager.lose_life()
        
        if game_over:
            self.trigger_game_over()
        else:
            self.player.make_invincible()
    
    def trigger_game_over(self):
        """Start game over sequence"""
        self.game_over_timer = 90  # 1.5 seconds
        self.player.alive = False
        self.sound_manager.play_game_over()
    
    def create_explosion(self, x, y, color):
        """Create explosion particles"""
        for _ in range(15):
            self.particles.append(Particle(x, y, color, self.config))
    
    def draw(self, screen):
        """Draw gameplay"""
        # Space background
        screen.fill(self.config.BLACK)
        
        # Draw animated stars
        for i, (star_x, star_y) in enumerate(self.star_positions):
            brightness = 150 + int(50 * ((i + pygame.time.get_ticks() // 100) % 10) / 10)
            color = (brightness, brightness, brightness)
            pygame.draw.circle(screen, color, (star_x, star_y), 1)
        
        # Draw particles
        for particle in self.particles:
            particle.draw(screen)
        
        # Draw enemies
        self.enemies.draw(screen)
        
        # Draw bullets
        for bullet in self.bullets:
            bullet.draw(screen)
        
        for bullet in self.enemy_bullets:
            bullet.draw(screen)
        
        # Draw player
        self.player.draw(screen)
        
        # Draw UI
        self.draw_ui(screen)
        
        # Draw level start message
        if self.level_start_timer > 0:
            text = self.big_font.render(f"LEVEL {self.game_manager.level}", True, self.config.YELLOW)
            text_rect = text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 
                                             self.config.SCREEN_HEIGHT // 2))
            
            # Shadow
            shadow = self.big_font.render(f"LEVEL {self.game_manager.level}", True, self.config.BLACK)
            shadow_rect = shadow.get_rect(center=(self.config.SCREEN_WIDTH // 2 + 3, 
                                                  self.config.SCREEN_HEIGHT // 2 + 3))
            screen.blit(shadow, shadow_rect)
            screen.blit(text, text_rect)
        
        # Draw game over message
        if self.game_over_timer > 0:
            text = self.big_font.render("GAME OVER!", True, self.config.RED)
            text_rect = text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 
                                             self.config.SCREEN_HEIGHT // 2))
            screen.blit(text, text_rect)
        
        # Draw pause overlay
        if self.paused:
            self.draw_pause(screen)
    
    def draw_ui(self, screen):
        """Draw UI elements"""
        # Score
        score_text = self.font.render(f"Score: {self.game_manager.score}", True, self.config.WHITE)
        screen.blit(score_text, (10, 10))
        
        # Level
        level_text = self.font.render(f"Level: {self.game_manager.level}", True, self.config.WHITE)
        screen.blit(level_text, (self.config.SCREEN_WIDTH - 150, 10))
        
        # Lives
        lives_text = self.font.render("Lives:", True, self.config.WHITE)
        screen.blit(lives_text, (10, 50))
        
        for i in range(self.game_manager.lives):
            x = 90 + i * 30
            y = 60
            # Draw mini spaceship
            points = [(x + 10, y), (x, y + 15), (x + 20, y + 15)]
            pygame.draw.polygon(screen, self.config.CYAN, points)
        
        # Enemy count
        alive_count = self.enemies.get_alive_count()
        enemy_text = self.font.render(f"Enemies: {alive_count}", True, self.config.WHITE)
        screen.blit(enemy_text, (self.config.SCREEN_WIDTH // 2 - 70, 10))
    
    def draw_pause(self, screen):
        """Draw pause overlay"""
        # Semi-transparent overlay
        overlay = pygame.Surface((self.config.SCREEN_WIDTH, self.config.SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(self.config.BLACK)
        screen.blit(overlay, (0, 0))
        
        # Pause text
        pause_text = self.big_font.render("PAUSED", True, self.config.YELLOW)
        pause_rect = pause_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 
                                                 self.config.SCREEN_HEIGHT // 2))
        screen.blit(pause_text, pause_rect)
        
        # Instructions
        inst_text = self.font.render("Press ESC to continue", True, self.config.WHITE)
        inst_rect = inst_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 
                                               self.config.SCREEN_HEIGHT // 2 + 50))
        screen.blit(inst_text, inst_rect)


class Particle:
    """Explosion particle"""
    
    def __init__(self, x, y, color, config):
        self.x = x
        self.y = y
        self.color = color
        self.config = config
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 3)
        self.life = 30
        self.alive = True
        self.size = random.randint(2, 4)
    
    def update(self):
        """Update particle"""
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        if self.life <= 0:
            self.alive = False
    
    def draw(self, screen):
        """Draw particle"""
        if self.alive:
            alpha = int(255 * (self.life / 30))
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)
