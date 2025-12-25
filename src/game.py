"""
Main game class that handles the game loop
"""

import os
import pygame
from src.config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS,
    TITLE,
    BLACK,
    WHITE,
    BLUE,
    USE_SECOND_MONITOR,
    SECOND_MONITOR_X,
    SECOND_MONITOR_Y,
)


class Game:
    def __init__(self):
        """Initialize the game"""
        # Set window position before pygame.init()
        if USE_SECOND_MONITOR:
            os.environ['SDL_VIDEO_WINDOW_POS'] = f"{SECOND_MONITOR_X},{SECOND_MONITOR_Y}"
        
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.playing = False

    def run(self):
        """Main game loop"""
        self.playing = True
        while self.playing:
            self.clock.tick(FPS)
            self.handle_events()
            self.update()
            self.draw()

    def handle_events(self):
        """Handle all events (keyboard, mouse, etc.)"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.playing = False
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.playing = False
                    self.running = False

    def update(self):
        """Update game state"""
        pass

    def draw(self):
        """Draw everything to the screen"""
        self.screen.fill(BLACK)

        pygame.display.flip()

    def quit(self):
        """Cleanup and quit"""
        pygame.quit()
