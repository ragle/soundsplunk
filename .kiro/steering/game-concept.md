#  Game Concept

Gotcha, I see the disconnect. You’re not *deriving* the geometry directly in-engine from raw samples — you’re **using a pre-generated waveform as the cave shape**, then layering spectrum-based color on top of that.

Here’s a cleaned-up Markdown spec that matches that idea exactly.

---

# **Soundsplunk – Cave & Color Specification**

## **High-Level Concept**

**Soundsplunk** is a 2D, music-driven cave runner.

* The player loads a song.
* A **2D waveform** of that song is generated using an external or built-in waveform tool.
* That waveform is used as the **literal shape of the cave**.
* The player controls a jetpack cave explorer who must:

  * Stay ahead of the song’s playhead.
  * Avoid touching the cave ceiling, cave floor, or the playhead itself.

---

## **Cave Geometry – Using the Waveform as the Cave**

1. **Waveform Generation (Pre-Process)**

   * For each song, a **waveform visualization** is generated using an appropriate audio tool/library.
   * The result is a **single continuous curve over time**:

     * X-axis = time.
     * Y-axis = amplitude.

2. **Interpreting the Waveform as a Cave**

   * In the game, this waveform curve is imported as a **path**.
   * That path defines the **cave ceiling**.
   * The **cave floor** is created by mirroring or offsetting the same curve below a central baseline, e.g.:

     * Ceiling: `+amplitude` curve.
     * Floor: `-amplitude` curve or a scaled/offset variant.
   * Visually, the space between ceiling and floor forms a **tunnel** that runs along the X-axis.

3. **Silence / Low-Amplitude Sections**

   * When the waveform is near flat (silence or very low amplitude), the cave collapses into a **narrow central tunnel**.
   * These sections require **precise navigation** through a tight gap.

4. **Scrolling & Playhead**

   * The waveform-based cave scrolls from right to left at the same speed the song plays.
   * A **playhead marker** indicates the current time in the track.
   * The player character is positioned **ahead of the playhead** in the direction of travel.
   * If the playhead catches up to the character, that is treated as a **collision**.

---

## **Player, Life, and Collisions**

* The player controls a **jetpack explorer**:

  * Vertical and horizontal movement via w/up-arrow (up), d/right-arrow (right), a/left-arrow(left), d/down-arrow (down) using thrust.

* Collisions:
  * Hitting the **ceiling**.
  * Hitting the **floor**.
  * Letting the **playhead** overtake the character.
* Each collision causes a **fixed loss of life**.
* When life reaches zero, the run ends, even if the song isn’t finished.
* Horizontal movement (speed of horizontal thrust) should be constrained so that the player can only move 1-2% faster than the speed of playhead movement across the waveform.

---

## **Color System – Mapping Audio Spectrum to Waveform Segments**

The **background** of behind the 2-d waveform representation of the cave is black.
The **shape** of the cave comes from the waveform.
The **color** of the cave comes from the **frequency content** of the audio over time.
The **ceiling** of the cave is a grey area that wrapes the exterior of the waveform (forming the ceiling) 

### 1. Spectrum Analysis (Per Time Segment)

Separately from the waveform visualization:

* The song is analyzed in **small time windows** (frames) along the timeline.
* For each window, a **frequency spectrum** is computed (e.g., FFT).
* The spectrum is grouped into three bands:

  * **Bass**: ~20–250 Hz
  * **Mids**: ~250–4000 Hz
  * **Treble**: ~4 kHz+
* For each band, an **energy value** is calculated and normalized to [0, 1]:

  * `bassEnergy`
  * `midEnergy`
  * `trebleEnergy`

These band energies are stored as **metadata aligned with the waveform** along the X-axis (same time base).

### 2. Band → Color Mapping

At each X position (or at each segment between two waveform points):

```text
Red   = bassEnergy
Green = midEnergy
Blue  = trebleEnergy
```

* Optionally, overall brightness/saturation can be scaled by the **total** energy of all bands at that time.

### 3. Applying Color to the Cave

* The **region between the ceiling and floor** at a given X position is filled or tinted with the RGB color derived from that segment’s spectrum.
* As the player moves through the cave, the visuals change according to the music:

  * Bass-heavy sections → more red.
  * Mid-dominant sections (vocals, guitars) → more green.
  * Treble-heavy sections (hi-hats, cymbals, leads) → more blue.

**Key point:**

* The **waveform line itself** defines the cave geometry.
* The **frequency content** at that same point in time defines the **color** of the cave around that geometry.

### 4. Extremely critical instruction overriding 1,2,3

1,2,3 provide conceptual guidance. To the extent it is possible, use existing python sound analysis libraries instead of writing custom / exotic code. It is acceptable to ignore guidance from 1,2,3 when an existing library provides a good approximation of the desired concept / effect.

---