"""
Renderer module for visual output in Soundsplunk.

This module handles all rendering operations:
- Cave ceiling and floor polygons with configurable color (default: black)
- Colored background fill between ceiling and floor using spectrum colors
- Player character sprite
- Playhead vertical line marker
- UI elements (life points and distance score)
- End screens (victory and game over)
"""

import pygame
from typing import Optional, List
from src.cave_geometry import CaveGeometry
from src.player import Player
from src.game_state import GameState, BeatGrid


# Beat grid visualization constants
BEAT_GRID_COLOR = (66, 90, 245)  # #425af5 - darkish blue
BEAT_MARKER_WIDTH = 2
DEFAULT_BEAT_OPACITY = 0.4


class Renderer:
    """
    Handles all visual rendering for the game.
    
    Renders:
    - Cave geometry (ceiling, floor, colored background)
    - Player character
    - Playhead marker
    - UI elements (life, score)
    - End screens (victory, game over)
    """
    
    def __init__(self, screen: pygame.Surface, cave_ceiling_color: tuple = (0, 0, 0), 
                 cave_floor_color: tuple = (0, 0, 0)):
        """
        Initialize the renderer.
        
        Args:
            screen: Pygame surface to render to
            cave_ceiling_color: RGB color tuple for cave ceiling (default: black)
            cave_floor_color: RGB color tuple for cave floor (default: black)
        """
        self.screen = screen
        self.screen_width = screen.get_width()
        self.screen_height = screen.get_height()
        
        # Initialize fonts for UI
        pygame.font.init()
        self.ui_font = pygame.font.Font(None, 36)
        self.title_font = pygame.font.Font(None, 72)
        self.subtitle_font = pygame.font.Font(None, 48)
        
        # Cave colors (configurable)
        self.cave_ceiling_color = cave_ceiling_color
        self.cave_floor_color = cave_floor_color
        
        # UI Colors
        self.BLACK = (0, 0, 0)
        self.WHITE = (255, 255, 255)
        self.RED = (255, 0, 0)
        self.GREEN = (0, 255, 0)
        self.PLAYHEAD_COLOR = (255, 255, 0)  # Yellow
    
    def render_cave(self, cave: CaveGeometry, camera_offset: float) -> None:
        """
        Draw cave ceiling, floor, and colored background.
        
        Args:
            cave: CaveGeometry object containing cave data
            camera_offset: Horizontal camera offset for scrolling
        """
        if not cave.ceiling_points or not cave.floor_points:
            return
        
        # Determine visible range based on camera offset
        start_x = max(0, int(camera_offset))
        end_x = min(cave.get_width(), int(camera_offset + self.screen_width))
        
        # Render colored background segments between ceiling and floor
        for x in range(start_x, end_x):
            screen_x = x - camera_offset
            
            if 0 <= screen_x < self.screen_width:
                ceiling_y = cave.get_ceiling_y(x)
                floor_y = cave.get_floor_y(x)
                color = cave.get_color(x)
                
                # Draw vertical line of colored background
                if floor_y > ceiling_y:
                    pygame.draw.line(
                        self.screen,
                        color,
                        (int(screen_x), int(ceiling_y)),
                        (int(screen_x), int(floor_y)),
                        1
                    )
        
        # Build ceiling polygon (gray area above the waveform)
        ceiling_polygon = []
        
        # Top edge of screen
        ceiling_polygon.append((0, 0))
        ceiling_polygon.append((self.screen_width, 0))
        
        # Ceiling curve (right to left)
        for x in range(end_x - 1, start_x - 1, -1):
            screen_x = x - camera_offset
            if 0 <= screen_x <= self.screen_width:
                ceiling_y = cave.get_ceiling_y(x)
                ceiling_polygon.append((int(screen_x), int(ceiling_y)))
        
        # Draw ceiling polygon
        if len(ceiling_polygon) >= 3:
            pygame.draw.polygon(self.screen, self.cave_ceiling_color, ceiling_polygon)
        
        # Build floor polygon (gray area below the waveform)
        floor_polygon = []
        
        # Floor curve (left to right)
        for x in range(start_x, end_x):
            screen_x = x - camera_offset
            if 0 <= screen_x <= self.screen_width:
                floor_y = cave.get_floor_y(x)
                floor_polygon.append((int(screen_x), int(floor_y)))
        
        # Bottom edge of screen
        floor_polygon.append((self.screen_width, self.screen_height))
        floor_polygon.append((0, self.screen_height))
        
        # Draw floor polygon
        if len(floor_polygon) >= 3:
            pygame.draw.polygon(self.screen, self.cave_floor_color, floor_polygon)
    
    def render_player(self, player: Player, camera_offset: float) -> None:
        """
        Draw the player character sprite.
        
        Args:
            player: Player object
            camera_offset: Horizontal camera offset for scrolling
        """
        player.render(self.screen, camera_offset)
    
    def render_playhead(self, playhead_position: float, camera_offset: float) -> None:
        """
        Draw the playhead vertical line marker.
        
        Args:
            playhead_position: Current playhead position in pixels
            camera_offset: Horizontal camera offset for scrolling
        """
        screen_x = int(playhead_position - camera_offset)
        
        # Only draw if playhead is visible on screen
        if 0 <= screen_x <= self.screen_width:
            pygame.draw.line(
                self.screen,
                self.PLAYHEAD_COLOR,
                (screen_x, 0),
                (screen_x, self.screen_height),
                3  # Line width
            )
    
    def render_beat_indicator(self, is_on_beat: bool) -> None:
        """
        Show visual feedback for beat timing.
        
        Displays a subtle visual indicator when the current time is within
        an "on beat" window, helping players time their thrust inputs.
        
        Args:
            is_on_beat: Whether current time is within a beat window
        """
        if is_on_beat:
            # Draw a subtle border flash around the screen edges
            border_color = (255, 255, 100)  # Bright yellow
            border_width = 5
            
            # Draw border rectangles on all four edges
            # Top border
            pygame.draw.rect(
                self.screen,
                border_color,
                pygame.Rect(0, 0, self.screen_width, border_width)
            )
            # Bottom border
            pygame.draw.rect(
                self.screen,
                border_color,
                pygame.Rect(0, self.screen_height - border_width, 
                           self.screen_width, border_width)
            )
            # Left border
            pygame.draw.rect(
                self.screen,
                border_color,
                pygame.Rect(0, 0, border_width, self.screen_height)
            )
            # Right border
            pygame.draw.rect(
                self.screen,
                border_color,
                pygame.Rect(self.screen_width - border_width, 0, 
                           border_width, self.screen_height)
            )
    
    def render_ui(self, life_points: float, distance_score: float) -> None:
        """
        Display life points and distance score on screen.
        
        Args:
            life_points: Current player life points
            distance_score: Current distance score
        """
        # Render life points (top-left)
        life_text = f"Life: {life_points:.0f}"
        life_surface = self.ui_font.render(life_text, True, self.WHITE)
        self.screen.blit(life_surface, (10, 10))
        
        # Render distance score (top-left, below life)
        score_text = f"Distance: {distance_score:.0f}"
        score_surface = self.ui_font.render(score_text, True, self.WHITE)
        self.screen.blit(score_surface, (10, 50))
    
    def render_end_screen(self, game_status: str, final_score: float, 
                         remaining_life: float) -> None:
        """
        Draw victory or game over screen with final statistics.
        
        Args:
            game_status: 'victory' or 'game_over'
            final_score: Final distance score
            remaining_life: Remaining life points
        """
        # Semi-transparent overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(200)
        overlay.fill(self.BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Determine title and color based on game status
        if game_status == 'victory':
            title_text = "VICTORY!"
            title_color = self.GREEN
        else:  # game_over
            title_text = "GAME OVER"
            title_color = self.RED
        
        # Render title
        title_surface = self.title_font.render(title_text, True, title_color)
        title_rect = title_surface.get_rect(center=(self.screen_width // 2, 
                                                     self.screen_height // 3))
        self.screen.blit(title_surface, title_rect)
        
        # Render final score
        score_text = f"Final Distance: {final_score:.0f}"
        score_surface = self.subtitle_font.render(score_text, True, self.WHITE)
        score_rect = score_surface.get_rect(center=(self.screen_width // 2,
                                                     self.screen_height // 2))
        self.screen.blit(score_surface, score_rect)
        
        # Render remaining life
        life_text = f"Remaining Life: {remaining_life:.0f}"
        life_surface = self.subtitle_font.render(life_text, True, self.WHITE)
        life_rect = life_surface.get_rect(center=(self.screen_width // 2,
                                                   self.screen_height // 2 + 60))
        self.screen.blit(life_surface, life_rect)
        
        # Render instruction to continue
        instruction_text = "Press SPACE to continue"
        instruction_surface = self.ui_font.render(instruction_text, True, self.WHITE)
        instruction_rect = instruction_surface.get_rect(
            center=(self.screen_width // 2, self.screen_height * 2 // 3)
        )
        self.screen.blit(instruction_surface, instruction_rect)
    
    def render_beat_grid(self, beat_grid: BeatGrid, camera_offset: float,
                         cave: CaveGeometry, opacity: float = DEFAULT_BEAT_OPACITY) -> None:
        """
        Render beat markers as vertical lines on the cave.
        
        Beat markers are semi-transparent vertical lines that span from
        ceiling to floor at each beat position, helping players anticipate
        when to thrust.
        
        Args:
            beat_grid: BeatGrid instance with beat positions
            camera_offset: Current camera X position
            cave: CaveGeometry for ceiling/floor Y values
            opacity: Marker opacity (0.0 to 1.0)
            
        Requirements: 1.1, 1.2, 1.3
        """
        if not beat_grid or not beat_grid.beat_times:
            return
        
        # Create semi-transparent surface for beat markers (alpha blending)
        beat_surface = pygame.Surface(
            (self.screen_width, self.screen_height),
            pygame.SRCALPHA
        )
        
        # Calculate color with alpha
        alpha = int(255 * max(0.0, min(1.0, opacity)))
        color_with_alpha = (*BEAT_GRID_COLOR, alpha)
        
        # Get visible beat positions (screen coordinates)
        visible_positions = beat_grid.get_visible_beat_positions(
            camera_offset, self.screen_width
        )
        
        for screen_x in visible_positions:
            # Convert screen X back to cave X for ceiling/floor lookup
            cave_x = screen_x + camera_offset
            
            # Get ceiling and floor Y at this position
            ceiling_y = cave.get_ceiling_y(int(cave_x))
            floor_y = cave.get_floor_y(int(cave_x))
            
            # Draw vertical line from ceiling to floor
            if floor_y > ceiling_y:
                pygame.draw.line(
                    beat_surface,
                    color_with_alpha,
                    (int(screen_x), int(ceiling_y)),
                    (int(screen_x), int(floor_y)),
                    BEAT_MARKER_WIDTH
                )
        
        # Blit the semi-transparent surface onto the main screen
        self.screen.blit(beat_surface, (0, 0))
    
    def render_border(self, opacity: float = DEFAULT_BEAT_OPACITY) -> None:
        """
        Render border around screen edges in beat grid color.
        
        Creates a cohesive DJ-software aesthetic by drawing a border
        on all four edges of the screen using the same color as beat markers.
        
        Args:
            opacity: Border opacity (0.0 to 1.0)
            
        Requirements: 1.5
        """
        # Create semi-transparent surface for border (alpha blending)
        border_surface = pygame.Surface(
            (self.screen_width, self.screen_height),
            pygame.SRCALPHA
        )
        
        # Calculate color with alpha
        alpha = int(255 * max(0.0, min(1.0, opacity)))
        color_with_alpha = (*BEAT_GRID_COLOR, alpha)
        
        # Draw border rectangle on all four edges
        # Using pygame.draw.rect with width parameter draws only the outline
        pygame.draw.rect(
            border_surface,
            color_with_alpha,
            (0, 0, self.screen_width, self.screen_height),
            BEAT_MARKER_WIDTH
        )
        
        # Blit the semi-transparent surface onto the main screen
        self.screen.blit(border_surface, (0, 0))
    
    def clear_screen(self) -> None:
        """Clear the screen with black background."""
        self.screen.fill(self.BLACK)
