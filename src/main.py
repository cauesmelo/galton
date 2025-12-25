"""
Main entry point for the game
"""

from src.game import Game


def main():
    """Initialize and run the game"""
    game = Game()
    
    while game.running:
        game.run()
    
    game.quit()


if __name__ == "__main__":
    main()
