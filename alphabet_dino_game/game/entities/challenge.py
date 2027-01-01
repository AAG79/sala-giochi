"""
Letter Challenge - Letters and words falling from the sky
"""

import pygame
import random

class LetterChallenge:
    """Represents a falling letter or word challenge"""
    
    def __init__(self, letter, word, x, y, speed, config, challenge_type='letter'):
        self.letter = letter
        self.word = word
        self.x = x
        self.y = y
        self.speed = speed
        self.config = config
        self.challenge_type = challenge_type  # 'letter' or 'word'
        self.active = True
        self.collected = False
        
        # Visual properties
        self.font_size = 60 if challenge_type == 'letter' else 40
        self.font = pygame.font.Font(None, self.font_size)
        self.color = self.get_random_color()
        self.width = 80 if challenge_type == 'letter' else 150
        self.height = 80 if challenge_type == 'letter' else 60
        
        # Animation
        self.bounce = 0
        self.bounce_direction = 1
    
    def get_random_color(self):
        """Get a random bright color"""
        colors = [
            self.config.RED,
            self.config.ORANGE,
            self.config.YELLOW,
            self.config.GREEN,
            self.config.BLUE,
            self.config.PURPLE
        ]
        return random.choice(colors)
    
    def update(self):
        """Update challenge position"""
        self.y += self.speed
        
        # Bounce animation
        self.bounce += 0.3 * self.bounce_direction
        if abs(self.bounce) > 5:
            self.bounce_direction *= -1
        
        # Deactivate if off screen
        if self.y > self.config.SCREEN_HEIGHT:
            self.active = False
    
    def draw(self, screen):
        """Draw the challenge"""
        if not self.active:
            return
        
        # Draw background bubble
        bubble_rect = pygame.Rect(
            self.x - self.width // 2,
            self.y + self.bounce,
            self.width,
            self.height
        )
        
        # Shadow
        shadow_rect = bubble_rect.copy()
        shadow_rect.y += 5
        pygame.draw.ellipse(screen, (100, 100, 100, 128), shadow_rect)
        
        # Bubble
        pygame.draw.ellipse(screen, self.config.WHITE, bubble_rect)
        pygame.draw.ellipse(screen, self.color, bubble_rect, 5)
        
        # Draw text
        if self.challenge_type == 'letter':
            text = self.font.render(self.letter, True, self.color)
        else:
            text = self.font.render(self.word, True, self.color)
        
        text_rect = text.get_rect(center=bubble_rect.center)
        screen.blit(text, text_rect)
    
    def get_rect(self):
        """Get collision rectangle"""
        return pygame.Rect(
            self.x - self.width // 2,
            self.y,
            self.width,
            self.height
        )
    
    def check_collision(self, dino_rect):
        """Check if colliding with dinosaur"""
        return self.get_rect().colliderect(dino_rect)


class ChallengeManager:
    """Manages letter and word challenges"""
    
    def __init__(self, config):
        self.config = config
        self.challenges = []
        self.spawn_timer = 0
        self.spawn_rate = 60  # Frames between spawns
        self.current_difficulty = 'easy'
        self.target_letter = None
        self.challenge_mode = 'letter'  # 'letter' or 'word'
        self.level = 1
    
    def set_difficulty(self, difficulty):
        """Set game difficulty"""
        if difficulty in self.config.DIFFICULTY_LEVELS:
            self.current_difficulty = difficulty
            settings = self.config.DIFFICULTY_LEVELS[difficulty]
            self.spawn_rate = settings['spawn_rate']
    
    def set_target_letter(self, letter):
        """Set the current target letter"""
        self.target_letter = letter
    
    def update(self):
        """Update all challenges"""
        # Update existing challenges
        for challenge in self.challenges:
            challenge.update()
        
        # Remove inactive challenges
        self.challenges = [c for c in self.challenges if c.active]
        
        # Spawn new challenges
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_rate:
            self.spawn_timer = 0
            self.spawn_challenge()
    
    def spawn_challenge(self):
        """Spawn a new challenge"""
        # Decide challenge type
        if self.challenge_mode == 'word' or (self.level > 3 and random.random() < 0.3):
            challenge_type = 'word'
        else:
            challenge_type = 'letter'
        
        # Choose letter
        if self.target_letter and random.random() < 0.7:
            # 70% chance to spawn target letter
            letter = self.target_letter
        else:
            # 30% chance for random letter
            letter = random.choice(self.config.ALPHABET)
        
        # Get word for this letter
        word = random.choice(self.config.WORDS_BY_LETTER[letter])
        
        # Random position
        x = random.randint(100, self.config.SCREEN_WIDTH - 100)
        y = -50
        
        # Speed based on difficulty
        base_speed = self.config.DIFFICULTY_LEVELS[self.current_difficulty]['speed']
        speed = base_speed + random.uniform(-0.5, 0.5)
        
        # Create challenge
        challenge = LetterChallenge(letter, word, x, y, speed, self.config, challenge_type)
        self.challenges.append(challenge)
    
    def draw(self, screen):
        """Draw all challenges"""
        for challenge in self.challenges:
            challenge.draw(screen)
    
    def check_collisions(self, dino_rect, input_letter=None):
        """Check collisions with dinosaur and return collected challenges"""
        collected = []
        
        for challenge in self.challenges:
            if challenge.active and not challenge.collected:
                if challenge.check_collision(dino_rect):
                    # Check if player pressed the correct key
                    if input_letter:
                        if challenge.challenge_type == 'letter' and input_letter == challenge.letter:
                            challenge.collected = True
                            challenge.active = False
                            collected.append(challenge)
                        elif challenge.challenge_type == 'word' and input_letter == challenge.letter:
                            challenge.collected = True
                            challenge.active = False
                            collected.append(challenge)
        
        return collected
    
    def clear_all(self):
        """Clear all challenges"""
        self.challenges.clear()
