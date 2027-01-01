#!/usr/bin/env python3
"""
Comprehensive test suite for Alphabet Space Battle
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_imports():
    """Test all module imports"""
    print("Testing imports...")
    
    try:
        from utils.config import Config
        from utils.sound_manager import SoundManager
        from utils.input_manager import InputManager
        print("✓ Config and managers imported")
    except Exception as e:
        print(f"✗ Config/managers import failed: {e}")
        return False
    
    try:
        from game.game_manager import GameManager
        print("✓ GameManager imported")
    except Exception as e:
        print(f"✗ GameManager import failed: {e}")
        return False
    
    try:
        from game.entities.player import Player, Bullet, EnemyBullet
        print("✓ Player entities imported")
    except Exception as e:
        print(f"✗ Player entities import failed: {e}")
        return False
    
    try:
        from game.entities.enemy import LetterEnemy, EnemyFormation
        print("✓ Enemy entities imported")
    except Exception as e:
        print(f"✗ Enemy entities import failed: {e}")
        return False
    
    try:
        from game.states.menu_state import MenuState
        from game.states.play_state import PlayState
        from game.states.game_over_state import GameOverState
        from game.states.victory_state import VictoryState
        print("✓ All game states imported")
    except Exception as e:
        print(f"✗ Game states import failed: {e}")
        return False
    
    return True


def test_config():
    """Test configuration"""
    print("\nTesting configuration...")
    
    try:
        from utils.config import Config
        config = Config()
        
        assert config.SCREEN_WIDTH > 0
        assert config.SCREEN_HEIGHT > 0
        assert config.FPS > 0
        assert len(config.ALPHABET) == 26
        assert config.LIVES > 0
        
        print("✓ Configuration validated")
        print(f"  - Screen: {config.SCREEN_WIDTH}x{config.SCREEN_HEIGHT}")
        print(f"  - FPS: {config.FPS}")
        print(f"  - Lives: {config.LIVES}")
        print(f"  - Enemy formation: {config.ENEMY_ROWS}x{config.ENEMY_COLS}")
        
        return True
    except Exception as e:
        print(f"✗ Configuration test failed: {e}")
        return False


def test_player():
    """Test player entity"""
    print("\nTesting Player...")
    
    try:
        import pygame
        pygame.init()
        
        from game.entities.player import Player, Bullet
        from utils.config import Config
        
        config = Config()
        player = Player(100, 100, config)
        
        assert player.x == 100
        assert player.alive
        
        # Test movement
        original_x = player.x
        player.move_right()
        assert player.x > original_x
        
        player.move_left()
        player.move_left()
        assert player.x < original_x
        
        # Test bullet
        pos = player.get_gun_position()
        bullet = Bullet(pos[0], pos[1], config)
        assert bullet.active
        
        bullet.update()
        assert bullet.y < pos[1]  # Bullet moves up
        
        print("✓ Player system working")
        print(f"  - Player size: {player.width}x{player.height}")
        print(f"  - Speed: {player.speed}")
        
        pygame.quit()
        return True
    except Exception as e:
        print(f"✗ Player test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_enemies():
    """Test enemy system"""
    print("\nTesting Enemy system...")
    
    try:
        import pygame
        pygame.init()
        
        from game.entities.enemy import LetterEnemy, EnemyFormation
        from utils.config import Config
        
        config = Config()
        
        # Test single enemy
        enemy = LetterEnemy(100, 100, 'A', config)
        assert enemy.letter == 'A'
        assert enemy.alive
        
        enemy.update()
        
        # Test formation
        formation = EnemyFormation(config, level=1)
        expected_enemies = config.ENEMY_ROWS * config.ENEMY_COLS
        assert len(formation.enemies) == expected_enemies
        
        formation.update()
        
        shooter = formation.get_random_shooter()
        assert shooter is not None
        
        print("✓ Enemy system working")
        print(f"  - Formation size: {config.ENEMY_ROWS}x{config.ENEMY_COLS}")
        print(f"  - Total enemies: {len(formation.enemies)}")
        
        pygame.quit()
        return True
    except Exception as e:
        print(f"✗ Enemy test failed: {e}")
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
        from utils.sound_manager import SoundManager
        from utils.input_manager import InputManager
        
        config = Config()
        sound_manager = SoundManager(config)
        input_manager = InputManager()
        screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        
        manager = GameManager(screen, config, sound_manager, input_manager)
        
        assert manager.current_state == 'menu'
        assert manager.score == 0
        assert manager.lives == config.LIVES
        
        # Test scoring
        manager.add_score(100)
        assert manager.score == 100
        assert manager.high_score == 100
        
        # Test state changes
        manager.change_state('play')
        assert manager.current_state == 'play'
        
        manager.change_state('victory')
        assert manager.current_state == 'victory'
        
        # Test game reset
        manager.reset_game()
        assert manager.score == 0
        assert manager.level == 1
        
        print("✓ Game states working")
        print(f"  - States: {list(manager.states.keys())}")
        
        pygame.quit()
        return True
    except Exception as e:
        print(f"✗ Game states test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_gameplay():
    """Test gameplay mechanics"""
    print("\nTesting Gameplay mechanics...")
    
    try:
        import pygame
        pygame.init()
        
        from game.game_manager import GameManager
        from utils.config import Config
        from utils.sound_manager import SoundManager
        from utils.input_manager import InputManager
        
        config = Config()
        sound_manager = SoundManager(config)
        input_manager = InputManager()
        screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        
        manager = GameManager(screen, config, sound_manager, input_manager)
        manager.change_state('play')
        
        play_state = manager.states['play']
        
        # Test player exists
        assert play_state.player is not None
        assert play_state.player.alive
        
        # Test enemies exist
        assert play_state.enemies is not None
        assert len(play_state.enemies.enemies) > 0
        
        # Test shooting
        initial_bullets = len(play_state.bullets)
        play_state.shoot()
        assert len(play_state.bullets) == initial_bullets + 1
        
        # Test update
        for _ in range(10):
            play_state.update([])
        
        print("✓ Gameplay mechanics working")
        print(f"  - Player created: Yes")
        print(f"  - Enemies spawned: {len(play_state.enemies.enemies)}")
        print(f"  - Bullets working: Yes")
        
        pygame.quit()
        return True
    except Exception as e:
        print(f"✗ Gameplay test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_full_game():
    """Test full game initialization and running"""
    print("\nTesting full game...")
    
    try:
        import pygame
        pygame.init()
        pygame.mixer.init()
        
        from game.game_manager import GameManager
        from utils.config import Config
        from utils.sound_manager import SoundManager
        from utils.input_manager import InputManager
        
        config = Config()
        sound_manager = SoundManager(config)
        input_manager = InputManager()
        screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        pygame.display.set_caption("Test")
        
        manager = GameManager(screen, config, sound_manager, input_manager)
        
        # Run several frames in menu
        for _ in range(10):
            events = []
            manager.update(events)
            manager.draw()
        
        # Switch to play
        manager.change_state('play')
        
        # Run several gameplay frames
        for _ in range(20):
            events = []
            manager.update(events)
            manager.draw()
        
        print("✓ Full game initialization successful")
        print("✓ Game runs multiple frames without crashing")
        
        pygame.quit()
        return True
    except Exception as e:
        print(f"✗ Full game test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("ALPHABET SPACE BATTLE - TEST SUITE")
    print("=" * 60)
    
    tests = [
        ("Import Test", test_imports),
        ("Configuration Test", test_config),
        ("Player Test", test_player),
        ("Enemy System Test", test_enemies),
        ("Game States Test", test_game_states),
        ("Gameplay Mechanics Test", test_gameplay),
        ("Full Game Test", test_full_game),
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
        print(f"\n⚠️  {total - passed} test(s) failed.")
        return 1


if __name__ == "__main__":
    exit_code = run_all_tests()
    sys.exit(exit_code)
