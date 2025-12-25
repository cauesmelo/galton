"""Physics simulation using Pymunk library"""

import pygame
import pymunk
import pymunk.pygame_util


class PhysicsWorld:
    """Manages the Pymunk physics world"""

    def __init__(self):
        # Create physics space
        self.space = pymunk.Space()
        self.space.gravity = (0, 900)  # Gravity pointing down
        self.space.damping = 0.95  # Global damping

        # Drawing options for debugging
        self.draw_options = None

        # Track balls
        self.balls = []
        self.ball_bodies = []

    def setup_draw_options(self, surface: pygame.Surface):
        """Setup drawing options for pymunk"""
        self.draw_options = pymunk.pygame_util.DrawOptions(surface)

    def create_static_segment(self, p1: tuple, p2: tuple, thickness: float = 5.0):
        """Create a static wall segment"""
        body = pymunk.Body(body_type=pymunk.Body.STATIC)
        shape = pymunk.Segment(body, p1, p2, thickness)
        shape.friction = 0.5
        shape.elasticity = 0.2
        self.space.add(body, shape)
        return body, shape

    def create_ball(self, x: float, y: float, radius: float = 10, color=(0, 0, 255)):
        """Create a dynamic ball"""
        mass = radius * radius * 0.1
        moment = pymunk.moment_for_circle(mass, 0, radius)
        body = pymunk.Body(mass, moment)
        body.position = x, y

        shape = pymunk.Circle(body, radius)
        shape.friction = 0.5
        shape.elasticity = 0.2
        shape.color = color

        self.space.add(body, shape)
        self.balls.append(shape)
        self.ball_bodies.append(body)

        return body, shape

    def create_pin(self, x: float, y: float, radius: float = 5):
        """Create a static pin (peg)"""
        body = pymunk.Body(body_type=pymunk.Body.STATIC)
        body.position = x, y

        shape = pymunk.Circle(body, radius)
        shape.friction = 0.3
        shape.elasticity = 0.8  # More bouncy for pins

        self.space.add(body, shape)
        return body, shape

    def create_gate(
        self, x1: float, y1: float, x2: float, y2: float, thickness: float = 4.0
    ):
        """Create a gate that can be opened/closed"""
        body = pymunk.Body(body_type=pymunk.Body.STATIC)
        shape = pymunk.Segment(body, (x1, y1), (x2, y2), thickness)
        shape.friction = 0.5
        shape.elasticity = 0.1
        shape.sensor = False  # Solid when closed
        self.space.add(body, shape)
        return body, shape

    def update(self, dt: float = 1 / 60.0):
        """Update physics simulation"""
        # Use fixed timestep for stability
        self.space.step(dt)

    def clear_balls(self):
        """Remove all balls from simulation"""
        for body in self.ball_bodies:
            self.space.remove(body)
        for ball in self.balls:
            self.space.remove(ball)
        self.balls.clear()
        self.ball_bodies.clear()

    def draw(self, surface: pygame.Surface):
        """Draw physics objects"""
        # Draw all balls manually for custom appearance
        for i, shape in enumerate(self.balls):
            body = self.ball_bodies[i]
            pos = body.position
            radius = shape.radius
            color = shape.color if hasattr(shape, "color") else (0, 0, 255)

            # Draw ball
            pygame.draw.circle(surface, color, (int(pos.x), int(pos.y)), int(radius))

            # Draw highlight for 3D effect
            highlight_color = (
                (100, 100, 255) if color == (0, 0, 255) else (255, 100, 100)
            )
            highlight_offset = radius // 3
            pygame.draw.circle(
                surface,
                highlight_color,
                (int(pos.x - highlight_offset), int(pos.y - highlight_offset)),
                int(radius // 2),
            )


class Buckets:
    """Collection buckets at the bottom"""
    
    def __init__(
        self,
        physics_world: PhysicsWorld,
        left_x: int,
        right_x: int,
        bottom_y: int,
        num_buckets: int,
        height: int,
    ):
        self.physics_world = physics_world
        self.left_x = left_x
        self.right_x = right_x
        self.bottom_y = bottom_y
        self.num_buckets = num_buckets
        self.height = height
        self.top_y = bottom_y - height
        
        self.bucket_width = (right_x - left_x) / num_buckets
        self.dividers = []
        
        self._create_buckets()
    
    def _create_buckets(self):
        """Create bucket dividers and bottom"""
        # Create bottom floor
        self.physics_world.create_static_segment(
            (self.left_x, self.bottom_y),
            (self.right_x, self.bottom_y),
            5
        )
        
        # Create vertical dividers between buckets
        for i in range(self.num_buckets + 1):
            x = self.left_x + i * self.bucket_width
            body, shape = self.physics_world.create_static_segment(
                (x, self.top_y),
                (x, self.bottom_y),
                3
            )
            self.dividers.append((x, self.top_y, x, self.bottom_y))
    
    def draw(self, surface: pygame.Surface):
        """Draw the buckets"""
        divider_color = (100, 100, 100)
        
        # Draw vertical dividers
        for x1, y1, x2, y2 in self.dividers:
            pygame.draw.line(surface, divider_color, (int(x1), int(y1)), (int(x2), int(y2)), 5)
        
        # Draw bottom line
        pygame.draw.line(
            surface,
            (120, 120, 120),
            (int(self.left_x), int(self.bottom_y)),
            (int(self.right_x), int(self.bottom_y)),
            5
        )


class GaltonBoard:
    """Galton Board with pins"""

    def __init__(
        self,
        physics_world: PhysicsWorld,
        center_x: int,
        start_y: int,
        rows: int,
        spacing: int = 40,
    ):
        self.physics_world = physics_world
        self.center_x = center_x
        self.start_y = start_y
        self.rows = rows
        self.spacing = spacing
        self.pins = []
        self.pin_positions = []

        self._create_pins()

    def _create_pins(self):
        """Create pins in triangular pattern"""
        for row in range(self.rows):
            num_pins = row + 1
            row_y = self.start_y + row * (self.spacing / 2)

            for i in range(num_pins):
                # Center the row
                total_width = (num_pins - 1) * self.spacing
                pin_x = self.center_x - total_width / 2 + i * self.spacing
                pin_y = row_y

                # Create pin in physics world
                body, shape = self.physics_world.create_pin(pin_x, pin_y, radius=6)
                self.pins.append((body, shape))
                self.pin_positions.append((pin_x, pin_y))

    def clear_pins(self):
        """Remove all pins from physics world"""
        for body, shape in self.pins:
            self.physics_world.space.remove(body, shape)
        self.pins.clear()
        self.pin_positions.clear()

    def draw(self, surface: pygame.Surface):
        """Draw the pins"""
        for pin_x, pin_y in self.pin_positions:
            # Draw pin shadow
            shadow_offset = 2
            pygame.draw.circle(
                surface,
                (40, 40, 40),
                (int(pin_x + shadow_offset), int(pin_y + shadow_offset)),
                6,
            )
            # Draw pin
            pygame.draw.circle(surface, (200, 50, 50), (int(pin_x), int(pin_y)), 6)
            # Draw highlight
            pygame.draw.circle(
                surface, (255, 150, 150), (int(pin_x - 2), int(pin_y - 2)), 3
            )


class FunnelWithGate:
    """Funnel structure with gate using Pymunk"""

    def __init__(
        self,
        physics_world: PhysicsWorld,
        x: int,
        y: int,
        top_width: int,
        tube_width: int,
        funnel_height: int,
        tube_height: int,
    ):
        self.physics_world = physics_world
        self.x = x
        self.y = y
        self.top_width = top_width
        self.tube_width = tube_width
        self.funnel_height = funnel_height
        self.tube_height = tube_height
        self.total_height = funnel_height + tube_height

        # Calculate positions
        self.funnel_left_top = (x - top_width // 2, y)
        self.funnel_left_bottom = (x - tube_width // 2, y + funnel_height)
        self.funnel_right_top = (x + top_width // 2, y)
        self.funnel_right_bottom = (x + tube_width // 2, y + funnel_height)

        self.tube_left_top = self.funnel_left_bottom
        self.tube_left_bottom = (x - tube_width // 2, y + self.total_height)
        self.tube_right_top = self.funnel_right_bottom
        self.tube_right_bottom = (x + tube_width // 2, y + self.total_height)

        self.gate_y = y + funnel_height
        self.gate_open = False

        # Create physics walls
        self._create_walls()

    def _create_walls(self):
        """Create static walls in physics world"""
        # Funnel slanted walls
        self.left_wall = self.physics_world.create_static_segment(
            self.funnel_left_top, self.funnel_left_bottom, 5
        )
        self.right_wall = self.physics_world.create_static_segment(
            self.funnel_right_top, self.funnel_right_bottom, 5
        )

        # Gate (starts closed)
        gate_left = (self.x - self.tube_width // 2, self.gate_y)
        gate_right = (self.x + self.tube_width // 2, self.gate_y)
        self.gate_body, self.gate_shape = self.physics_world.create_gate(
            gate_left[0], gate_left[1], gate_right[0], gate_right[1], 4
        )

    def open_gate(self):
        """Open the gate"""
        if not self.gate_open:
            self.gate_open = True
            # Make gate a sensor (balls pass through)
            self.gate_shape.sensor = True

    def close_gate(self):
        """Close the gate"""
        if self.gate_open:
            self.gate_open = False
            # Make gate solid again
            self.gate_shape.sensor = False

    def draw(self, surface: pygame.Surface):
        """Draw the funnel"""
        wall_color = (60, 60, 60)
        gate_color = (200, 50, 50) if not self.gate_open else (50, 200, 50)
        wall_thickness = 10

        # Draw funnel slanted walls
        pygame.draw.line(
            surface,
            wall_color,
            self.funnel_left_top,
            self.funnel_left_bottom,
            wall_thickness,
        )
        pygame.draw.line(
            surface,
            wall_color,
            self.funnel_right_top,
            self.funnel_right_bottom,
            wall_thickness,
        )

        # Draw gate
        if not self.gate_open:
            gate_left = (self.x - self.tube_width // 2, self.gate_y)
            gate_right = (self.x + self.tube_width // 2, self.gate_y)
            pygame.draw.line(surface, gate_color, gate_left, gate_right, 8)
