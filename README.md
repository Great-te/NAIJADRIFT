# NAIJA DRIFT 🇳🇬
### Nigerian Street Racing — Great Media Enterprise

A lightweight, offline-first arcade driving game inspired by Nigerian roads. Built with Python and Pygame for Windows PCs.

## Current playable build

- Pseudo-3D perspective highway with animated road markings
- Nigerian traffic: Danfo buses, Keke tricycles, Okada motorcycles, cars and trailers
- Player vehicle with arrow-key steering, forward acceleration, reverse driving and nitro boost
- Three camera views: normal car, big car view and first-person view with the car hidden
- Collision detection, lives, temporary crash protection and score
- Coins, speed HUD, level progression and locally saved high score
- Day/night progression and Lagos-inspired roadside scenery
- Keyboard horn and synthesized sound effects (no external audio assets required)
- Pause, restart and game-over screens
- Offline gameplay; no account, API key or internet connection required

## Requirements

- Windows 10 or 11
- Python 3.12 (64-bit)
- Pygame 2.6.1

Python 3.15 is currently too new for the Pygame Windows wheel used by this project. Use Python 3.12 for the easiest setup.

## Run on Windows

1. Install Python from https://www.python.org/downloads/release/python-31210/ (install the Windows 64-bit installer).
2. Download or clone this repository.
3. Double-click `run_game.bat`.

Or run manually:

```powershell
py -3.12 -m pip install -r requirements.txt
py -3.12 main.py
```

## Controls

| Key | Action |
|---|---|
| Up Arrow | Accelerate / drive forward |
| Down Arrow | Brake, then reverse |
| Left Arrow | Steer left |
| Right Arrow | Steer right |
| C | Cycle camera: normal car → big car → first-person (car hidden) |
| Space | Nitro boost |
| H | Horn |
| P / Escape | Pause / resume |
| Enter | Start / restart |
| M | Toggle sound |

## Performance

The game uses procedural vector graphics and does not download large assets. It is designed to run at a modest resolution and can be switched to a smaller window if needed.

## Project structure

- `main.py` — game, rendering, controls and local save system
- `requirements.txt` — Python dependency
- `run_game.bat` — Windows launch helper
- `data/` — created automatically for local high-score data

## Safety and privacy

NAIJA DRIFT is an offline desktop game. It does not include network requests, telemetry, login forms, ads, external APIs, file uploads, or remote code execution. Its only persistent data is the local high-score file in the game's `data` folder.

## Credits

Created for **Great Media Enterprise**.

*Building Digital Solutions from Nigeria for the World.*
