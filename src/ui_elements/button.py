import pygame


class Button:
    def __init__(
        self,
        rect: pygame.Rect,
        text: str,
        font: pygame.font.Font,
        on_click,
        bg_color=(70, 70, 70),
        hover_color=(100, 100, 100),
        pressed_color=(50, 50, 50),
        text_color=(255, 255, 255),
    ):
        self.rect = rect
        self.text = text
        self.font = font
        self.on_click = on_click

        self.bg_color = bg_color
        self.hover_color = hover_color
        self.pressed_color = pressed_color
        self.text_color = text_color

        self._hovered = False
        self._pressed = False

        self._render_text()

    def _render_text(self):
        self.text_surface = self.font.render(self.text, True, self.text_color)
        self.text_rect = self.text_surface.get_rect(center=self.rect.center)

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.MOUSEMOTION:
            self._hovered = self.rect.collidepoint(event.pos)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._hovered:
                self._pressed = True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._pressed and self._hovered:
                self.on_click()
            self._pressed = False

    def draw(self, surface: pygame.Surface):
        if self._pressed:
            color = self.pressed_color
        elif self._hovered:
            color = self.hover_color
        else:
            color = self.bg_color

        pygame.draw.rect(surface, color, self.rect, border_radius=6)
        surface.blit(self.text_surface, self.text_rect)
