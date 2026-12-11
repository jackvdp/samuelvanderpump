"""Render one of the site's Blender films.

    python blender/render.py hero            # full quality
    python blender/render.py fx --preview    # quarter res, few samples
    python blender/render.py podcast --frames 0:10

Needs Blender's Python module: ``pip install bpy`` (Python 3.13 for bpy 5.x).
Frames go to blender/renders/<cut>/0000.png; blender/encode.sh turns them
into the files under public/films.
"""

import argparse
import importlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "scenes"))

import bpy  # noqa: E402

# cut name -> (module, build fn, update fn, settings dict name)
CUTS = {
    "hero": ("monogram", "hero_build", "hero_update", "HERO"),
    "fx": ("monogram", "fx_build", "fx_update", "FX"),
    "podcast": ("podcast", "build", "update", "SETTINGS"),
    "television": ("television", "build", "update", "SETTINGS"),
    "charity": ("charity", "build", "update", "SETTINGS"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cut", choices=sorted(CUTS))
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--frames", help="start:end (end exclusive)")
    ap.add_argument("--out", default=os.path.join(HERE, "renders"))
    args = ap.parse_args()

    mod_name, build_fn, update_fn, settings_name = CUTS[args.cut]
    mod = importlib.import_module(mod_name)
    settings = getattr(mod, settings_name)

    import common
    scale = 0.5 if args.preview else 1.0
    scene = common.reset_scene(int(settings["width"] * scale), int(settings["height"] * scale),
                               samples=8 if args.preview else settings["samples"])
    state = getattr(mod, build_fn)()
    update = getattr(mod, update_fn)

    start, end = 0, settings["frames"]
    if args.frames:
        a, b = args.frames.split(":")
        start, end = int(a or 0), int(b or settings["frames"])

    out_dir = os.path.join(args.out, args.cut + ("-preview" if args.preview else ""))
    os.makedirs(out_dir, exist_ok=True)
    for f in range(start, end):
        path = os.path.join(out_dir, f"{f:04d}.png")
        if os.path.exists(path) and not args.preview:
            continue  # resumable
        t0 = time.time()
        update(state, f)
        bpy.context.view_layer.update()
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print(f"[{args.cut}] frame {f + 1}/{end} in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
