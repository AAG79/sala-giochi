#!/usr/bin/env python3
"""
Test suite for Alphabet Dino Adventure
Tests all major components of the game
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    
    try:
        from utils.config import Config
        print("✓ Config imported successfully")
    except Exception as e:
        print(f"✗ Config import failed: {e}")
        return False
    
    try:
        from game.game_manager import GameManager
        print("✓ GameManager imported successfully")
    except Exception as e:
        print(f"✗ GameManager import failed: {e}")
        return False
    
    try:
        from game.entities.dinosaur import Dinosaur
        print("✓ Dinosaur imported successfully")
    except Exception as e:
        print(f"✗ Dinosaur import failed: {e}")
        return False
    
    try:
        from game.entities.challenge import LetterChallenge, ChallengeManager
        print("✓ Challenge system imported successfully")
    except Exception as e:
        print(f"✗ Challenge system import failed: {e}")
        return False
    
    try:
        from game.states.menu_state import MenuState
        from game.states.play_state import PlayState
        from game.states.game_over_state import GameOverState
        print("✓ All game states imported successfully")
    except Exception as e:
        print(f"✗ Game states import failed: {e}")
        return False
    
    try:
        from utils.sound_manager import SoundManager
        from utils.assets_manager import AssetsManager
        print("✓ Utility managers imported successfully")
    except Exception as e:
        print(f"✗ Utility managers import failed: {e}")
        return False
    
    return True


def test_config():
    """Test configuration settings"""
    print("\nTesting configuration...")
    
    try:
        from utils.config import Config
        config = Config()
        
        assert config.SCREEN_WIDTH > 0, "Screen width must be positive"
        assert config.SCREEN_HEIGHT > 0, "Screen height must be positive"
        assert config.FPS > 0, "FPS must be positive"
        assert len(config.ALPHABET) == 26, "Alphabet should have 26 letters"
        assert len(config.WORDS_BY_LETTER) == 26, "Should have words for all 26 letters"
        
        print("✓ Configuration validated")
        print(f"  - Screen: {config.SCREEN_WIDTH}x{config.SCREEN_HEIGHT}")
        print(f"  - FPS: {config.FPS}")
        print(f"  - Difficulty levels: {list(config.DIFFICULTY_LEVELS.keys())}")
        
        return True
    except Exception as e:
        print(f"✗ Configuration test failed: {e}")
        return False


def test_pygame():
    """Test pygame initialization"""
    print("\nTesting pygame...")
    
    try:
        import pygame
        pygame.init()
        print("✓ Pygame initialized successfully")
        print(f"  - Pygame version: {pygame.version.ver}")
        
        # Test display modes
        info = pygame.display.Info()
        print(f"  - Display: {info.current_w}x{info.current_h}")
        
        pygame.quit()
        return True
    except Exception as e:
        print(f"✗ Pygame test failed: {e}")
        return False


def test_dinosaur():
    """Test dinosaur entity"""
    print("\nTesting Dinosaur entity...")
    
    try:
        import pygame
        pygame.init()
        
        from game.entities.dinosaur import Dinosaur
        from utils.config import Config
        
        config = Config()
        dino = Dinosaur(100, 100, config)
        
        assert dino.x == 100, "Initial X position incorrect"
        assert dino.y == 100, "Initial Y position incorrect"
        assert dino.width > 0, "Width must be positive"
        assert dino.height > 0, "Height must be positive"
        
        # Test movement
        original_x = dino.x
        dino.move_right()
        assert dino.x > original_x, "Move right failed"
        
        dino.move_left()
        dino.move_left()
        assert dino.x < original_x, "Move left failed"
        
        # Test jump
        dino.on_ground = True
        dino.jump()
        assert dino.velocity_y < 0, "Jump should have negative velocity"
        assert dino.is_jumping, "Should be in jumping state"
        
        # Test update
        dino.update()
        
        # Test collision rect
        rect = dino.get_rect()
        assert rect.width == dino.width, "Collision rect width incorrect"
        
        print("✓ Dinosaur entity working correctly")
        print(f"  - Size: {dino.width}x{dino.height}")
        print(f"  - Jump strength: {config.JUMP_STRENGTH}")
        
        pygame.quit()
        return True
    except Exception as e:
        print(f"✗ Dinosaur test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_challenge_system():
    """Test challenge system"""
    print("\nTesting Challenge system...")
    
    try:
        import pygame
        pygame.init()
        
        from game.entities.challenge import LetterChallenge, ChallengeManager
        from utils.config import Config
        
        config = Config()
        
        # Test single challenge
        challenge = LetterChallenge('A', 'APPLE', 100, 50, 2, config, 'letter')
        assert challenge.letter == 'A', "Letter not set correctly"
        assert challenge.word == 'APPLE', "Word not set correctly"
        assert challenge.active, "Challenge should be active"
        
        challenge.update()
        assert challenge.y > 50, "Challenge should fall"
        
        # Test challenge manager
        manager = ChallengeManager(config)
        manager.set_target_letter('B')
        assert manager.target_letter == 'B', "Target letter not set"
        
        manager.set_difficulty('medium')
        assert manager.current_difficulty == 'medium', "Difficulty not set"
        
        # Test spawning
        manager.spawn_challenge()
        assert len(manager.challenges) > 0, "Challenge should be spawned"
        
        print("✓ Challenge system working correctly")
        print(f"  - Challenge types: letter, word")
        print(f"  - Difficulty levels: {list(config.DIFFICULTY_LEVELS.keys())}")
        
        pygame.quit()
        return True
    except Exception as e:
        print(f"✗ Challenge system test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_game_states():
    """Test game state system"""
    print("\nTesting Game States...")
    
    try:
        import pygame
        pygame.init()
        
        from game.game_manager import GameManager
        from utils.config import Config
        
        config = Config()
        screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        
        game_manager = GameManager(screen, config)
        
        assert game_manager.current_state == 'menu', "Should start in menu state"
        assert game_manager.score == 0, "Initial score should be 0"
        
        # Test score system
        game_manager.add_score(10)
        assert game_manager.score == 10, "Score not added correctly"
        assert game_manager.high_score == 10, "High score should update"
        
        # Test state changes
        game_manager.change_state('play')
        assert game_manager.current_state == 'play', "State change failed"
        
        game_manager.change_state('game_over')
        assert game_manager.current_state == 'game_over', "State change failed"
        
        # Test score reset
        game_manager.reset_score()
        assert game_manager.score == 0, "Score reset failed"
        assert game_manager.high_score == 10, "High score should persist"
        
        print("✓ Game states working correctly")
        print(f"  - States: {list(game_manager.states.keys())}")
        
        pygame.quit()
        return True
    except Exception as e:
        print(f"✗ Game states test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_sound_manager():
    """Test sound system"""
    print("\nTesting Sound Manager...")
    
    try:
        import pygame
        pygame.init()
        pygame.mixer.init()
        
        from utils.sound_manager import SoundManager
        from utils.config import Config
        
        config = Config()
        sound_mgr = SoundManager(config)
        
        assert sound_mgr.music_enabled, "Music should be enabled by default"
        assert sound_mgr.sfx_enabled, "SFX should be enabled by default"
        
        # Test toggle
        sound_mgr.toggle_music()
        assert not sound_mgr.music_enabled, "Music toggle failed"
        
        sound_mgr.toggle_sfx()
        assert not sound_mgr.sfx_enabled, "SFX toggle failed"
        
        # Test sound playback (should not crash)
        sound_mgr.toggle_sfx()  # Enable again
        sound_mgr.play_collect_sound()
        sound_mgr.play_jump_sound()
        
        print("✓ Sound manager working correctly")
        print(f"  - Sound effects: {len(sound_mgr.sounds)}")
        
        pygame.quit()
        return True
    except Exception as e:
        print(f"✗ Sound manager test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_full_game_initialization():
    """Test full game initialization"""
    print("\nTesting full game initialization...")
    
    try:
        import pygame
        pygame.init()
        pygame.mixer.init()
        
        from game.game_manager import GameManager
        from utils.config import Config
        
        config = Config()
        screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        pygame.display.set_caption("Test")
        
        game_manager = GameManager(screen, config)
        
        # Simulate a few frames
        for i in range(5):
            events = []
            game_manager.update(events)
            game_manager.draw()
        
        print("✓ Full game initialization successful")
        print("✓ Game can run multiple frames without crashing")
        
        pygame.quit()
        return True
    except Exception as e:
        print(f"✗ Full game initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("ALPHABET DINO ADVENTURE - TEST SUITE")
    print("=" * 60)
    
    tests = [
        ("Import Test", test_imports),
        ("Configuration Test", test_config),
        ("Pygame Test", test_pygame),
        ("Dinosaur Entity Test", test_dinosaur),
        ("Challenge System Test", test_challenge_system),
        ("Game States Test", test_game_states),
        ("Sound Manager Test", test_sound_manager),
        ("Full Initialization Test", test_full_game_initialization),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ {test_name} crashed: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_name, False))
    
    print("\n" + "=" * 60)
    print("TEST RESULTS SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "PASSED ✓" if result else "FAILED ✗"
        print(f"{test_name:.<45} {status}")
    
    print("=" * 60)
    print(f"Total: {passed}/{total} tests passed ({100*passed//total}%)")
    print("=" * 60)
    
    if passed == total:
        print("\n🎉 All tests passed! Game is ready to play!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please review errors above.")
        return 1


if __name__ == "__main__":
    exit_code = run_all_tests()
    sys.exit(exit_code)
