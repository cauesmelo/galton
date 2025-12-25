import pygame


class Label:
    """A text label UI element that displays centered text"""

    def __init__(
        self,
        rect: pygame.Rect,
        text: str,
        font: pygame.font.Font,
        text_color=(255, 255, 255),
        bg_color=None,
        border_color=None,
        border_width=0,
        border_radius=0,
    ):
        """
        Initialize a Label UI element

        Args:
            rect: pygame.Rect defining position and size bounds
            text: Text to display
            font: pygame.font.Font object for rendering
            text_color: Color of the text (tuple RGB)
            bg_color: Background color (None for transparent)
            border_color: Border color (None for no border)
            border_width: Width of the border
            border_radius: Corner radius for rounded corners
        """
        self.rect = rect
        self.text = text
        self.font = font
        self.text_color = text_color
        self.bg_color = bg_color
        self.border_color = border_color
        self.border_width = border_width
        self.border_radius = border_radius

        self._render_text()

    def _render_text(self):
        """Render the text surface and center it within bounds"""
        self.text_surface = self.font.render(self.text, True, self.text_color)
        self.text_rect = self.text_surface.get_rect(center=self.rect.center)

    def set_text(self, text: str):
        """Update the label text"""
        self.text = text
        self._render_text()

    def set_color(self, color: tuple[int, int, int]):
        """Update the text color"""
        self.text_color = color
        self._render_text()

    def draw(self, surface: pygame.Surface):
        """Draw the label on the given surface"""
        # Draw background if specified
        if self.bg_color is not None:
            pygame.draw.rect(
                surface, self.bg_color, self.rect, border_radius=self.border_radius
            )

        # Draw border if specified
        if self.border_color is not None and self.border_width > 0:
            pygame.draw.rect(
                surface,
                self.border_color,
                self.rect,
                width=self.border_width,
                border_radius=self.border_radius,
            )

        # Draw text centered
        surface.blit(self.text_surface, self.text_rect)

    def set_position(self, x: int, y: int):
        """Update the label position"""
        self.rect.x = x
        self.rect.y = y
        self._render_text()

    def set_size(self, width: int, height: int):
        """Update the label size"""
        self.rect.width = width
        self.rect.height = height
        self._render_text()

