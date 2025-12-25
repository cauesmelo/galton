"""UI Manager - Handles all UI elements and their interactions"""

import pygame
from typing import List, Optional
from src.ui_elements import Box, Button, Label


class UIManager:
    """Manages UI elements, handles events, and renders UI"""

    def __init__(self):
        self.elements: List[Box | Button | Label] = []
        self.interactive_elements: List[Button] = []

    def add_element(self, element: Box | Button | Label):
        """Add a UI element to be managed"""
        self.elements.append(element)

        # Track interactive elements separately for event handling
        if isinstance(element, Button):
            self.interactive_elements.append(element)

    def remove_element(self, element: Box | Button | Label):
        """Remove a UI element"""
        if element in self.elements:
            self.elements.remove(element)
        if isinstance(element, Button) and element in self.interactive_elements:
            self.interactive_elements.remove(element)

    def clear(self):
        """Remove all UI elements"""
        self.elements.clear()
        self.interactive_elements.clear()

    def handle_event(self, event: pygame.event.Event):
        """Handle events for interactive elements"""
        for element in self.interactive_elements:
            element.handle_event(event)

    def update(self):
        """Update UI elements (if needed for animations, etc.)"""
        # Can be extended for animated UI elements
        pass

    def draw(self, surface: pygame.Surface):
        """Draw all UI elements in order"""
        for element in self.elements:
            element.draw(surface)

    def get_element_at_position(
        self, pos: tuple[int, int]
    ) -> Optional[Box | Button | Label]:
        """Get the topmost UI element at the given position"""
        # Check in reverse order (topmost first)
        for element in reversed(self.elements):
            if hasattr(element, "rect") and element.rect.collidepoint(pos):
                return element
        return None


class UIBuilder:
    """Helper class to build common UI layouts"""

    @staticmethod
    def create_panel(
        x: int,
        y: int,
        width: int,
        height: int,
        bg_color=(50, 50, 50),
        border_color=(255, 255, 255),
        border_width=2,
        border_radius=5,
    ) -> Box:
        """Create a standard panel box"""
        return Box(
            rect=pygame.Rect(x, y, width, height),
            bg_color=bg_color,
            border_color=border_color,
            border_width=border_width,
            border_radius=border_radius,
        )

    @staticmethod
    def create_title(
        x: int,
        y: int,
        width: int,
        height: int,
        text: str,
        font_size: int = 48,
        text_color=(255, 255, 255),
    ) -> Label:
        """Create a title label"""
        font = pygame.font.Font(None, font_size)
        return Label(
            rect=pygame.Rect(x, y, width, height),
            text=text,
            font=font,
            text_color=text_color,
        )

    @staticmethod
    def create_button(
        x: int,
        y: int,
        width: int,
        height: int,
        text: str,
        on_click,
        font_size: int = 32,
    ) -> Button:
        """Create a standard button"""
        font = pygame.font.Font(None, font_size)
        return Button(
            rect=pygame.Rect(x, y, width, height),
            text=text,
            font=font,
            on_click=on_click,
        )

    @staticmethod
    def create_text_label(
        x: int,
        y: int,
        width: int,
        height: int,
        text: str,
        font_size: int = 24,
        text_color=(200, 200, 200),
    ) -> Label:
        """Create a standard text label"""
        font = pygame.font.Font(None, font_size)
        return Label(
            rect=pygame.Rect(x, y, width, height),
            text=text,
            font=font,
            text_color=text_color,
        )


class UILayer:
    """Represents a layer of UI (e.g., menu, HUD, dialog)"""

    def __init__(self, name: str):
        self.name = name
        self.manager = UIManager()
        self.visible = True
        self.active = True  # Whether it receives events

    def show(self):
        """Make this layer visible"""
        self.visible = True

    def hide(self):
        """Hide this layer"""
        self.visible = False

    def enable(self):
        """Enable event handling for this layer"""
        self.active = True

    def disable(self):
        """Disable event handling for this layer"""
        self.active = False

    def handle_event(self, event: pygame.event.Event):
        """Handle events if active"""
        if self.active:
            self.manager.handle_event(event)

    def update(self):
        """Update the layer"""
        if self.active:
            self.manager.update()

    def draw(self, surface: pygame.Surface):
        """Draw the layer if visible"""
        if self.visible:
            self.manager.draw(surface)


class UISystem:
    """Manages multiple UI layers"""

    def __init__(self):
        self.layers: dict[str, UILayer] = {}
        self.layer_order: List[str] = []  # Draw order (bottom to top)

    def add_layer(self, layer: UILayer, index: Optional[int] = None):
        """Add a UI layer"""
        self.layers[layer.name] = layer
        if index is not None:
            self.layer_order.insert(index, layer.name)
        else:
            self.layer_order.append(layer.name)

    def remove_layer(self, name: str):
        """Remove a UI layer"""
        if name in self.layers:
            del self.layers[name]
            self.layer_order.remove(name)

    def get_layer(self, name: str) -> Optional[UILayer]:
        """Get a layer by name"""
        return self.layers.get(name)

    def handle_event(self, event: pygame.event.Event):
        """Handle events for all active layers (top to bottom)"""
        for layer_name in reversed(self.layer_order):
            layer = self.layers[layer_name]
            if layer.active:
                layer.handle_event(event)

    def update(self):
        """Update all layers"""
        for layer_name in self.layer_order:
            self.layers[layer_name].update()

    def draw(self, surface: pygame.Surface):
        """Draw all visible layers in order"""
        for layer_name in self.layer_order:
            self.layers[layer_name].draw(surface)
