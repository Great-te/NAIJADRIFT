# NAIJA DRIFT 🇳🇬
### Nigerian Street Racing — Great Media Enterprise

A Nigerian street-racing game by Great Media Enterprise. The repository contains the original Python/Pygame arcade edition and a new Godot 4 3D edition under `godot/`.

## Godot 4 3D edition (new)

The new 3D project is in the `godot/` folder. It introduces a third-person chase camera, 3D road and Lagos-inspired buildings, modeled cars, traffic, nitro, coins, collisions and a speed HUD. It uses Godot's Compatibility renderer to target a wider range of Windows graphics hardware.

### Run the 3D edition

1. Install **Godot 4.x Standard** for Windows from https://godotengine.org/download/windows/.
2. Download this repository ZIP and extract it.
3. Open Godot, choose **Import**, and select `godot/project.godot`.
4. Press **F6** or **F5** to run the game.
5. Press **Enter** to start.

Controls: Arrow keys to drive and steer, Space for nitro, C to switch chase/cockpit camera, and P or Escape to pause.

The 3D edition is an early playable foundation built with procedural 3D geometry. It is not yet a photorealistic or commercial-quality racing game; detailed licensed car models, road textures, audio, and further physics work are still needed for that level of realism.

## Original Python/Pygame edition

The original 2.5D edition remains available at the repository root. Use the instructions below to run it.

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

### Run the Python edition on Windows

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

- `godot/` — Godot 4 3D edition (open `godot/project.godot`)
- `main.py` — original Python/Pygame game, rendering, controls and local save system
- `requirements.txt` — Python dependency
- `run_game.bat` — Windows launch helper
- `data/` — created automatically for local high-score data

## Safety and privacy

NAIJA DRIFT is an offline desktop game. It does not include network requests, telemetry, login forms, ads, external APIs, file uploads, or remote code execution. Its only persistent data is the local high-score file in the game's `data` folder.

## Credits

Created for **Great Media Enterprise**.

*Building Digital Solutions from Nigeria for the World.*
