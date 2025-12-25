import os
import pygame
from src.config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS,
    TITLE,
    BLACK,
    USE_SECOND_MONITOR,
    SECOND_MONITOR_X,
    SECOND_MONITOR_Y,
)
from src.ui import UISystem, UILayer, UIBuilder


class Game:
    def __init__(self):
        if USE_SECOND_MONITOR:
            os.environ["SDL_VIDEO_WINDOW_POS"] = (
                f"{SECOND_MONITOR_X},{SECOND_MONITOR_Y}"
            )

        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.playing = False

        # Initialize UI system
        self.ui_system = UISystem()
        self._setup_ui()

    def _setup_ui(self):
        """Setup the UI elements"""
        # Create main UI layer
        main_layer = UILayer("main")

        # Create left panel - 35% width, full height
        left_panel_width = int(SCREEN_WIDTH * 0.35)
        left_panel = UIBuilder.create_panel(
            x=0,
            y=0,
            width=left_panel_width,
            height=SCREEN_HEIGHT,
            bg_color=(40, 40, 40),
            border_color=(100, 100, 100),
            border_width=2,
            border_radius=0,
        )
        main_layer.manager.add_element(left_panel)

        # Add "Levels" label
        padding = 20
        levels_label = UIBuilder.create_title(
            x=padding,
            y=padding,
            width=left_panel_width - (padding * 2),
            height=50,
            text="Levels",
            font_size=36,
            text_color=(255, 255, 255),
        )
        main_layer.manager.add_element(levels_label)

        # Add level buttons (3, 4, 5)
        button_width = left_panel_width - (padding * 2)
        button_height = 50
        button_spacing = 15
        start_y = padding + 50 + padding  # After label + spacing

        # Button callbacks
        def set_level_3():
            print("Level 3 selected")

        def set_level_4():
            print("Level 4 selected")

        def set_level_5():
            print("Level 5 selected")

        # Create buttons
        button_3 = UIBuilder.create_button(
            x=padding,
            y=start_y,
            width=button_width,
            height=button_height,
            text="3",
            on_click=set_level_3,
            font_size=32,
        )
        main_layer.manager.add_element(button_3)

        button_4 = UIBuilder.create_button(
            x=padding,
            y=start_y + button_height + button_spacing,
            width=button_width,
            height=button_height,
            text="4",
            on_click=set_level_4,
            font_size=32,
        )
        main_layer.manager.add_element(button_4)

        button_5 = UIBuilder.create_button(
            x=padding,
            y=start_y + (button_height + button_spacing) * 2,
            width=button_width,
            height=button_height,
            text="5",
            on_click=set_level_5,
            font_size=32,
        )
        main_layer.manager.add_element(button_5)

        self.ui_system.add_layer(main_layer)

    def run(self):
        self.playing = True
        while self.playing:
            self.clock.tick(FPS)
            self.handle_events()
            self.update()
            self.draw()

    def handle_events(self):
        """Handle all game events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.playing = False
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.playing = False
                    self.running = False

            # Pass events to UI system
            self.ui_system.handle_event(event)

    def update(self):
        """Update game state"""
        self.ui_system.update()

    def draw(self):
        """Draw everything"""
        self.screen.fill(BLACK)

        # Draw UI
        self.ui_system.draw(self.screen)

        pygame.display.flip()

    def quit(self):
        pygame.quit()
