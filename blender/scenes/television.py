"""Television: a wall of floating screens playing Sam's photos (loop)."""

import math
import os
import random

import bpy

import common as c

SETTINGS = dict(width=1280, height=720, frames=120, samples=16)

PHOTOS = [
    "public/photos/chelsea.jpg",
    "public/photos/portrait1.JPG",
    "public/logos/mic.png",
    "public/photos/portrait3.JPG",
    "public/photos/main.jpg",
    "public/photos/portrait2.JPG",
    "public/photos/gladiator.jpg",
    "public/logos/vanderpumpvilla.webp",
    "public/photos/portrait7.jpg",
    "public/photos/vanderpod-profile.jpg",
    "public/photos/portraitHero2.JPG",
    "public/photos/portraitHero5.JPG",
]

COLS, ROWS = 4, 3
W, H = 1.6, 0.9  # 16:9 screens
GAP = 0.22


def screen_material(i, path):
    full = os.path.join(c.REPO, path)
    mat = c.image_screen(f"Screen {i}", full, strength=1.4)
    # crop photos to 16:9 by scaling UVs around the centre
    img = mat.node_tree.nodes["Image Texture"].image
    w, h = img.size
    if w and h:
        nt = mat.node_tree
        mapping = nt.nodes.new("ShaderNodeMapping")
        coord = nt.nodes.new("ShaderNodeTexCoord")
        aspect = (w / h) / (W / H)
        if "/logos/" in path:
            # logos fit inside the screen (letterboxed on black) so nothing is cut off
            sx, sy = (1, aspect) if aspect > 1 else (1 / aspect, 1)
        else:
            # photos fill the screen, cropped around the centre
            sx, sy = (1 / aspect, 1) if aspect > 1 else (1, aspect)
        mapping.inputs["Scale"].default_value = (sx, sy, 1)
        mapping.inputs["Location"].default_value = ((1 - sx) / 2, (1 - sy) / 2, 0)
        nt.links.new(coord.outputs["UV"], mapping.inputs["Vector"])
        nt.links.new(mapping.outputs["Vector"], nt.nodes["Image Texture"].inputs["Vector"])
    return mat


def build():
    random.seed(3)
    c.floor(z=-0.6)
    bezel = c.glossy("Bezel", (0.015, 0.015, 0.017), roughness=0.2, coat=1.0)
    screens = []
    for i, path in enumerate(PHOTOS[: COLS * ROWS]):
        col, row = i % COLS, i // COLS
        x = (col - (COLS - 1) / 2) * (W + GAP)
        z = (row - (ROWS - 1) / 2) * (H + GAP) + 1.4
        # bezel box
        bpy.ops.mesh.primitive_cube_add(size=1)
        box = bpy.context.active_object
        box.scale = (W / 2 + 0.04, 0.04, H / 2 + 0.04)
        c.assign(box, bezel)
        bev = box.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.03
        bev.segments = 3
        # picture plane just in front of the bezel
        bpy.ops.mesh.primitive_plane_add(size=1)
        pic = bpy.context.active_object
        pic.scale = (W, H, 1)
        pic.rotation_euler = (math.radians(90), 0, 0)
        pic.location = (0, -0.045, 0)
        pic.parent = box
        pic.matrix_parent_inverse = box.matrix_world.inverted()
        c.assign(pic, screen_material(i, path))
        screens.append({
            "obj": box,
            "base": (x, random.uniform(-0.25, 0.25), z),
            "phase": random.uniform(0, c.TAU),
            "amp": random.uniform(0.05, 0.12),
        })

    c.area_light("Rim", (0, 4.0, 4.0), (0, 0, 1.4), 900, (1.0, 0.45, 0.15), size=8.0)
    c.area_light("Fill", (-5, -5, 3), (0, 0, 1.4), 200, (0.8, 0.85, 1.0), size=4.0)
    cam = c.camera((0, -7.2, 1.6), (0, 0, 1.4), lens=40, fstop=2.0, focus=7.2)
    return {"screens": screens, "cam": cam}


def update(state, frame):
    p = frame / SETTINGS["frames"] * c.TAU
    for s in state["screens"]:
        x, y, z = s["base"]
        s["obj"].location = (x, y + 0.15 * math.sin(p + s["phase"]), z + s["amp"] * math.sin(p * 2 + s["phase"]))
        s["obj"].rotation_euler = (0.03 * math.sin(p + s["phase"]), 0, 0.12 * math.sin(p + s["phase"] * 1.7))
    cam = state["cam"]
    # slow side-to-side truck with a gentle yaw: periodic so it loops
    cam.location = (1.6 * math.sin(p), -7.2 + 0.4 * math.cos(p), 1.6 + 0.15 * math.sin(p * 2))
    c.look_at(cam, (0.5 * math.sin(p), 0, 1.4))
