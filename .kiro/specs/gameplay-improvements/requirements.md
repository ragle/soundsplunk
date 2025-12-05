# Requirements Document

## Introduction

This specification addresses critical gameplay issues in Soundsplunk that make the game unenjoyable. The current beat-based vertical thrust mechanic is broken - only rapid key spamming produces upward movement, and attempting to hit thrust on beat is essentially impossible. Additionally, the forward momentum constraint (staying ahead of playhead) is broken - players can still get far ahead of the playhead. This spec introduces graduated thrust scaling based on beat timing, danger-zone boost mechanics near walls, and fixes to the forward momentum constraint to create a playable, enjoyable rhythm-based cave runner.

## Glossary

- **Beat Window**: The time window (in milliseconds) around a detected beat where thrust is considered "on beat" and receives full power (default: 100ms)
- **Beat Drift Window**: The extended time window after the beat window where thrust still applies but at reduced power, scaling linearly from 100% to 0%
- **Graduated Thrust**: A thrust system where power scales linearly based on timing accuracy relative to beats
- **Proximity Boost Zone**: A configurable distance from ceiling or floor where the player receives bonus thrust to help avoid collisions
- **Proximity Boost Multiplier**: Additional thrust multiplier applied when player is in the proximity boost zone
- **Playhead**: The vertical line representing current audio playback position that the player must stay ahead of
- **Lead Distance Cap**: The maximum distance (in screen percentage) the player can travel ahead of the playhead

## Requirements

### Requirement 1

**User Story:** As a player, I want vertical thrust to feel responsive with timing-based rewards, so that I can control my character while being rewarded for good rhythm.

#### Acceptance Criteria

1. WHEN a player applies vertical thrust within the beat window of a detected beat THEN the Thrust_System SHALL apply 100% of the configured thrust force
2. WHEN a player applies vertical thrust after the beat window but within the beat drift window THEN the Thrust_System SHALL apply thrust scaled linearly from 100% down to 0% based on timing position within the drift window
3. WHEN a player applies vertical thrust outside both the beat window and beat drift window THEN the Thrust_System SHALL apply 0% thrust (no vertical movement)
4. WHEN the beat window slider is adjusted in developer mode THEN the Thrust_System SHALL immediately use the new threshold value for beat detection
5. WHEN the beat drift window slider is adjusted in developer mode THEN the Thrust_System SHALL immediately use the new drift value for thrust scaling calculations

### Requirement 2

**User Story:** As a player, I want extra thrust when I'm about to crash into the ceiling or floor, so that near-misses feel exciting rather than frustrating.

#### Acceptance Criteria

1. WHEN the player's hitbox is within the proximity boost zone distance of the ceiling THEN the Thrust_System SHALL multiply downward thrust by the proximity boost multiplier
2. WHEN the player's hitbox is within the proximity boost zone distance of the floor THEN the Thrust_System SHALL multiply upward thrust by the proximity boost multiplier
3. WHEN the proximity boost zone slider is adjusted in developer mode THEN the Game_System SHALL immediately use the new distance value
4. WHEN the proximity boost multiplier slider is adjusted in developer mode THEN the Thrust_System SHALL immediately use the new boost multiplier

### Requirement 3

**User Story:** As a player, I want to be prevented from getting too far ahead of the playhead, so that gameplay maintains tension and the rhythm mechanic stays relevant.

#### Acceptance Criteria

1. WHEN the player's screen position exceeds the lead distance cap ahead of the playhead THEN the Forward_Momentum_System SHALL hard-cap horizontal velocity to match playhead speed exactly
2. WHEN the player is within the lead distance cap ahead of the playhead THEN the Forward_Momentum_System SHALL allow normal horizontal movement up to the configured max speed multiplier
3. WHEN the lead distance cap is adjusted in developer mode THEN the Forward_Momentum_System SHALL immediately use the new distance value

### Requirement 4

**User Story:** As a developer, I want all new gameplay parameters exposed in developer mode, so that I can tune the game feel in real-time.

#### Acceptance Criteria

1. WHEN developer mode is enabled THEN the Developer_Mode_UI SHALL display sliders for: beat window, beat drift window, proximity boost zone, and proximity boost multiplier
2. WHEN any gameplay slider value changes THEN the Developer_Mode_System SHALL persist the new value to the configuration file on game exit
3. WHEN the game loads THEN the Game_System SHALL use the saved configuration values for all parameters
