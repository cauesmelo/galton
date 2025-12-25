import pygame


class Box:
    """A simple box/rectangle UI element for drawing borders and filled areas"""

    def __init__(
        self,
        rect: pygame.Rect,
        bg_color=(50, 50, 50),
        border_color=(255, 255, 255),
        border_width=2,
        border_radius=0,
        fill=True,
    ):
        """
        Initialize a Box UI element

        Args:
            rect: pygame.Rect defining position and size
            bg_color: Background fill color (tuple RGB)
            border_color: Border outline color (tuple RGB)
            border_width: Width of the border (0 for no border)
            border_radius: Corner radius for rounded corners
            fill: Whether to fill the box with bg_color
        """
        self.rect = rect
        self.bg_color = bg_color
        self.border_color = border_color
        self.border_width = border_width
        self.border_radius = border_radius
        self.fill = fill

    def draw(self, surface: pygame.Surface):
        """Draw the box on the given surface"""
        # Draw filled box
        if self.fill:
            pygame.draw.rect(
                surface, self.bg_color, self.rect, border_radius=self.border_radius
            )

        # Draw border
        if self.border_width > 0:
            pygame.draw.rect(
                surface,
                self.border_color,
                self.rect,
                width=self.border_width,
                border_radius=self.border_radius,
            )

    def set_position(self, x: int, y: int):
        """Update the box position"""
        self.rect.x = x
        self.rect.y = y

    def set_size(self, width: int, height: int):
        """Update the box size"""
        self.rect.width = width
        self.rect.height = height

    def contains_point(self, pos: tuple[int, int]) -> bool:
        """Check if a point is inside the box"""
        return self.rect.collidepoint(pos)
