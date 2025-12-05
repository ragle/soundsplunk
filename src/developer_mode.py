"""
Developer Mode module for real-time parameter tuning.

This module provides:
- Interactive sliders for physics parameters
- Real-time parameter updates during gameplay
- Config file save/load functionality
- Visual feedback for current parameter values
- Scrollable slider panel for many parameters
- Read-only BPM display
"""

import pygame
import json
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict


@dataclass
class SliderConfig:
    """Configuration for a single parameter slider."""
    name: str
    display_name: str
    value: float
    min_value: float
    max_value: float
    rect: Optional[pygame.Rect] = None
    dragging: bool = False


@dataclass
class ReadOnlyDisplay:
    """Configuration for a read-only display value (like BPM)."""
    name: str
    display_name: str
    value: float
    format_str: str = "{:.1f}"  # Format string for display


class DeveloperMode:
    """
    Developer mode interface for real-time parameter tuning.
    
    Provides interactive sliders for adjusting game physics parameters
    and saves/loads configuration to/from JSON file.
    """
    
    def __init__(self, enabled: bool = False, config_path: str = "game_config.json"):
        """
        Initialize developer mode.
        
        Args:
            enabled: Whether developer mode is active
            config_path: Path to JSON config file for saving/loading
        """
        self.enabled = enabled
        self.config_path = config_path
        self.sliders: List[SliderConfig] = []
        self.read_only_displays: List[ReadOnlyDisplay] = []
        
        # UI configuration
        self.slider_width = 200
        self.slider_height = 20
        self.slider_margin = 15
        self.slider_x_offset = 1050  # Right side of 1280px screen
        self.slider_y_start = 50
        self.slider_item_height = self.slider_height + self.slider_margin + 30  # Height per slider item
        
        # Scroll state (Requirements: 6.1)
        self.slider_scroll_offset = 0  # Current scroll position (in items)
        self.max_visible_sliders = 8  # Maximum sliders visible at once
        self.panel_height = 600  # Height of the slider panel area
        
        # Colors
        self.bg_color = (40, 40, 40, 200)  # Semi-transparent dark gray
        self.slider_bg_color = (60, 60, 60)
        self.slider_fill_color = (100, 200, 100)
        self.text_color = (255, 255, 255)
        self.handle_color = (150, 255, 150)
        self.scroll_indicator_color = (180, 180, 180)
        self.read_only_bg_color = (50, 50, 70)  # Slightly different for read-only
        
        # Font (will be initialized when pygame is ready)
        self.font = None
        self.small_font = None
        
        # Initialize sliders with default values
        self._initialize_sliders()
        self._initialize_read_only_displays()
    
    def _initialize_sliders(self) -> None:
        """Initialize slider configurations with default values."""
        self.sliders = [
            SliderConfig(
                name="gravity",
                display_name="Gravity",
                value=310.0,
                min_value=0.0,
                max_value=2000.0
            ),
            SliderConfig(
                name="thrust_force",
                display_name="Thrust Force",
                value=1875.0,
                min_value=0.0,
                max_value=3000.0
            ),
            SliderConfig(
                name="deceleration",
                display_name="Deceleration",
                value=0.85,
                min_value=0.0,
                max_value=1.0
            ),
            SliderConfig(
                name="max_speed_multiplier",
                display_name="Max Speed Mult",
                value=1.065,
                min_value=1.0,
                max_value=1.5
            ),
            SliderConfig(
                name="collision_damage",
                display_name="Collision Damage",
                value=10.0,
                min_value=0.0,
                max_value=50.0
            ),
            SliderConfig(
                name="camera_player_offset",
                display_name="Camera Offset",
                value=400.0,
                min_value=100.0,
                max_value=800.0
            ),
            SliderConfig(
                name="player_start_offset",
                display_name="Start Offset",
                value=200.0,
                min_value=50.0,
                max_value=500.0
            ),
            SliderConfig(
                name="beat_window",
                display_name="Beat Window",
                value=0.1,
                min_value=0.05,
                max_value=0.3
            ),
            SliderConfig(
                name="beat_drift_window",
                display_name="Beat Drift",
                value=0.2,
                min_value=0.1,
                max_value=0.5
            ),
            SliderConfig(
                name="proximity_boost_zone",
                display_name="Proximity Zone",
                value=50.0,
                min_value=20.0,
                max_value=150.0
            ),
            SliderConfig(
                name="proximity_boost_multiplier",
                display_name="Proximity Boost",
                value=1.5,
                min_value=1.0,
                max_value=3.0
            ),
            # Beat grid visualization slider (Requirements: 5.1, 5.3)
            SliderConfig(
                name="beat_marker_opacity",
                display_name="Beat Opacity",
                value=0.4,
                min_value=0.1,
                max_value=1.0
            )
        ]
        
        # Calculate slider rectangles
        self._update_slider_rects()
        
        # Calculate max visible sliders based on panel height
        self.max_visible_sliders = max(1, self.panel_height // self.slider_item_height)
    
    def _initialize_read_only_displays(self) -> None:
        """Initialize read-only display values (like BPM)."""
        # BPM display (Requirements: 5.2)
        self.read_only_displays = [
            ReadOnlyDisplay(
                name="bpm",
                display_name="Detected BPM",
                value=120.0,
                format_str="{:.1f}"
            )
        ]
    
    def _update_slider_rects(self) -> None:
        """Update slider rectangle positions based on scroll offset."""
        y_pos = self.slider_y_start
        for i, slider in enumerate(self.sliders):
            # Calculate position relative to scroll offset
            visible_index = i - self.slider_scroll_offset
            if 0 <= visible_index < self.max_visible_sliders:
                slider.rect = pygame.Rect(
                    self.slider_x_offset,
                    self.slider_y_start + visible_index * self.slider_item_height,
                    self.slider_width,
                    self.slider_height
                )
            else:
                # Slider is not visible, set rect to None
                slider.rect = None
    
    def initialize_fonts(self) -> None:
        """Initialize pygame fonts (call after pygame.init())."""
        try:
            self.font = pygame.font.Font(None, 24)
            self.small_font = pygame.font.Font(None, 18)
        except:
            self.font = pygame.font.SysFont('arial', 24)
            self.small_font = pygame.font.SysFont('arial', 18)
    
    def load_config(self) -> Dict[str, float]:
        """
        Load parameter values from JSON config file.
        
        Returns:
            Dictionary of parameter names to values
        """
        try:
            with open(self.config_path, 'r') as f:
                config_data = json.load(f)
                
                # Update slider values from config
                for slider in self.sliders:
                    if slider.name in config_data:
                        slider.value = config_data[slider.name]
                
                return config_data
        except FileNotFoundError:
            # Config file doesn't exist yet, use defaults
            return self.get_parameters()
        except json.JSONDecodeError as e:
            print(f"Warning: Could not parse config file: {e}")
            return self.get_parameters()
        except Exception as e:
            print(f"Warning: Error loading config: {e}")
            return self.get_parameters()
    
    def save_config(self) -> None:
        """Write current parameter values to JSON config file."""
        try:
            config_data = self.get_parameters()
            with open(self.config_path, 'w') as f:
                json.dump(config_data, f, indent=2)
            print(f"✓ Configuration saved to {self.config_path}")
        except Exception as e:
            print(f"✗ Error saving config: {e}")
    
    def get_parameters(self) -> Dict[str, float]:
        """
        Get current parameter values as a dictionary.
        
        Returns:
            Dictionary mapping parameter names to current values
        """
        return {slider.name: slider.value for slider in self.sliders}
    
    def get_parameter(self, param_name: str) -> float:
        """
        Get current value of a specific parameter.
        
        Args:
            param_name: Name of the parameter
            
        Returns:
            Current value of the parameter
        """
        for slider in self.sliders:
            if slider.name == param_name:
                return slider.value
        
        # Return a default if parameter not found
        return 0.0
    
    def set_parameter(self, param_name: str, value: float) -> None:
        """
        Set value of a specific parameter.
        
        Args:
            param_name: Name of the parameter
            value: New value for the parameter
        """
        for slider in self.sliders:
            if slider.name == param_name:
                slider.value = max(slider.min_value, min(value, slider.max_value))
                break
    
    def set_bpm(self, bpm: float) -> None:
        """
        Set the detected BPM value for display.
        
        This updates the read-only BPM display when new audio is loaded.
        
        Args:
            bpm: Detected BPM value
            
        Requirements: 5.2
        """
        for display in self.read_only_displays:
            if display.name == "bpm":
                display.value = bpm
                break
    
    def get_bpm(self) -> float:
        """
        Get the current BPM display value.
        
        Returns:
            Current BPM value
        """
        for display in self.read_only_displays:
            if display.name == "bpm":
                return display.value
        return 120.0  # Default
    
    def _is_over_slider_panel(self, mouse_pos: Tuple[int, int]) -> bool:
        """
        Check if mouse position is over the slider panel area.
        
        Args:
            mouse_pos: Current mouse position (x, y)
            
        Returns:
            True if mouse is over the slider panel
        """
        panel_rect = pygame.Rect(
            self.slider_x_offset - 10,
            self.slider_y_start - 30,
            self.slider_width + 20,
            self.panel_height + 60
        )
        return panel_rect.collidepoint(mouse_pos)
    
    def _get_max_scroll_offset(self) -> int:
        """
        Get the maximum valid scroll offset.
        
        Returns:
            Maximum scroll offset value
        """
        return max(0, len(self.sliders) - self.max_visible_sliders)
    
    def handle_scroll(self, mouse_pos: Tuple[int, int], scroll_delta: int) -> None:
        """
        Handle mouse wheel scroll events over the slider panel.
        
        Args:
            mouse_pos: Current mouse position (x, y)
            scroll_delta: Scroll amount (positive = up, negative = down)
            
        Requirements: 6.2
        """
        if not self.enabled:
            return
        
        # Only scroll if mouse is over slider panel
        if not self._is_over_slider_panel(mouse_pos):
            return
        
        # Update scroll offset within valid bounds
        # Scroll up (positive delta) decreases offset, scroll down increases
        new_offset = self.slider_scroll_offset - scroll_delta
        self.slider_scroll_offset = max(0, min(new_offset, self._get_max_scroll_offset()))
        
        # Update slider rectangles based on new scroll position
        self._update_slider_rects()
    
    def handle_slider_input(self, mouse_pos: Tuple[int, int], mouse_pressed: bool) -> None:
        """
        Process mouse interaction with sliders.
        
        Args:
            mouse_pos: Current mouse position (x, y)
            mouse_pressed: Whether mouse button is pressed
        """
        if not self.enabled:
            return
        
        for slider in self.sliders:
            if slider.rect is None:
                continue
            
            # Check if mouse is over slider
            if slider.rect.collidepoint(mouse_pos):
                if mouse_pressed:
                    slider.dragging = True
            
            # Update slider value if dragging
            if slider.dragging:
                if mouse_pressed:
                    # Calculate new value based on mouse position
                    relative_x = mouse_pos[0] - slider.rect.x
                    relative_x = max(0, min(relative_x, slider.rect.width))
                    
                    # Map to value range
                    ratio = relative_x / slider.rect.width
                    slider.value = slider.min_value + ratio * (slider.max_value - slider.min_value)
                else:
                    # Mouse released, stop dragging
                    slider.dragging = False
    
    def _render_scroll_indicator(self, screen: pygame.Surface, direction: str) -> None:
        """
        Render scroll indicator arrow.
        
        Args:
            screen: Pygame surface to draw on
            direction: 'up' or 'down'
        """
        arrow_x = self.slider_x_offset + self.slider_width // 2
        
        if direction == 'up':
            arrow_y = self.slider_y_start - 15
            # Draw up arrow (triangle pointing up)
            points = [
                (arrow_x, arrow_y - 5),
                (arrow_x - 8, arrow_y + 5),
                (arrow_x + 8, arrow_y + 5)
            ]
        else:  # down
            arrow_y = self.slider_y_start + self.max_visible_sliders * self.slider_item_height + 5
            # Draw down arrow (triangle pointing down)
            points = [
                (arrow_x, arrow_y + 5),
                (arrow_x - 8, arrow_y - 5),
                (arrow_x + 8, arrow_y - 5)
            ]
        
        pygame.draw.polygon(screen, self.scroll_indicator_color, points)
    
    def _render_read_only_displays(self, screen: pygame.Surface, y_offset: int) -> int:
        """
        Render read-only display values (like BPM).
        
        Args:
            screen: Pygame surface to draw on
            y_offset: Starting Y position for rendering
            
        Returns:
            Y position after rendering all displays
            
        Requirements: 5.2
        """
        y_pos = y_offset
        
        for display in self.read_only_displays:
            # Draw label
            label_text = self.small_font.render(display.display_name, True, self.text_color)
            screen.blit(label_text, (self.slider_x_offset, y_pos))
            
            # Draw value box
            value_rect = pygame.Rect(
                self.slider_x_offset,
                y_pos + 18,
                self.slider_width,
                self.slider_height
            )
            pygame.draw.rect(screen, self.read_only_bg_color, value_rect)
            
            # Draw value text centered in box
            value_str = display.format_str.format(display.value)
            value_text = self.font.render(value_str, True, self.text_color)
            text_x = value_rect.x + (value_rect.width - value_text.get_width()) // 2
            text_y = value_rect.y + (value_rect.height - value_text.get_height()) // 2
            screen.blit(value_text, (text_x, text_y))
            
            y_pos += self.slider_item_height
        
        return y_pos
    
    def render_sliders(self, screen: pygame.Surface) -> None:
        """
        Draw parameter sliders on screen with scroll support.
        
        Args:
            screen: Pygame surface to draw on
            
        Requirements: 6.3
        """
        if not self.enabled:
            return
        
        # Initialize fonts if not done yet
        if self.font is None:
            self.initialize_fonts()
        
        # Calculate panel dimensions
        visible_slider_count = min(len(self.sliders), self.max_visible_sliders)
        read_only_height = len(self.read_only_displays) * self.slider_item_height
        panel_content_height = visible_slider_count * self.slider_item_height + read_only_height + 60
        
        # Draw semi-transparent background panel
        panel_rect = pygame.Rect(
            self.slider_x_offset - 10,
            self.slider_y_start - 30,
            self.slider_width + 100,  # Extra width for min/max labels
            panel_content_height
        )
        
        # Create surface with alpha for transparency
        panel_surface = pygame.Surface((panel_rect.width, panel_rect.height), pygame.SRCALPHA)
        panel_surface.fill(self.bg_color)
        screen.blit(panel_surface, (panel_rect.x, panel_rect.y))
        
        # Draw title
        title_text = self.font.render("Developer Mode", True, self.text_color)
        screen.blit(title_text, (self.slider_x_offset, self.slider_y_start - 25))
        
        # Set up clipping rect for slider panel area (Requirements: 6.3)
        clip_rect = pygame.Rect(
            self.slider_x_offset - 5,
            self.slider_y_start,
            self.slider_width + 95,
            self.max_visible_sliders * self.slider_item_height
        )
        old_clip = screen.get_clip()
        screen.set_clip(clip_rect)
        
        # Draw visible sliders based on scroll offset
        for slider in self.sliders:
            if slider.rect is None:
                continue
            
            # Draw label
            label_text = self.small_font.render(slider.display_name, True, self.text_color)
            screen.blit(label_text, (slider.rect.x, slider.rect.y - 18))
            
            # Draw slider background
            pygame.draw.rect(screen, self.slider_bg_color, slider.rect)
            
            # Draw slider fill (current value)
            ratio = (slider.value - slider.min_value) / (slider.max_value - slider.min_value)
            fill_width = int(slider.rect.width * ratio)
            fill_rect = pygame.Rect(slider.rect.x, slider.rect.y, fill_width, slider.rect.height)
            pygame.draw.rect(screen, self.slider_fill_color, fill_rect)
            
            # Draw slider handle
            handle_x = slider.rect.x + fill_width
            handle_rect = pygame.Rect(handle_x - 3, slider.rect.y - 2, 6, slider.rect.height + 4)
            pygame.draw.rect(screen, self.handle_color, handle_rect)
            
            # Draw current value
            value_text = self.small_font.render(f"{slider.value:.2f}", True, self.text_color)
            screen.blit(value_text, (slider.rect.x, slider.rect.y + slider.rect.height + 2))
            
            # Draw min/max labels
            min_text = self.small_font.render(f"{slider.min_value:.1f}", True, (180, 180, 180))
            max_text = self.small_font.render(f"{slider.max_value:.1f}", True, (180, 180, 180))
            screen.blit(min_text, (slider.rect.x + slider.rect.width + 5, slider.rect.y + slider.rect.height + 2))
            screen.blit(max_text, (slider.rect.x + slider.rect.width + 50, slider.rect.y + slider.rect.height + 2))
        
        # Clear clipping
        screen.set_clip(old_clip)
        
        # Render scroll indicators if needed (Requirements: 6.3)
        if self.slider_scroll_offset > 0:
            self._render_scroll_indicator(screen, 'up')
        if self.slider_scroll_offset < self._get_max_scroll_offset():
            self._render_scroll_indicator(screen, 'down')
        
        # Render read-only displays below sliders (Requirements: 5.2)
        read_only_y = self.slider_y_start + self.max_visible_sliders * self.slider_item_height + 15
        self._render_read_only_displays(screen, read_only_y)
