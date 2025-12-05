"""
CollisionDetector module for detecting collisions in Soundsplunk.

This module handles:
- Ceiling collision detection (player hitbox vs ceiling Y position)
- Floor collision detection (player hitbox vs floor Y position)
- Playhead collision detection (player X vs playhead X)
"""

import pygame
from typing import Optional, Literal

CollisionType = Literal['ceiling', 'floor', 'playhead', 'none']


class CollisionDetector:
    """
    Detects collisions between player and cave geometry or playhead.
    
    Collision types:
    - 'ceiling': Player hitbox intersects with cave ceiling
    - 'floor': Player hitbox intersects with cave floor
    - 'playhead': Playhead has overtaken the player
    - 'none': No collision detected
    """
    
    def __init__(self):
        """Initialize the collision detector."""
        pass
    
    def check_ceiling_collision(self, player_hitbox: pygame.Rect, ceiling_y: float) -> bool:
        """
        Check if player has collided with the cave ceiling.
        
        Args:
            player_hitbox: Player's collision rectangle
            ceiling_y: Y coordinate of the ceiling at player's X position
            
        Returns:
            True if collision detected, False otherwise
        """
        # Player collides with ceiling if the top of the hitbox is at or above ceiling_y
        return player_hitbox.top <= ceiling_y
    
    def check_floor_collision(self, player_hitbox: pygame.Rect, floor_y: float) -> bool:
        """
        Check if player has collided with the cave floor.
        
        Args:
            player_hitbox: Player's collision rectangle
            floor_y: Y coordinate of the floor at player's X position
            
        Returns:
            True if collision detected, False otherwise
        """
        # Player collides with floor if the bottom of the hitbox is at or below floor_y
        return player_hitbox.bottom >= floor_y
    
    def check_playhead_collision(self, player_x: float, playhead_x: float, player_hitbox: pygame.Rect = None) -> bool:
        """
        Check if playhead has overtaken the player.
        
        Args:
            player_x: Player's X position (center)
            playhead_x: Playhead's X position
            player_hitbox: Player's collision rectangle (optional, for more accurate collision)
            
        Returns:
            True if playhead has caught up to or passed the player, False otherwise
        """
        # If hitbox provided, use the left edge of the hitbox for more accurate collision
        # This prevents collision when player is ahead but hitbox extends backwards
        if player_hitbox:
            # Collision occurs when playhead reaches the left edge of the player's hitbox
            return playhead_x >= player_hitbox.left
        else:
            # Fallback: collision occurs when playhead reaches or passes player center
            return playhead_x >= player_x
    
    def check_all_collisions(
        self,
        player_hitbox: pygame.Rect,
        player_x: float,
        ceiling_y: float,
        floor_y: float,
        playhead_x: float
    ) -> CollisionType:
        """
        Check all collision types and return the first one detected.
        
        Priority order: ceiling, floor, playhead
        
        Args:
            player_hitbox: Player's collision rectangle
            player_x: Player's X position
            ceiling_y: Y coordinate of ceiling at player's position
            floor_y: Y coordinate of floor at player's position
            playhead_x: Playhead's X position
            
        Returns:
            CollisionType indicating which collision occurred, or 'none'
        """
        # Check ceiling first
        if self.check_ceiling_collision(player_hitbox, ceiling_y):
            return 'ceiling'
        
        # Check floor
        if self.check_floor_collision(player_hitbox, floor_y):
            return 'floor'
        
        # Check playhead (pass hitbox for more accurate collision)
        if self.check_playhead_collision(player_x, playhead_x, player_hitbox):
            return 'playhead'
        
        # No collision
        return 'none'
