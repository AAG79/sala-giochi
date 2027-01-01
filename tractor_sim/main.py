"""Main entry point for Tractor Sim game."""

import sys
from game.game_manager import GameManager


def main():
    """Main function to start the game."""
    try:
        game = GameManager()
        game.run()
    except Exception as e:
        print(f"Error running game: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
