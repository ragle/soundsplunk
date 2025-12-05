"""
Player character with jetpack physics for Soundsplunk game.
"""
import pygame
from typing import Tuple


class Player:
    """
    Represents the player character with position, velocity, and sprite.
    
    Attributes:
        position: Current (x, y) position in pixels
        velocity: Current (vx, vy) velocity in pixels/second
        sprite: Character image surface
        hitbox: Collision detection rectangle
    """
    
    def __init__(self, sprite_path: str, initial_position: Tuple[float, float],
                 thrust_force: float = 1200.0, deceleration: float = 0.85,
                 max_speed_multiplier: float = 1.02, playhead_speed: float = 100.0,
                 sprite_size: Tuple[int, int] = (48, 48), gravity: float = 800.0):
        """
        Initialize the player character.
        
        Args:
            sprite_path: Path to the character sprite image
            initial_position: Starting (x, y) position
            thrust_force: Acceleration applied when thrust is active (pixels/second^2)
            deceleration: Deceleration factor applied each frame (0-1) for horizontal movement
            max_speed_multiplier: Maximum horizontal speed as multiplier of playhead speed
            playhead_speed: Speed of the playhead in pixels/second
            sprite_size: Target size to scale sprite to (width, height)
            gravity: Downward acceleration in pixels/second^2
        """
        # Load and prepare sprite - scale it down to reasonable size
        original_sprite = pygame.image.load(sprite_path).convert_alpha()
        self.sprite = pygame.transform.scale(original_sprite, sprite_size)
        
        # Position and velocity (position is CENTER of sprite)
        self.position = list(initial_position)  # [x, y] as floats
        self.velocity = [0.0, 0.0]  # [vx, vy] in pixels/second
        
        # Physics parameters
        self.thrust_force = thrust_force
        self.deceleration = deceleration  # Air resistance for horizontal movement
        self.max_horizontal_speed = playhead_speed * max_speed_multiplier
        self.gravity = gravity  # Constant downward acceleration
        
        # Hitbox for collision detection
        self._update_hitbox()
    
    def _update_hitbox(self) -> None:
        """Update the hitbox based on current position and sprite size."""
        sprite_rect = self.sprite.get_rect()
        # Position is the CENTER of the sprite, so offset by half width/height
        self.hitbox = pygame.Rect(
            int(self.position[0] - sprite_rect.width / 2),
            int(self.position[1] - sprite_rect.height / 2),
            sprite_rect.width,
            sprite_rect.height
        )
    
    def apply_thrust(self, direction: str, beat_multiplier: float = 1.0, 
                     proximity_boost: float = 1.0, dt: float = 0.016) -> None:
        """
        Apply thrust in the specified direction with graduated scaling.
        
        Vertical thrust (up/down) is scaled by beat_multiplier (0.0 to 1.0) based on
        timing relative to detected beats. Proximity boost provides additional thrust
        when near walls (up when near floor, down when near ceiling).
        
        Horizontal thrust (left/right) always applies at full power.
        
        Args:
            direction: One of 'up', 'down', 'left', 'right'
            beat_multiplier: Thrust multiplier from beat timing (0.0 to 1.0)
            proximity_boost: Additional multiplier when near walls (>= 1.0)
            dt: Time delta in seconds (default 0.016 for ~60 FPS)
        """
        # Calculate base acceleration for this frame
        base_acceleration = self.thrust_force * dt
        
        if direction == 'up':
            # Vertical thrust uses beat multiplier
            # Proximity boost applies when near floor (boosting upward)
            effective_multiplier = beat_multiplier * proximity_boost
            self.velocity[1] -= base_acceleration * effective_multiplier
        elif direction == 'down':
            # Vertical thrust uses beat multiplier
            # Proximity boost applies when near ceiling (boosting downward)
            effective_multiplier = beat_multiplier * proximity_boost
            self.velocity[1] += base_acceleration * effective_multiplier
        # Horizontal thrust always works at full power
        elif direction == 'left':
            self.velocity[0] -= base_acceleration
        elif direction == 'right':
            self.velocity[0] += base_acceleration
    
    def constrain_forward_momentum(self, playhead_x: float, camera_x: float, 
                                   screen_width: int, playhead_speed: float,
                                   lead_distance_cap: float = 0.33) -> None:
        """
        Constrain forward momentum when player exceeds lead distance cap.
        
        When the player's screen position exceeds the lead_distance_cap ahead of the playhead,
        their horizontal velocity is hard-capped to match the playhead speed exactly, and
        their position is clamped to not exceed the threshold. This prevents the player from
        getting too far ahead while maintaining smooth gameplay.
        
        Args:
            playhead_x: World X position of the playhead
            camera_x: World X position of the camera
            screen_width: Width of the screen in pixels
            playhead_speed: Speed of the playhead in pixels/second
            lead_distance_cap: Maximum distance ahead as fraction of screen width (0.0-1.0)
        """
        # Calculate player's screen position (relative to camera)
        player_screen_x = self.position[0] - camera_x
        
        # Calculate playhead's screen position (relative to camera)
        playhead_screen_x = playhead_x - camera_x
        
        # Calculate distance ahead of playhead in screen space
        distance_ahead = player_screen_x - playhead_screen_x
        
        # Calculate threshold in pixels
        threshold = screen_width * lead_distance_cap
        
        # If player exceeds threshold, hard-cap velocity to playhead speed
        if distance_ahead >= threshold:
            # Cap horizontal velocity to playhead speed (not max_horizontal_speed)
            if self.velocity[0] > playhead_speed:
                self.velocity[0] = playhead_speed
            
            # Also clamp position to not exceed threshold
            # Calculate max allowed world X position
            max_world_x = playhead_x + threshold
            if self.position[0] > max_world_x:
                self.position[0] = max_world_x
    
    def update(self, dt: float, playhead_x: float = None, camera_x: float = None, 
               screen_width: int = None, playhead_speed: float = None,
               lead_distance_cap: float = 0.33) -> None:
        """
        Update player position and apply physics.
        
        Args:
            dt: Time delta in seconds
            playhead_x: World X position of the playhead (optional, for momentum constraint)
            camera_x: World X position of the camera (optional, for momentum constraint)
            screen_width: Width of the screen in pixels (optional, for momentum constraint)
            playhead_speed: Speed of the playhead in pixels/second (optional, for momentum constraint)
            lead_distance_cap: Maximum distance ahead as fraction of screen width (0.0-1.0)
        """
        # Apply gravity (constant downward acceleration)
        self.velocity[1] += self.gravity * dt
        
        # Apply air resistance to horizontal movement only
        self.velocity[0] *= self.deceleration
        
        # Cap horizontal speed to max allowed (1.02x playhead speed)
        if self.velocity[0] > self.max_horizontal_speed:
            self.velocity[0] = self.max_horizontal_speed
        elif self.velocity[0] < -self.max_horizontal_speed:
            self.velocity[0] = -self.max_horizontal_speed
        
        # Apply forward momentum constraint if parameters provided
        if all(param is not None for param in [playhead_x, camera_x, screen_width, playhead_speed]):
            self.constrain_forward_momentum(playhead_x, camera_x, screen_width, playhead_speed, lead_distance_cap)
        
        # Update position based on velocity
        self.position[0] += self.velocity[0] * dt
        self.position[1] += self.velocity[1] * dt
        
        # Update hitbox to match new position
        self._update_hitbox()
    
    def get_hitbox(self) -> pygame.Rect:
        """
        Get the current collision rectangle.
        
        Returns:
            pygame.Rect representing the player's collision box
        """
        return self.hitbox
    
    def render(self, screen: pygame.Surface, camera_offset: float = 0.0) -> None:
        """
        Draw the player sprite to the screen.
        
        Args:
            screen: Pygame surface to draw on
            camera_offset: Horizontal camera offset for scrolling
        """
        # Center the sprite on the position
        sprite_rect = self.sprite.get_rect()
        render_x = int(self.position[0] - camera_offset - sprite_rect.width / 2)
        render_y = int(self.position[1] - sprite_rect.height / 2)
        screen.blit(self.sprite, (render_x, render_y))
