# Playhead Synchronization - Visual Guide

## How It Works Now

```
Screen View (1280px wide):
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  [Playhead]    [Player]                                     │
│     │            🚀                                          │
│     │            │                                           │
│     │◄─ 200px ──►│◄────────── 400px ─────────►│            │
│     │            │                             │            │
│  (Start)    (Start Pos)                  (Camera Focus)     │
│                                                             │
└─────────────────────────────────────────────────────────────┘
     ▲                                          ▲
     │                                          │
  Playhead                              Left edge of screen
  Position                              (Camera X position)
```

## Camera Positioning

The camera is positioned so that:
- **Player is 400px from the left edge** (camera_player_offset)
- **Playhead is visible behind the player** (to the left)
- **Cave ahead is visible** (to the right)

Formula: `camera_x = player_x - 400`

## Speed Relationship

```
Playhead Speed:  150 px/s  ═══════════════════►
Player Max:      159.75 px/s ═══════════════════════►
                                    ▲
                                    │
                            6.5% faster (9.75 px/s advantage)
```

The player can move **6.5% faster** than the playhead, giving them the ability to:
- Stay ahead of the playhead
- Navigate obstacles
- Recover from collisions

## Timeline View

```
Time: 0s
┌────────────────────────────────────────────────────────────┐
│ [P]    🚀                                                   │
│  │      │                                                   │
│  │◄200px►│                                                  │
└────────────────────────────────────────────────────────────┘
  Playhead starts at 0, Player starts at 200px


Time: 10s (Playhead moved 1500px, Player moved ~1600px)
┌────────────────────────────────────────────────────────────┐
│                    [P]    🚀                                │
│                     │      │                                │
│                     │◄~200px►│                              │
└────────────────────────────────────────────────────────────┘
  Player maintains lead by using thrust


Time: 30s (Song ends, Playhead at 4500px)
┌────────────────────────────────────────────────────────────┐
│                                        [P]    🚀  [END]     │
│                                         │      │     │      │
│                                         │◄~200px►│   │      │
└────────────────────────────────────────────────────────────┘
  Victory! Player stayed ahead of playhead
```

## Cave Width Calculation

For any song:
```
Cave Width = Target Playhead Speed × Song Duration
           = 150 px/s × duration

Examples:
- 30 second song: 150 × 30 = 4,500 pixels
- 60 second song: 150 × 60 = 9,000 pixels
- 180 second song: 150 × 180 = 27,000 pixels
```

This ensures **consistent pacing** regardless of song length!

## Developer Mode Tuning

Use the sliders to adjust:

1. **Gravity** (0-2000): How fast player falls
2. **Thrust Force** (0-3000): How strong the jetpack is
3. **Deceleration** (0-1): Air resistance (0=none, 1=instant stop)
4. **Max Speed Mult** (1.0-1.5): How much faster than playhead
5. **Collision Damage** (0-50): Damage per hit
6. **Camera Offset** (100-800): Player distance from left edge
7. **Start Offset** (50-500): Starting distance from playhead

## Recommended Settings

**Easy Mode** (more forgiving):
- Target Playhead Speed: 120 px/s
- Max Speed Multiplier: 1.1 (10% faster)
- Thrust Force: 2000
- Gravity: 250

**Normal Mode** (current):
- Target Playhead Speed: 150 px/s
- Max Speed Multiplier: 1.065 (6.5% faster)
- Thrust Force: 1875
- Gravity: 310

**Hard Mode** (challenging):
- Target Playhead Speed: 180 px/s
- Max Speed Multiplier: 1.04 (4% faster)
- Thrust Force: 1500
- Gravity: 400
