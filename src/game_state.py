"""
GameState module for managing game flow in Soundsplunk.

This module handles:
- Life points tracking
- Distance score calculation
- Playhead position and synchronization with audio
- Game status (playing, victory, game_over)
- Victory and game over condition checking
- Beat grid management for rhythm visualization and timing
"""

import bisect
from typing import Literal, List
from dataclasses import dataclass, field

GameStatus = Literal['playing', 'victory', 'game_over']


@dataclass
class BeatGrid:
    """
    Manages beat grid data for visualization and timing.
    
    The beat grid converts beat timestamps to cave X positions and provides
    efficient queries for timing evaluation and rendering.
    
    Attributes:
        beat_times: Beat timestamps in seconds (sorted)
        bpm: Detected tempo in beats per minute
        playhead_speed: Pixels per second for position conversion
    """
    beat_times: List[float] = field(default_factory=list)
    bpm: float = 120.0
    playhead_speed: float = 150.0
    
    def get_beat_x_positions(self) -> List[float]:
        """
        Convert beat times to cave X positions.
        
        Each beat time is multiplied by playhead_speed to get the
        corresponding X position in cave coordinates.
        
        Returns:
            List of X positions in pixels
            
        Requirements: 2.3
        """
        return [t * self.playhead_speed for t in self.beat_times]
    
    def get_nearest_beat_offset(self, song_time: float) -> float:
        """
        Get timing offset to nearest beat using binary search.
        
        Args:
            song_time: Current song time in seconds
            
        Returns:
            Offset in seconds (negative = before beat, positive = after beat).
            Returns float('inf') if beat_times is empty.
            
        Requirements: 3.1
        """
        if not self.beat_times:
            return float('inf')
        
        # Binary search for efficiency
        idx = bisect.bisect_left(self.beat_times, song_time)
        
        candidates = []
        # Check beat before current position
        if idx > 0:
            candidates.append(song_time - self.beat_times[idx - 1])
        # Check beat at or after current position
        if idx < len(self.beat_times):
            candidates.append(song_time - self.beat_times[idx])
        
        # Return offset with smallest absolute value (preserving sign)
        if not candidates:
            return float('inf')
        
        return min(candidates, key=abs)
    
    def get_visible_beat_positions(self, camera_x: float, viewport_width: int) -> List[float]:
        """
        Get screen X positions of beats visible in current viewport.
        
        Filters beats to those within the viewport (with small margin)
        and converts to screen coordinates.
        
        Args:
            camera_x: Current camera X position in cave coordinates
            viewport_width: Width of the viewport in pixels
            
        Returns:
            List of screen X positions for visible beats
            
        Requirements: 1.3, 1.4
        """
        visible = []
        margin = 10  # Small margin for beats just outside viewport
        
        for beat_x in self.get_beat_x_positions():
            screen_x = beat_x - camera_x
            if -margin <= screen_x <= viewport_width + margin:
                visible.append(screen_x)
        
        return visible


@dataclass
class GameConfig:
    """Configuration for game parameters."""
    screen_width: int = 1280
    screen_height: int = 720
    fps: int = 60
    initial_life: float = 100.0
    collision_damage: float = 10.0
    player_thrust: float = 1200.0  # Increased for rhythm-based thrust
    player_gravity: float = 800.0  # pixels/second^2 downward
    player_max_speed_multiplier: float = 1.065  # Player can move 6.5% faster than playhead
    cave_amplitude_scale: float = 320.0  # Max vertical offset from center (90% of 720/2)
    player_start_offset: float = 200.0  # pixels ahead of playhead at start
    viewport_width: int = 1280  # Width of visible cave portion
    beat_window: float = 0.1  # ±100ms window for "on beat" detection
    beat_drift_window: float = 0.2  # 200ms linear scaling zone after beat_window
    proximity_boost_zone: float = 50.0  # pixels from wall to trigger boost
    proximity_boost_multiplier: float = 1.5  # thrust multiplier in boost zone
    camera_player_offset: float = 400.0  # Keep player this many pixels from left edge
    cave_ceiling_color: list = None  # RGB color for cave ceiling (default: black)
    cave_floor_color: list = None  # RGB color for cave floor (default: black)
    shutdown_timeout: float = 2.0  # Maximum time in seconds for shutdown operations
    beat_marker_opacity: float = 0.4  # Opacity for beat grid markers (0.0-1.0)
    
    def __post_init__(self):
        """Initialize default values for list attributes."""
        if self.cave_ceiling_color is None:
            self.cave_ceiling_color = [0, 0, 0]
        if self.cave_floor_color is None:
            self.cave_floor_color = [0, 0, 0]


class GameState:
    """
    Manages overall game state, scoring, beat tracking, and game flow.
    
    Attributes:
        life_points: Current player health (starts at initial_life)
        distance_score: Distance traveled in pixels
        playhead_position: Current position in song (in pixels)
        game_status: Current game state ('playing', 'victory', 'game_over')
        audio_duration: Total song length in seconds
        beat_times: List of beat timings in seconds
        current_time: Current playback time in seconds
        camera_x: Camera position for viewport scrolling
    """
    
    def __init__(self, audio_duration: float, cave_width: int, 
                 beat_times: list[float] = None,
                 initial_life: float = None, collision_damage: float = None,
                 config: GameConfig = None,
                 beat_grid: BeatGrid = None):
        """
        Initialize game state.
        
        Args:
            audio_duration: Total duration of the audio track in seconds
            cave_width: Total width of the cave in pixels
            beat_times: List of beat timings in seconds (optional)
            initial_life: Starting life points (overrides config if provided)
            collision_damage: Damage per collision (overrides config if provided)
            config: Game configuration (uses defaults if None)
            beat_grid: BeatGrid instance for timing and visualization (optional)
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
        
        # Beat tracking
        self.beat_times = beat_times if beat_times is not None else []
        self.current_time = 0.0
        
        # Camera position for viewport scrolling
        self.camera_x = 0.0
        
        # Calculate playhead speed (pixels per second)
        # Playhead must traverse entire cave width during audio duration
        self.playhead_speed = cave_width / audio_duration if audio_duration > 0 else 0.0
        
        # Use provided BeatGrid or create one from beat_times and playhead_speed
        # BeatGrid provides efficient timing queries and position conversion
        # Requirements: 2.3, 3.1, 4.3
        if beat_grid is not None:
            self.beat_grid = beat_grid
            # Keep beat_times in sync
            self.beat_times = beat_grid.beat_times
        else:
            # Create default BeatGrid if none provided
            self.beat_grid = BeatGrid(
                beat_times=self.beat_times,
                bpm=120.0,  # Default BPM
                playhead_speed=self.playhead_speed
            )
    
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
        
        # Update current time
        if audio_position_ms is not None and audio_position_ms >= 0:
            # Sync with actual audio playback
            self.current_time = audio_position_ms / 1000.0
        else:
            # Fallback: advance time based on delta
            self.current_time += dt
        
        # Sync playhead with current time
        self.playhead_position = self.current_time * self.playhead_speed
        
        # Update camera to follow player
        self._update_camera(player_x)
        
        # Update distance score based on player position
        # Distance score represents how far the player has traveled
        if player_x > self.distance_score:
            self.distance_score = player_x
        
        # Check win/lose conditions
        self.check_victory()
        self.check_game_over()
    
    def _update_camera(self, player_x: float) -> None:
        """
        Update camera position to follow the player.
        
        The camera keeps the player visible within the viewport boundaries,
        positioned so the player has room to see ahead while keeping the
        playhead visible behind them.
        
        Args:
            player_x: Current X position of the player
        """
        # Position camera so player is offset from left edge
        # This gives the player visibility ahead while showing the playhead behind
        target_camera_x = player_x - self.config.camera_player_offset
        
        # Ensure camera doesn't go negative (at start of cave)
        self.camera_x = max(0.0, target_camera_x)
        
        # Optionally, prevent camera from going past end of cave
        max_camera_x = self.cave_width - self.config.viewport_width
        if max_camera_x > 0:
            self.camera_x = min(self.camera_x, max_camera_x)
    
    def is_on_beat(self, query_time: float = None) -> bool:
        """
        Check if the current time (or query time) is within an "on beat" window.
        
        An "on beat" window is defined as ±beat_window seconds around any detected beat.
        
        Args:
            query_time: Time to check in seconds (uses current_time if None)
        
        Returns:
            True if within beat window, False otherwise
        """
        time_to_check = query_time if query_time is not None else self.current_time
        
        # Check if time_to_check is within beat_window of any beat
        for beat_time in self.beat_times:
            time_diff = abs(time_to_check - beat_time)
            if time_diff <= self.config.beat_window:
                return True
        
        return False
    
    def get_beat_multiplier(self, query_time: float = None) -> float:
        """
        Calculate thrust multiplier based on proximity to nearest beat.
        
        Uses BeatGrid for accurate timing against the visual beat markers.
        This implements graduated thrust scaling:
        - Returns 1.0 if within beat_window of a beat (full thrust)
        - Returns linear scale from 1.0 to 0.0 if within beat_drift_window after beat_window
        - Returns 0.0 if outside both windows (no vertical thrust)
        
        Args:
            query_time: Time to check in seconds (uses current_time if None)
        
        Returns:
            Float between 0.0 and 1.0 representing thrust multiplier
        
        Requirements: 3.1, 3.3, 3.4, 3.5
        """
        time_to_check = query_time if query_time is not None else self.current_time
        
        # If no beat grid or no beats, return 0.0 (no vertical thrust possible)
        if not self.beat_grid or not self.beat_grid.beat_times:
            return 0.0
        
        # Get offset to nearest beat using BeatGrid's efficient binary search
        offset = self.beat_grid.get_nearest_beat_offset(time_to_check)
        abs_offset = abs(offset)
        
        # Within beat window - full thrust
        if abs_offset <= self.config.beat_window:
            return 1.0
        
        # Within drift window after beat - linear scaling from 1.0 to 0.0
        # Only consider positive offsets (after the beat has passed)
        if offset > 0 and abs_offset <= self.config.beat_window + self.config.beat_drift_window:
            # Calculate position within drift window
            drift_position = abs_offset - self.config.beat_window
            drift_ratio = drift_position / self.config.beat_drift_window
            return max(0.0, 1.0 - drift_ratio)
        
        return 0.0
    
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
    
    def set_beat_grid(self, beat_grid: BeatGrid) -> None:
        """
        Set the beat grid for timing and visualization.
        
        This allows updating the beat grid with actual detected BPM
        after audio processing is complete.
        
        Args:
            beat_grid: BeatGrid instance with beat times and BPM
            
        Requirements: 2.3, 4.3
        """
        self.beat_grid = beat_grid
        # Keep beat_times in sync for backward compatibility
        self.beat_times = beat_grid.beat_times
    
    def get_beat_grid(self) -> BeatGrid:
        """
        Get the current beat grid.
        
        Returns:
            BeatGrid instance for timing and visualization
        """
        return self.beat_grid
    
    def is_playing(self) -> bool:
        """Check if game is currently in playing state."""
        return self.game_status == 'playing'
    
    def is_victory(self) -> bool:
        """Check if game ended in victory."""
        return self.game_status == 'victory'
    
    def is_game_over(self) -> bool:
        """Check if game ended in game over."""
        return self.game_status == 'game_over'
    
    def get_player_start_position(self) -> tuple[float, float]:
        """
        Get the initial player position.
        
        Player starts close to the playhead (player_start_offset pixels ahead).
        
        Returns:
            Tuple of (x, y) position for player start
        """
        # Player starts ahead of playhead by the configured offset
        start_x = self.playhead_position + self.config.player_start_offset
        
        # Start at vertical center of screen
        start_y = self.config.screen_height / 2
        
        return (start_x, start_y)
    
    def get_camera_x(self) -> float:
        """
        Get the current camera X position.
        
        Returns:
            Camera X position in pixels
        """
        return self.camera_x
