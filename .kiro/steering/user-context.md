# User Context - Soundsplunk Game

## Technical Preferences
- **Language:** Python 3.12.2
- **Virtual Environment:** pyenv virtualenv (soundsplunk)
  - Automatically activated via `.python-version` file
  - All Python commands use this virtualenv
- **Game Engine:** Pygame (simplest for 2D, best docs)
- **Audio Libraries:** 
  - scipy.io.wavfile (read audio files)
  - numpy.fft (frequency analysis)
  - tkinter (file picker - built-in)
- **Philosophy:** Barebones MVP - get something working ASAP, no matter how simple

## Gameplay Decisions
- **Scoring:** Distance traveled before death
- **Victory:** Stats screen when song completes successfully
- **Character:** Use character-sprite.png from assets directory
- **Visual Style:** Whatever is easiest/fastest to implement
- **Song Loading:** File picker for MP3 files
- **Priority:** Get basic cave + movement working first

## Asset Organization
- Move character-sprite.png to assets/ directory
- Keep project organized but minimal
