"""
Game Manager - Handles game states and transitions
"""

import pygame
from game.states.menu_state import MenuState
from game.states.play_state import PlayState
from game.states.game_over_state import GameOverState
from game.states.help_state import HelpState

class GameManager:
    """Manages game states and transitions"""
    
    def __init__(self, screen, config):
        self.screen = screen
        self.config = config
        self.score = 0
        self.high_score = 0
        
        # Game states
        self.states = {
            'menu': MenuState(self),
            'play': PlayState(self),
            'game_over': GameOverState(self),
            'help': HelpState(self)
        }
        
        self.current_state = 'menu'
        self.states[self.current_state].enter()
    
    def change_state(self, new_state):
        """Change to a new game state"""
        if self.current_state in self.states:
            self.states[self.current_state].exit()
        
        self.current_state = new_state
        if new_state in self.states:
            self.states[new_state].enter()
    
    def update(self, events):
        """Update current state"""
        if self.current_state in self.states:
            self.states[self.current_state].update(events)
    
    def draw(self):
        """Draw current state"""
        if self.current_state in self.states:
            self.states[self.current_state].draw(self.screen)
    
    def reset_score(self):
        """Reset the current score"""
        self.score = 0
    
    def add_score(self, points):
        """Add points to score"""
        self.score += points
        if self.score > self.high_score:
            self.high_score = self.score
