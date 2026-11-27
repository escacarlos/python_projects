# 2D Physics Engine (Python)

This is a shared Python/Pygame port of the chain, rigid-body, soft-body, and final impulse demos. Each demo has its own `application.py`; the physics engine, renderer, and asset set are shared.

## Run

From this directory, install the dependency and launch a demo:

```powershell
python -m pip install -r requirements.txt
python main.py chain
python main.py rigid-body
python main.py soft-body
python main.py final
```

The window opens at 1280x720 by default. Use `--size WIDTHxHEIGHT` to change it. Press Escape or close the window to quit.
The final scene scales its layout to fit the selected window.

### Controls

- **Chain / soft body:** Arrow keys apply force. Drag with the left mouse button and release to fling the last particle.
- **Rigid body:** Move the mouse to move the large draggable circle; click to add a ball.
- **Final:** Up/left/right apply impulses to the bird; `D` toggles shape-debug rendering; left-click adds a box and right-click adds a round rock.

The final demo uses the shared `assets/angrybirds` textures. The other demos draw their physics primitives directly.
