"""Physics simulation for balls with collision detection"""

import pygame
import math
from typing import List


class Ball:
    """A ball with physics properties"""

    def __init__(self, x: float, y: float, radius: int, color=(0, 0, 255)):
        self.x = x
        self.y = y
        self.vx = 0.0  # Velocity x
        self.vy = 0.0  # Velocity y
        self.radius = radius
        self.color = color
        self.mass = radius * radius  # Mass proportional to area

    def apply_gravity(self, gravity: float = 0.3):
        """Apply gravity force"""
        self.vy += gravity

    def update_position(self, dt: float = 1.0):
        """Update position based on velocity"""
        self.x += self.vx * dt
        self.y += self.vy * dt

    def apply_friction(self, friction: float = 0.98):
        """Apply friction/air resistance"""
        self.vx *= friction
        self.vy *= friction
        
        # Stop very slow movement to prevent jitter
        if abs(self.vx) < 0.01:
            self.vx = 0
        if abs(self.vy) < 0.01:
            self.vy = 0

    def draw(self, surface: pygame.Surface):
        """Draw the ball"""
        # Draw ball
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        # Draw highlight for 3D effect
        if self.color == (0, 0, 255):  # Blue ball
            highlight_color = (100, 100, 255)
        else:  # Red ball
            highlight_color = (255, 100, 100)
        highlight_offset = self.radius // 3
        pygame.draw.circle(
            surface,
            highlight_color,
            (int(self.x - highlight_offset), int(self.y - highlight_offset)),
            self.radius // 2,
        )


class Funnel:
    """A funnel shape with a narrow tube at the bottom and a gate"""

    def __init__(
        self,
        x: int,
        y: int,
        top_width: int,
        tube_width: int,
        funnel_height: int,
        tube_height: int,
    ):
        self.x = x  # Center x
        self.y = y  # Top y
        self.top_width = top_width
        self.tube_width = tube_width
        self.funnel_height = funnel_height
        self.tube_height = tube_height
        self.total_height = funnel_height + tube_height
        
        # Gate state
        self.gate_open = False
        self.gate_y = self.y + self.funnel_height  # Gate at junction

        # Calculate wall positions
        self._calculate_walls()

    def _calculate_walls(self):
        """Calculate the funnel wall segments"""
        # Funnel top section (slanted walls)
        self.funnel_left_top = (self.x - self.top_width // 2, self.y)
        self.funnel_left_bottom = (
            self.x - self.tube_width // 2,
            self.y + self.funnel_height,
        )

        self.funnel_right_top = (self.x + self.top_width // 2, self.y)
        self.funnel_right_bottom = (
            self.x + self.tube_width // 2,
            self.y + self.funnel_height,
        )

        # Tube section (vertical walls)
        self.tube_left_top = self.funnel_left_bottom
        self.tube_left_bottom = (
            self.x - self.tube_width // 2,
            self.y + self.total_height,
        )

        self.tube_right_top = self.funnel_right_bottom
        self.tube_right_bottom = (
            self.x + self.tube_width // 2,
            self.y + self.total_height,
        )

        # Bottom line
        self.bottom_y = self.y + self.total_height

    def open_gate(self):
        """Open the gate to allow balls through"""
        self.gate_open = True
    
    def close_gate(self):
        """Close the gate to stop balls"""
        self.gate_open = False

    def check_collision(self, ball: Ball) -> tuple[bool, float, float]:
        """
        Check if ball collides with funnel walls
        Returns: (collision, normal_x, normal_y)
        """
        # Check bottom collision
        if ball.y + ball.radius >= self.bottom_y:
            ball.y = self.bottom_y - ball.radius
            ball.vy = 0
            return True, 0, -1  # Normal pointing up

        # Check gate collision (if closed)
        if not self.gate_open:
            gate_thickness = 8
            if abs(ball.y - self.gate_y) < ball.radius + gate_thickness:
                # Check if ball is at the gate position
                left_gate = self.x - self.tube_width // 2
                right_gate = self.x + self.tube_width // 2
                
                if left_gate <= ball.x <= right_gate:
                    # Ball hits closed gate
                    if ball.y < self.gate_y:
                        ball.y = self.gate_y - ball.radius - gate_thickness // 2
                        ball.vy = 0
                        return True, 0, -1

        # Check if ball is in funnel section
        if self.y <= ball.y <= self.y + self.funnel_height:
            # In funnel section with slanted walls
            progress = (ball.y - self.y) / self.funnel_height
            left_x = self.funnel_left_top[0] + progress * (
                self.funnel_left_bottom[0] - self.funnel_left_top[0]
            )
            right_x = self.funnel_right_top[0] + progress * (
                self.funnel_right_bottom[0] - self.funnel_right_top[0]
            )

            # Check left wall collision
            if ball.x - ball.radius <= left_x:
                # Push ball away from wall
                ball.x = left_x + ball.radius
                # Calculate normal (perpendicular to wall)
                wall_dx = self.funnel_left_bottom[0] - self.funnel_left_top[0]
                wall_dy = self.funnel_left_bottom[1] - self.funnel_left_top[1]
                length = math.sqrt(wall_dx * wall_dx + wall_dy * wall_dy)
                normal_x = wall_dy / length
                normal_y = -wall_dx / length
                return True, normal_x, normal_y

            # Check right wall collision
            if ball.x + ball.radius >= right_x:
                # Push ball away from wall
                ball.x = right_x - ball.radius
                wall_dx = self.funnel_right_bottom[0] - self.funnel_right_top[0]
                wall_dy = self.funnel_right_bottom[1] - self.funnel_right_top[1]
                length = math.sqrt(wall_dx * wall_dx + wall_dy * wall_dy)
                normal_x = -wall_dy / length
                normal_y = wall_dx / length
                return True, normal_x, normal_y

        # Check if ball is in tube section
        elif ball.y > self.y + self.funnel_height:
            # In tube section with vertical walls
            left_x = self.x - self.tube_width // 2
            right_x = self.x + self.tube_width // 2

            # Check left wall
            if ball.x - ball.radius <= left_x:
                ball.x = left_x + ball.radius
                return True, 1, 0  # Normal pointing right

            # Check right wall
            if ball.x + ball.radius >= right_x:
                ball.x = right_x - ball.radius
                return True, -1, 0  # Normal pointing left

        return False, 0, 0

    def draw(self, surface: pygame.Surface):
        """Draw the funnel with tube and gate"""
        wall_color = (60, 60, 60)  # Dark gray
        gate_color = (200, 50, 50) if not self.gate_open else (50, 200, 50)  # Red when closed, green when open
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

        # Draw gate at the junction (if closed)
        if not self.gate_open:
            gate_left = (self.x - self.tube_width // 2, self.gate_y)
            gate_right = (self.x + self.tube_width // 2, self.gate_y)
            pygame.draw.line(surface, gate_color, gate_left, gate_right, 8)

        # Draw tube vertical walls
        pygame.draw.line(
            surface, wall_color, self.tube_left_top, self.tube_left_bottom, wall_thickness
        )
        pygame.draw.line(
            surface,
            wall_color,
            self.tube_right_top,
            self.tube_right_bottom,
            wall_thickness,
        )

        # Draw tube bottom (closed)
        pygame.draw.line(
            surface,
            wall_color,
            self.tube_left_bottom,
            self.tube_right_bottom,
            wall_thickness,
        )


class PhysicsSimulation:
    """Manages physics simulation for multiple balls"""

    def __init__(self, funnel: Funnel):
        self.balls: List[Ball] = []
        self.funnel = funnel
        self.gravity = 0.3
        self.friction = 0.98
        self.restitution = 0.2  # Bounciness (0 = no bounce, 1 = perfect bounce)
        self.damping = 0.95  # Velocity damping after collision

    def add_ball(self, ball: Ball):
        """Add a ball to the simulation"""
        self.balls.append(ball)

    def clear_balls(self):
        """Remove all balls"""
        self.balls.clear()

    def check_ball_collision(self, ball1: Ball, ball2: Ball) -> bool:
        """Check and resolve collision between two balls"""
        dx = ball2.x - ball1.x
        dy = ball2.y - ball1.y
        distance = math.sqrt(dx * dx + dy * dy)
        min_distance = ball1.radius + ball2.radius

        if distance < min_distance and distance > 0.1:
            # Normalize collision vector
            nx = dx / distance
            ny = dy / distance

            # Separate balls more aggressively to prevent overlap
            overlap = min_distance - distance
            separation = overlap * 0.52  # Slightly more than half for stability
            
            ball1.x -= nx * separation
            ball1.y -= ny * separation
            ball2.x += nx * separation
            ball2.y += ny * separation

            # Calculate relative velocity
            dvx = ball2.vx - ball1.vx
            dvy = ball2.vy - ball1.vy

            # Calculate relative velocity in collision normal direction
            dot_product = dvx * nx + dvy * ny

            # Don't resolve if velocities are separating
            if dot_product > 0:
                return True

            # Calculate impulse with mass consideration
            total_mass = ball1.mass + ball2.mass
            impulse_magnitude = -(1 + self.restitution) * dot_product / total_mass

            # Apply impulse to both balls
            ball1.vx -= impulse_magnitude * ball2.mass * nx
            ball1.vy -= impulse_magnitude * ball2.mass * ny
            ball2.vx += impulse_magnitude * ball1.mass * nx
            ball2.vy += impulse_magnitude * ball1.mass * ny
            
            # Apply damping to reduce energy
            ball1.vx *= self.damping
            ball1.vy *= self.damping
            ball2.vx *= self.damping
            ball2.vy *= self.damping

            return True

        return False

    def update(self):
        """Update physics simulation with sub-stepping for stability"""
        sub_steps = 4  # Multiple small steps for better accuracy
        
        for _ in range(sub_steps):
            # Update each ball
            for ball in self.balls:
                # Apply gravity
                ball.apply_gravity(self.gravity / sub_steps)

                # Apply friction
                ball.apply_friction(self.friction)

                # Update position with smaller timestep
                ball.update_position(1.0 / sub_steps)

                # Check funnel collision
                collision, nx, ny = self.funnel.check_collision(ball)
                if collision and (nx != 0 or ny != 0):
                    # Reflect velocity based on normal
                    dot = ball.vx * nx + ball.vy * ny
                    if dot < 0:  # Only reflect if moving towards wall
                        ball.vx -= (1 + self.restitution) * dot * nx
                        ball.vy -= (1 + self.restitution) * dot * ny
                        
                        # Apply damping on collision
                        ball.vx *= self.damping
                        ball.vy *= self.damping

            # Check ball-to-ball collisions multiple times per frame
            for _ in range(2):  # Multiple collision passes for stability
                for i in range(len(self.balls)):
                    for j in range(i + 1, len(self.balls)):
                        self.check_ball_collision(self.balls[i], self.balls[j])

    def draw(self, surface: pygame.Surface):
        """Draw the simulation"""
        # Draw funnel
        self.funnel.draw(surface)

        # Draw balls
        for ball in self.balls:
            ball.draw(surface)

