"""
Joypad Painter - Educational painting game for learning gamepad controls
"""

from game.game_manager import GameManager

def main():
    """Main entry point"""
    print("=" * 70)
    print("🎨 JOYPAD PAINTER - Learn Gamepad Controls!")
    print("=" * 70)
    print()
    print("An educational painting game designed to teach kids")
    print("how to use a gamepad/controller through creative play!")
    print()
    print("Features:")
    print("  • Move cursor with LEFT STICK")
    print("  • Change brush size with RIGHT STICK")
    print("  • Draw with RIGHT TRIGGER")
    print("  • Change colors with face buttons (A/B/X/Y)")
    print("  • Place stamps with D-PAD directions")
    print("  • Undo with BACK/SELECT button")
    print("  • Menu with START button")
    print("  • Haptic feedback for all actions!")
    print()
    print("=" * 70)
    print()
    
    # Create and run game
    game = GameManager()
    game.run()
    
    print()
    print("Thanks for playing! 🎨")

if __name__ == "__main__":
    main()
