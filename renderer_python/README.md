# Python 3D Software Renderer

This is a Python translation of the C software renderer. It loads the included
OBJ meshes and PNG textures, clips and projects triangles, then rasterizes them
in software with depth testing and perspective-correct texture coordinates.

## Run

```powershell
py -m pip install -r requirements.txt
py renderer.py
```

The renderer opens a resizable window and uses a 320x200 internal framebuffer.
Use **1** for wireframe vertices, **2** for wireframe, **3** for solid fill,
**4** for fill with wireframe, **5** for textured, and **6** for textured with
wireframe. Use **C** to enable backface culling and **X** to disable it.
Use **W/S** to look up/down, **Left/Right** to turn, **Up/Down** to move, and
**Esc** to quit. `--width` and `--height` change the internal framebuffer size.
