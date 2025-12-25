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
from src.physics_pymunk import PhysicsWorld, FunnelWithGate, GaltonBoard, Buckets
import random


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

        # Game state
        self.current_level = 4  # Default level
        self.current_balls = 50  # Default balls
        self.level_buttons = {}  # Store button references
        self.ball_buttons = {}  # Store ball button references

        # Initialize UI system
        self.ui_system = UISystem()
        self._setup_ui()

        # Initialize physics simulation
        self._setup_physics()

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

        # Create buttons
        button_3 = UIBuilder.create_button(
            x=padding,
            y=start_y,
            width=button_width,
            height=button_height,
            text="3",
            on_click=lambda: self.set_level(3),
            font_size=32,
        )
        main_layer.manager.add_element(button_3)
        self.level_buttons[3] = button_3

        button_4 = UIBuilder.create_button(
            x=padding,
            y=start_y + button_height + button_spacing,
            width=button_width,
            height=button_height,
            text="4",
            on_click=lambda: self.set_level(4),
            font_size=32,
        )
        main_layer.manager.add_element(button_4)
        self.level_buttons[4] = button_4

        button_5 = UIBuilder.create_button(
            x=padding,
            y=start_y + (button_height + button_spacing) * 2,
            width=button_width,
            height=button_height,
            text="5",
            on_click=lambda: self.set_level(5),
            font_size=32,
        )
        main_layer.manager.add_element(button_5)
        self.level_buttons[5] = button_5

        # Add "Balls" label
        balls_label_y = start_y + (button_height + button_spacing) * 3 + padding
        balls_label = UIBuilder.create_title(
            x=padding,
            y=balls_label_y,
            width=left_panel_width - (padding * 2),
            height=50,
            text="Balls",
            font_size=36,
            text_color=(255, 255, 255),
        )
        main_layer.manager.add_element(balls_label)

        # Add ball count buttons (25, 50, 100, 200)
        balls_start_y = balls_label_y + 50 + padding

        ball_button_25 = UIBuilder.create_button(
            x=padding,
            y=balls_start_y,
            width=button_width,
            height=button_height,
            text="25",
            on_click=lambda: self.set_balls(25),
            font_size=32,
        )
        main_layer.manager.add_element(ball_button_25)
        self.ball_buttons[25] = ball_button_25

        ball_button_50 = UIBuilder.create_button(
            x=padding,
            y=balls_start_y + button_height + button_spacing,
            width=button_width,
            height=button_height,
            text="50",
            on_click=lambda: self.set_balls(50),
            font_size=32,
        )
        main_layer.manager.add_element(ball_button_50)
        self.ball_buttons[50] = ball_button_50

        ball_button_100 = UIBuilder.create_button(
            x=padding,
            y=balls_start_y + (button_height + button_spacing) * 2,
            width=button_width,
            height=button_height,
            text="100",
            on_click=lambda: self.set_balls(100),
            font_size=32,
        )
        main_layer.manager.add_element(ball_button_100)
        self.ball_buttons[100] = ball_button_100

        ball_button_200 = UIBuilder.create_button(
            x=padding,
            y=balls_start_y + (button_height + button_spacing) * 3,
            width=button_width,
            height=button_height,
            text="200",
            on_click=lambda: self.set_balls(200),
            font_size=32,
        )
        main_layer.manager.add_element(ball_button_200)
        self.ball_buttons[200] = ball_button_200

        # Add SIMULATE button (action button with distinctive styling)
        simulate_y = balls_start_y + (button_height + button_spacing) * 4 + padding * 2
        simulate_button = UIBuilder.create_button(
            x=padding,
            y=simulate_y,
            width=button_width,
            height=button_height + 10,  # Slightly taller
            text="SIMULATE",
            on_click=self.start_simulation,
            font_size=36,
        )
        # Override colors for action button (green/distinctive)
        simulate_button.bg_color = (50, 150, 50)  # Green
        simulate_button.hover_color = (70, 180, 70)  # Lighter green on hover
        simulate_button.pressed_color = (30, 120, 30)  # Darker green when pressed
        main_layer.manager.add_element(simulate_button)

        # Set initial button colors and highlight defaults
        self._update_button_selection()

        self.ui_system.add_layer(main_layer)

    def _setup_physics(self):
        """Setup the physics simulation area on the right side"""
        # Calculate right area dimensions (left panel takes 35%)
        left_panel_width = int(SCREEN_WIDTH * 0.35)
        right_area_width = SCREEN_WIDTH - left_panel_width
        right_area_x = left_panel_width

        # Create Pymunk physics world
        self.physics_world = PhysicsWorld()
        self.physics_world.setup_draw_options(self.screen)

        # Create funnel with tube in the right area
        funnel_x = right_area_x + right_area_width // 2
        funnel_y = 50
        funnel_top_width = int(right_area_width)
        tube_width = 60  # Opening width
        funnel_height = 150  # Taller funnel for more gradual slope
        tube_height = SCREEN_HEIGHT - funnel_y - funnel_height - 80

        self.funnel = FunnelWithGate(
            physics_world=self.physics_world,
            x=funnel_x,
            y=funnel_y,
            top_width=funnel_top_width,
            tube_width=tube_width,
            funnel_height=funnel_height,
            tube_height=tube_height,
        )

        # Create side walls to contain balls
        wall_thickness = 5
        # Left wall (starts after the left panel)
        self.physics_world.create_static_segment(
            (left_panel_width, 0), (left_panel_width, SCREEN_HEIGHT), wall_thickness
        )
        # Right wall
        self.physics_world.create_static_segment(
            (SCREEN_WIDTH, 0), (SCREEN_WIDTH, SCREEN_HEIGHT), wall_thickness
        )

        self.left_wall_x = left_panel_width
        self.right_wall_x = SCREEN_WIDTH

        # Create Galton board pins based on level
        self.galton_board = None
        self._create_galton_board()

        # Create collection buckets at the bottom
        bucket_height = 200
        bucket_bottom_y = SCREEN_HEIGHT - 20
        self.buckets = Buckets(
            physics_world=self.physics_world,
            left_x=left_panel_width,  # Connect to left wall
            right_x=SCREEN_WIDTH,  # Connect to right wall
            bottom_y=bucket_bottom_y,
            num_buckets=6,
            height=bucket_height,
        )

        self.ball_spawn_timer = 0
        self.balls_to_spawn = 0
        self.is_simulating = False

    def _create_galton_board(self):
        """Create Galton board pins based on current level"""
        # Remove old pins if they exist
        if self.galton_board:
            self.galton_board.clear_pins()

        # Calculate position for pins (between funnel and tube)
        pins_start_y = self.funnel.y + self.funnel.funnel_height + 70

        # Create new board with current level rows
        self.galton_board = GaltonBoard(
            physics_world=self.physics_world,
            center_x=self.funnel.x,
            start_y=pins_start_y,
            rows=self.current_level,
            spacing=100,  # Increased spacing for more width
        )

    def set_level(self, level: int):
        """Set the current level and update button highlights"""
        self.current_level = level
        self._update_button_selection()
        self._create_galton_board()  # Recreate pins with new level
        print(f"Level {level} selected")

    def set_balls(self, balls: int):
        """Set the current ball count and update button highlights"""
        self.current_balls = balls
        self._update_button_selection()
        print(f"Balls {balls} selected")

    def start_simulation(self):
        """Start the Galton Board simulation with current settings"""
        print(
            f"Starting simulation: Level {self.current_level}, Balls {self.current_balls}"
        )
        # Clear previous simulation
        self.physics_world.clear_balls()
        self.balls_to_spawn = self.current_balls
        self.ball_spawn_timer = 0
        self.is_simulating = True

        # Open the gate to let balls through
        self.funnel.open_gate()

    def _update_button_selection(self):
        """Update button colors to show which is selected"""
        # Colors
        normal_color = (70, 70, 70)
        selected_color = (50, 100, 200)
        hover_color = (100, 100, 100)
        selected_hover_color = (60, 120, 220)

        # Update level buttons
        for level, button in self.level_buttons.items():
            if level == self.current_level:
                # Selected state
                button.bg_color = selected_color
                button.hover_color = selected_hover_color
                button.pressed_color = (40, 80, 160)
            else:
                # Normal state
                button.bg_color = normal_color
                button.hover_color = hover_color
                button.pressed_color = (50, 50, 50)

        # Update ball buttons
        for balls, button in self.ball_buttons.items():
            if balls == self.current_balls:
                # Selected state
                button.bg_color = selected_color
                button.hover_color = selected_hover_color
                button.pressed_color = (40, 80, 160)
            else:
                # Normal state
                button.bg_color = normal_color
                button.hover_color = hover_color
                button.pressed_color = (50, 50, 50)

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

        # Update physics simulation
        if self.is_simulating:
            # Spawn balls gradually
            if self.balls_to_spawn > 0:
                self.ball_spawn_timer += 1
                if (
                    self.ball_spawn_timer >= 8
                ):  # Spawn every 15 frames (increased delay)
                    self.ball_spawn_timer = 0
                    # Spawn ball at random position at top of funnel
                    spawn_x = self.funnel.x + random.randint(-100, 100)
                    spawn_y = self.funnel.y + 10
                    self.physics_world.create_ball(
                        spawn_x, spawn_y, radius=10, color=(0, 0, 255)
                    )
                    self.balls_to_spawn -= 1
            else:
                # All balls spawned, check if we should close gate after all pass
                if len(self.physics_world.balls) == 0:
                    self.is_simulating = False
                    self.funnel.close_gate()

        # Always update physics
        self.physics_world.update()

    def draw(self):
        """Draw everything"""
        self.screen.fill(BLACK)

        # Draw side walls
        wall_color = (80, 80, 80)
        pygame.draw.line(
            self.screen,
            wall_color,
            (self.left_wall_x, 0),
            (self.left_wall_x, SCREEN_HEIGHT),
            3,
        )
        pygame.draw.line(
            self.screen,
            wall_color,
            (self.right_wall_x, 0),
            (self.right_wall_x, SCREEN_HEIGHT),
            3,
        )

        # Draw buckets
        self.buckets.draw(self.screen)

        # Draw funnel
        self.funnel.draw(self.screen)

        # Draw Galton board pins
        if self.galton_board:
            self.galton_board.draw(self.screen)

        # Draw physics objects (balls)
        self.physics_world.draw(self.screen)

        # Draw UI (on top)
        self.ui_system.draw(self.screen)

        pygame.display.flip()

    def quit(self):
        pygame.quit()
