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
                 thrust_force: float = 500.0, deceleration: float = 0.85,
                 max_speed_multiplier: float = 1.02, playhead_speed: float = 100.0,
                 sprite_size: Tuple[int, int] = (48, 48)):
        """
        Initialize the player character.
        
        Args:
            sprite_path: Path to the character sprite image
            initial_position: Starting (x, y) position
            thrust_force: Acceleration applied when thrust is active (pixels/second^2)
            deceleration: Deceleration factor applied each frame (0-1)
            max_speed_multiplier: Maximum horizontal speed as multiplier of playhead speed
            playhead_speed: Speed of the playhead in pixels/second
            sprite_size: Target size to scale sprite to (width, height)
        """
        # Load and prepare sprite - scale it down to reasonable size
        original_sprite = pygame.image.load(sprite_path).convert_alpha()
        self.sprite = pygame.transform.scale(original_sprite, sprite_size)
        
        # Position and velocity (position is CENTER of sprite)
        self.position = list(initial_position)  # [x, y] as floats
        self.velocity = [0.0, 0.0]  # [vx, vy] in pixels/second
        
        # Physics parameters
        self.thrust_force = thrust_force
        self.deceleration = deceleration
        self.max_horizontal_speed = playhead_speed * max_speed_multiplier
        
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
    
    def apply_thrust(self, direction: str, dt: float) -> None:
        """
        Apply thrust in the specified direction.
        
        Args:
            direction: One of 'up', 'down', 'left', 'right'
            dt: Time delta in seconds
        """
        acceleration = self.thrust_force * dt
        
        if direction == 'up':
            self.velocity[1] -= acceleration
        elif direction == 'down':
            self.velocity[1] += acceleration
        elif direction == 'left':
            self.velocity[0] -= acceleration
        elif direction == 'right':
            self.velocity[0] += acceleration
    
    def update(self, dt: float) -> None:
        """
        Update player position and apply physics.
        
        Args:
            dt: Time delta in seconds
        """
        # Apply deceleration (simulates drag/friction)
        self.velocity[0] *= self.deceleration
        self.velocity[1] *= self.deceleration
        
        # Cap horizontal speed to max allowed (1.02x playhead speed)
        if self.velocity[0] > self.max_horizontal_speed:
            self.velocity[0] = self.max_horizontal_speed
        elif self.velocity[0] < -self.max_horizontal_speed:
            self.velocity[0] = -self.max_horizontal_speed
        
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
