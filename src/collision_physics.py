"""
CollisionPhysics module for handling collision response in Soundsplunk.

This module handles:
- Resolving ceiling collisions (stop player at boundary, zero upward velocity)
- Resolving floor collisions (stop player at boundary, zero downward velocity)
- Allowing movement parallel to walls
- Preventing movement through walls
"""

import pygame
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.player import Player


class CollisionPhysics:
    """
    Handles collision response to prevent player from passing through walls.
    
    When a collision is detected, this class:
    - Stops the player at the collision boundary
    - Zeros out velocity perpendicular to the wall
    - Allows velocity parallel to the wall
    - Allows movement away from the wall
    """
    
    def __init__(self):
        """Initialize the collision physics handler."""
        pass
    
    def resolve_ceiling_collision(self, player: 'Player', ceiling_y: float) -> None:
        """
        Stop player at ceiling and prevent upward movement.
        
        Args:
            player: Player object to apply collision response to
            ceiling_y: Y coordinate of the ceiling boundary
        """
        # Get the sprite height to calculate where the top of the player should be
        sprite_height = player.sprite.get_height()
        
        # Position player so their top edge is at the ceiling
        # Player position is the center, so we need to offset by half the sprite height
        player.position[1] = ceiling_y + sprite_height / 2
        
        # Zero out upward velocity (negative Y velocity)
        # Only zero if moving upward, allow downward movement (away from ceiling)
        if player.velocity[1] < 0:
            player.velocity[1] = 0.0
        
        # Update hitbox to reflect new position
        player._update_hitbox()
    
    def resolve_floor_collision(self, player: 'Player', floor_y: float) -> None:
        """
        Stop player at floor and prevent downward movement.
        
        Args:
            player: Player object to apply collision response to
            floor_y: Y coordinate of the floor boundary
        """
        # Get the sprite height to calculate where the bottom of the player should be
        sprite_height = player.sprite.get_height()
        
        # Position player so their bottom edge is at the floor
        # Player position is the center, so we need to offset by half the sprite height
        player.position[1] = floor_y - sprite_height / 2
        
        # Zero out downward velocity (positive Y velocity)
        # Only zero if moving downward, allow upward movement (away from floor)
        if player.velocity[1] > 0:
            player.velocity[1] = 0.0
        
        # Update hitbox to reflect new position
        player._update_hitbox()
    
    def apply_collision_response(
        self,
        player: 'Player',
        collision_type: str,
        ceiling_y: float = None,
        floor_y: float = None
    ) -> None:
        """
        Generic collision resolution based on collision type.
        
        Args:
            player: Player object to apply collision response to
            collision_type: Type of collision ('ceiling', 'floor', 'playhead', 'none')
            ceiling_y: Y coordinate of ceiling (required for ceiling collision)
            floor_y: Y coordinate of floor (required for floor collision)
        """
        if collision_type == 'ceiling' and ceiling_y is not None:
            self.resolve_ceiling_collision(player, ceiling_y)
        elif collision_type == 'floor' and floor_y is not None:
            self.resolve_floor_collision(player, floor_y)
        # Playhead collision doesn't need physics response (just damage)
        # 'none' collision type does nothing
