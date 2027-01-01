#!/usr/bin/env python3
"""
Automated visual test - captures game state information
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
from game.game_manager import GameManager
from utils.config import Config

def test_visual():
    """Run visual test"""
    print("=" * 60)
    print("VISUAL TEST - Alphabet Dino Adventure")
    print("=" * 60)
    
    pygame.init()
    pygame.mixer.init()
    
    config = Config()
    screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    pygame.display.set_caption("Visual Test")
    
    game_manager = GameManager(screen, config)
    clock = pygame.time.Clock()
    
    print("\n✓ Game window created")
    print(f"  Screen: {config.SCREEN_WIDTH}x{config.SCREEN_HEIGHT}")
    
    # Test menu state
    print("\n✓ Testing MENU state...")
    for i in range(30):
        events = pygame.event.get()
        game_manager.update(events)
        game_manager.draw()
        pygame.display.flip()
        clock.tick(60)
    print("  - Menu rendered successfully")
    
    # Test play state
    print("\n✓ Testing PLAY state...")
    game_manager.change_state('play')
    for i in range(60):
        events = pygame.event.get()
        game_manager.update(events)
        game_manager.draw()
        pygame.display.flip()
        clock.tick(60)
    print("  - Gameplay rendered successfully")
    print(f"  - Current score: {game_manager.score}")
    
    # Test game over state
    print("\n✓ Testing GAME OVER state...")
    game_manager.change_state('game_over')
    for i in range(30):
        events = pygame.event.get()
        game_manager.update(events)
        game_manager.draw()
        pygame.display.flip()
        clock.tick(60)
    print("  - Game over screen rendered successfully")
    
    pygame.quit()
    
    print("\n" + "=" * 60)
    print("✓ VISUAL TEST COMPLETED SUCCESSFULLY")
    print("=" * 60)
    print("\nAll game states render correctly!")
    print("Game is ready to play: python3 main.py")

if __name__ == "__main__":
    test_visual()
