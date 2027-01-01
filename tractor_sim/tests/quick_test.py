"""Quick test to verify game starts without errors."""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
from game.game_manager import GameManager
from utils.config import *


def test_game_initialization():
    """Test that the game initializes without errors."""
    print("Testing game initialization...")
    
    try:
        pygame.init()
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        print("✓ Pygame initialized successfully")
        
        # Test creating game manager
        game = GameManager()
        print("✓ GameManager created successfully")
        
        # Test state creation
        assert 'menu' in game.states, "Menu state not found"
        assert 'play' in game.states, "Play state not found"
        assert 'game_over' in game.states, "Game over state not found"
        print("✓ All game states created successfully")
        
        # Test state change
        game.change_state('menu')
        assert game.current_state == game.states['menu'], "State change failed"
        print("✓ State change works correctly")
        
        # Cleanup
        pygame.quit()
        print("✓ Cleanup successful")
        
        print("\n✓ All tests passed!")
        return True
        
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_entities():
    """Test entity creation."""
    print("\nTesting entity creation...")
    
    try:
        from game.entities.tractor import Tractor
        from game.entities.hay_bale import HayBale
        from game.entities.obstacle import Obstacle
        from game.entities.barn import Barn
        
        pygame.init()
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        
        # Test entity creation
        tractor = Tractor(100, 100)
        print("✓ Tractor created")
        
        hay = HayBale(200, 200)
        print("✓ Hay bale created")
        
        obstacle = Obstacle(300, 300)
        print("✓ Obstacle created")
        
        barn = Barn(400, 400)
        print("✓ Barn created")
        
        # Test drawing
        tractor.draw(screen)
        hay.draw(screen)
        obstacle.draw(screen)
        barn.draw(screen)
        print("✓ All entities can draw")
        
        pygame.quit()
        print("✓ Entity tests passed!")
        return True
        
    except Exception as e:
        print(f"\n✗ Entity test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("TRACTOR SIM - Quick Test Suite")
    print("=" * 50)
    
    success = True
    success &= test_game_initialization()
    success &= test_entities()
    
    print("\n" + "=" * 50)
    if success:
        print("ALL TESTS PASSED ✓")
    else:
        print("SOME TESTS FAILED ✗")
    print("=" * 50)
    
    sys.exit(0 if success else 1)
