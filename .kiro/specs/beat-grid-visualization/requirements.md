# Requirements Document

## Introduction

This specification addresses the core rhythm mechanic issues in Soundsplunk by replacing the unreliable onset-based beat detection with tempo-based beat tracking and adding visual beat grid markers. The current system detects energy changes (onsets) which don't align with human perception of rhythm. This spec introduces librosa-based tempo estimation to generate a predictable beat grid, visual beat markers overlaid on the cave, and proper timing calculation between player input and the beat grid based on song time synchronization.

**Critical Design Constraint:** The beat grid visualization must be perfectly synchronized with the timing system. Beat markers are positioned based on `beat_time × playhead_speed` to convert song time to cave X position. When the playhead passes over a beat marker, the song time must equal that beat's timestamp. The thrust timing evaluation uses the same beat times, ensuring visual and gameplay consistency.

## Glossary

- **Beat Grid**: A series of evenly-spaced beat markers generated from the song's detected tempo (BPM), representing the rhythmic pulse of the music
- **BPM (Beats Per Minute)**: The tempo of the song, indicating how many beats occur per minute
- **Beat Marker**: A visual vertical line rendered on the cave at each beat position, colored #425af5 (darkish blue) with transparency
- **Song Time**: The current playback position in the audio track, synchronized with pygame.mixer.music.get_pos()
- **Beat Time**: The timestamp (in seconds) of a specific beat in the beat grid
- **Input Timing Offset**: The temporal difference (in milliseconds) between when the player presses thrust and the nearest beat in the beat grid
- **Tempo Estimation**: The process of analyzing audio to determine its BPM using librosa's beat_track algorithm
- **Beat Window**: The time window (in milliseconds) around a beat where thrust receives full power (existing parameter)
- **Beat Drift Window**: The extended time window after beat_window where thrust scales linearly (existing parameter)

## Requirements

### Requirement 1

**User Story:** As a player, I want to see visual beat markers on the cave, so that I can anticipate when to thrust and learn the rhythm.

#### Acceptance Criteria

1. WHEN the game renders the cave THEN the Renderer SHALL display vertical beat markers at each beat position in the beat grid
2. WHEN rendering beat markers THEN the Renderer SHALL use color #425af5 (RGB: 66, 90, 245) with 40% opacity so the waveform remains visible
3. WHEN beat markers are within the visible viewport THEN the Renderer SHALL draw them as full-height vertical lines spanning from ceiling to floor
4. WHEN the camera scrolls THEN the beat markers SHALL move with the cave geometry maintaining their correct positions relative to song time
5. WHEN rendering the game border THEN the Renderer SHALL draw a border around all four edges of the screen using color #425af5 with the same line width as beat markers to create a cohesive beat grid aesthetic (similar to DJ software)

### Requirement 2

**User Story:** As a player, I want the beat grid to match the actual rhythm of the song, so that timing my thrust feels natural and predictable.

#### Acceptance Criteria

1. WHEN audio is loaded THEN the Audio_Processor SHALL use librosa's beat_track algorithm to estimate tempo and generate beat times
2. WHEN tempo estimation completes THEN the Audio_Processor SHALL return both the estimated BPM and an array of beat timestamps in seconds
3. WHEN beat times are generated THEN the Beat_Grid_System SHALL convert beat timestamps to cave X positions using the playhead speed
4. WHEN the song has variable tempo sections THEN the Audio_Processor SHALL use librosa's dynamic beat tracking to handle tempo changes

### Requirement 3

**User Story:** As a player, I want my thrust timing to be evaluated against the visual beat markers I see, so that the game feels fair and consistent.

#### Acceptance Criteria

1. WHEN a player applies vertical thrust THEN the Timing_System SHALL calculate the offset between current song time and the nearest beat time in the grid
2. WHEN calculating timing offset THEN the Timing_System SHALL use the actual audio playback position (song time) not frame-based time
3. WHEN the timing offset is within beat_window THEN the Thrust_System SHALL apply 100% thrust (existing graduated thrust behavior)
4. WHEN the timing offset is within beat_drift_window after beat_window THEN the Thrust_System SHALL apply scaled thrust (existing graduated thrust behavior)
5. WHEN the timing offset exceeds both windows THEN the Thrust_System SHALL apply 0% thrust (existing graduated thrust behavior)

### Requirement 4

**User Story:** As a developer, I want librosa integrated as a dependency, so that I can use professional-grade audio analysis for beat detection.

#### Acceptance Criteria

1. WHEN the project dependencies are installed THEN librosa SHALL be available for import
2. WHEN librosa is used for beat detection THEN the Audio_Processor SHALL gracefully handle songs where tempo detection fails by falling back to a default BPM
3. WHEN processing audio THEN the Audio_Processor SHALL cache beat grid data to avoid recomputation during gameplay

### Requirement 5

**User Story:** As a developer, I want beat grid parameters exposed in developer mode, so that I can tune the visual appearance and timing feel.

#### Acceptance Criteria

1. WHEN developer mode is enabled THEN the Developer_Mode_UI SHALL display a slider for beat marker opacity (range: 0.1 to 1.0)
2. WHEN developer mode is enabled THEN the Developer_Mode_UI SHALL display the detected BPM as a read-only value
3. WHEN beat marker opacity is adjusted THEN the Renderer SHALL immediately use the new opacity value

### Requirement 6

**User Story:** As a developer, I want the developer mode slider panel to be scrollable, so that I can access all parameters even when there are many sliders.

#### Acceptance Criteria

1. WHEN developer mode has more sliders than fit vertically THEN the Developer_Mode_UI SHALL enable mouse wheel scrolling over the slider panel
2. WHEN the user scrolls the mouse wheel over the slider panel THEN the Developer_Mode_UI SHALL scroll the visible sliders up or down
3. WHEN sliders are scrolled THEN the Developer_Mode_UI SHALL clip rendering to prevent sliders from drawing outside the panel bounds

