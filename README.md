# Soundsplunk

A 2D music-driven cave runner game where you navigate a jetpack-equipped character through a cave whose geometry is defined by an audio waveform.

## Setup

### Prerequisites
- pyenv
- pyenv-virtualenv

### Installation

The project uses a pyenv virtualenv with Python 3.12.2. The virtualenv is automatically activated when you enter the project directory thanks to the `.python-version` file.

1. The virtualenv `soundsplunk` should already be created and activated
2. Dependencies are already installed from `requirements.txt`

If you need to recreate the environment:
```bash
pyenv virtualenv 3.12.2 soundsplunk
pyenv local soundsplunk
pip install -r requirements.txt
```

### Running the Game

```bash
python main.py
```

## Development

All Python commands will automatically use the `soundsplunk` virtualenv when run from this directory.

## Project Structure

```
soundsplunk/
├── src/          # Source code
├── assets/       # Game assets (sprites, etc.)
├── tests/        # Test files
├── main.py       # Main entry point
└── requirements.txt
```
