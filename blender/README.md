# Blender films

Every moving image on the home page is a Blender scene built entirely from
Python, so the films can be tweaked, re-rendered and reviewed like code.

| Cut          | Scene                  | Used for                            | Frames |
|--------------|------------------------|-------------------------------------|--------|
| `hero`       | `scenes/monogram.py`   | Opening film, scrubbed by scroll    | 96     |
| `fx`         | `scenes/monogram.py`   | Vanderpump FX chapter (loop)        | 120    |
| `podcast`    | `scenes/podcast.py`    | Vanderpod chapter (loop)            | 96     |
| `television` | `scenes/television.py` | Television chapter (loop)           | 120    |
| `charity`    | `scenes/charity.py`    | Charitable Work chapter (loop)      | 96     |

Scenes share lighting, materials and camera helpers from `common.py`. Each
exposes `build()` to create the set and `update(state, frame)` to pose it.
Loops are written as periodic functions of the frame, so the last frame flows
straight into the first.

## Rendering

Blender ships as a Python module, so no desktop install is needed:

```bash
python3.13 -m venv .venv-blender
.venv-blender/bin/pip install bpy          # Blender 5.x

# quick look: half resolution, 8 samples
.venv-blender/bin/python blender/render.py podcast --preview --frames 0:1

# full quality (Cycles on CPU, OpenImageDenoise). Resumable: existing frames are skipped
.venv-blender/bin/python blender/render.py hero

# encode into public/films (needs ffmpeg with libx264 + libwebp)
blender/encode.sh
```

The monogram uses Instrument Serif Italic (SIL Open Font License), the same
display face as the site, from `fonts/`.
