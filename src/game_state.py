"""
GameState module for managing game flow in Soundsplunk.

This module handles:
- Life points tracking
- Distance score calculation
- Playhead position and synchronization with audio
- Game status (playing, victory, game_over)
- Victory and game over condition checking
"""

from typing import Literal
from dataclasses import dataclass

GameStatus = Literal['playing', 'victory', 'game_over']


@dataclass
class GameConfig:
    """Configuration for game parameters."""
    screen_width: int = 1280
    screen_height: int = 720
    fps: int = 60
    initial_life: float = 100.0
    collision_damage: float = 10.0
    player_thrust: float = 500.0
    player_max_speed_multiplier: float = 1.02
    cave_amplitude_scale: float = 320.0  # Max vertical offset from center (90% of 720/2)


class GameState:
    """
    Manages overall game state, scoring, and game flow.
    
    Attributes:
        life_points: Current player health (starts at initial_life)
        distance_score: Distance traveled in pixels
        playhead_position: Current position in song (in pixels)
        game_status: Current game state ('playing', 'victory', 'game_over')
        audio_duration: Total song length in seconds
    """
    
    def __init__(self, audio_duration: float, cave_width: int, 
                 initial_life: float = None, collision_damage: float = None,
                 config: GameConfig = None):
        """
        Initialize game state.
        
        Args:
            audio_duration: Total duration of the audio track in seconds
            cave_width: Total width of the cave in pixels
            initial_life: Starting life points (overrides config if provided)
            collision_damage: Damage per collision (overrides config if provided)
            config: Game configuration (uses defaults if None)
        """
        self.config = config or GameConfig()
        
        # Allow override of specific config values
        if initial_life is not None:
            self.config.initial_life = initial_life
        if collision_damage is not None:
            self.config.collision_damage = collision_damage
        
        # Game state attributes
        self.life_points = self.config.initial_life
        self.distance_score = 0.0
        self.playhead_position = 0.0
        self.game_status: GameStatus = 'playing'
        
        # Audio and cave parameters
        self.audio_duration = audio_duration
        self.cave_width = cave_width
        
        # Calculate playhead speed (pixels per second)
        # Playhead must traverse entire cave width during audio duration
        self.playhead_speed = cave_width / audio_duration if audio_duration > 0 else 0.0
    
    def update(self, dt: float, player_x: float, audio_position_ms: float = None) -> None:
        """
        Update game state for the current frame.
        
        Args:
            dt: Time delta in seconds since last update
            player_x: Current X position of the player
            audio_position_ms: Current audio playback position in milliseconds (optional)
        """
        if self.game_status != 'playing':
            return
        
        # Sync playhead with actual audio playback if available
        if audio_position_ms is not None and audio_position_ms >= 0:
            # Convert milliseconds to seconds, then to pixels
            audio_position_seconds = audio_position_ms / 1000.0
            self.playhead_position = audio_position_seconds * self.playhead_speed
        else:
            # Fallback: advance playhead based on time delta
            self.playhead_position += self.playhead_speed * dt
        
        # Update distance score based on player position
        # Distance score represents how far the player has traveled
        if player_x > self.distance_score:
            self.distance_score = player_x
        
        # Check win/lose conditions
        self.check_victory()
        self.check_game_over()
    
    def handle_collision(self, collision_type: str) -> None:
        """
        Handle a collision event by reducing life points.
        
        Args:
            collision_type: Type of collision ('ceiling', 'floor', 'playhead')
        """
        if self.game_status != 'playing':
            return
        
        # Reduce life points by collision damage amount
        if collision_type in ['ceiling', 'floor', 'playhead']:
            self.life_points -= self.config.collision_damage
            
            # Ensure life doesn't go below zero
            if self.life_points < 0:
                self.life_points = 0
    
    def check_victory(self) -> bool:
        """
        Check if the player has achieved victory.
        
        Victory occurs when:
        - Playhead has reached the end of the cave (song completed)
        - Life points are greater than zero
        
        Returns:
            True if victory condition met, False otherwise
        """
        if self.game_status != 'playing':
            return False
        
        # Check if playhead has reached the end and player still has life
        if self.playhead_position >= self.cave_width and self.life_points > 0:
            self.game_status = 'victory'
            return True
        
        return False
    
    def check_game_over(self) -> bool:
        """
        Check if the game is over due to life depletion.
        
        Game over occurs when:
        - Life points reach or fall below zero
        
        Returns:
            True if game over condition met, False otherwise
        """
        if self.game_status != 'playing':
            return False
        
        # Check if life has been depleted
        if self.life_points <= 0:
            self.game_status = 'game_over'
            return True
        
        return False
    
    def get_playhead_speed(self) -> float:
        """
        Get the playhead scroll speed in pixels per second.
        
        Returns:
            Playhead speed in pixels/second
        """
        return self.playhead_speed
    
    def is_playing(self) -> bool:
        """Check if game is currently in playing state."""
        return self.game_status == 'playing'
    
    def is_victory(self) -> bool:
        """Check if game ended in victory."""
        return self.game_status == 'victory'
    
    def is_game_over(self) -> bool:
        """Check if game ended in game over."""
        return self.game_status == 'game_over'
