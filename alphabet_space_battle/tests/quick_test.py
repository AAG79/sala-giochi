#!/usr/bin/env python3
"""
Quick test to verify game can start
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

print("Quick Start Test for Alphabet Space Battle")
print("-" * 50)

# Test 1: Imports
print("1. Testing imports...", end=" ")
try:
    import pygame
    from game.game_manager import GameManager
    from utils.config import Config
    from utils.sound_manager import SoundManager
    from utils.input_manager import InputManager
    from game.entities.player import Player, Bullet
    from game.entities.enemy import LetterEnemy, EnemyFormation
    print("✓")
except Exception as e:
    print(f"✗\n   Error: {e}")
    sys.exit(1)

# Test 2: Pygame init
print("2. Initializing pygame...", end=" ")
try:
    pygame.init()
    pygame.mixer.init()
    print("✓")
except Exception as e:
    print(f"✗\n   Error: {e}")
    sys.exit(1)

# Test 3: Create game
print("3. Creating game instance...", end=" ")
try:
    config = Config()
    sound_manager = SoundManager(config)
    input_manager = InputManager()
    screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    pygame.display.set_caption("Quick Test")
    game_manager = GameManager(screen, config, sound_manager, input_manager)
    print("✓")
except Exception as e:
    print(f"✗\n   Error: {e}")
    import traceback
    traceback.print_exc()
    pygame.quit()
    sys.exit(1)

# Test 4: Run a few frames
print("4. Running test frames...", end=" ")
try:
    for i in range(10):
        events = pygame.event.get()
        game_manager.update(events)
        game_manager.draw()
        pygame.display.flip()
    print("✓")
except Exception as e:
    print(f"✗\n   Error: {e}")
    import traceback
    traceback.print_exc()
    pygame.quit()
    sys.exit(1)

pygame.quit()

print("-" * 50)
print("✓ All quick tests passed!")
print("\nGame is ready to launch. Run: python3 main.py")
