"""Vanderpod: a studio microphone with sound rings pulsing out of it (loop)."""

import math

import bpy
from mathutils import Vector

import common as c

SETTINGS = dict(width=1280, height=720, frames=96, samples=16)
RINGS = 5


def build():
    c.floor()
    dark = c.metal("Gunmetal", (0.08, 0.08, 0.09), roughness=0.28)
    chrome = c.metal("Chrome", (0.92, 0.92, 0.94), roughness=0.07)
    gold = c.metal("Gold", c.GOLD, roughness=0.18)

    mic = c.link(bpy.data.objects.new("Mic", None))
    mic.location = (0, 0, 1.45)
    mic.rotation_euler = (math.radians(-12), 0, math.radians(18))

    def add(obj, mat):
        c.assign(obj, mat)
        obj.parent = mic
        for p in obj.data.polygons:
            p.use_smooth = True
        return obj

    # body
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.3, depth=1.1, location=(0, 0, -0.55))
    add(bpy.context.active_object, dark)
    # gold collar
    bpy.ops.mesh.primitive_torus_add(major_radius=0.33, minor_radius=0.05, location=(0, 0, 0.02),
                                     major_segments=64, minor_segments=16)
    add(bpy.context.active_object, gold)
    # capsule inside the grille
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.36, location=(0, 0, 0.42))
    inner = add(bpy.context.active_object, dark)
    inner.scale = (1, 1, 1.25)
    # wire-mesh grille
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=22, radius=0.4, location=(0, 0, 0.42))
    grille = add(bpy.context.active_object, chrome)
    grille.scale = (1, 1, 1.25)
    wire = grille.modifiers.new("Wire", "WIREFRAME")
    wire.thickness = 0.01
    # tail cap
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.22, depth=0.12, location=(0, 0, -1.14))
    add(bpy.context.active_object, chrome)
    bpy.context.view_layer.update()
    head = mic.matrix_world @ Vector((0, 0, 0.42))

    # sound rings emanate from the grille, facing the camera
    rings = []
    for i in range(RINGS):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.006,
                                         major_segments=128, minor_segments=10)
        ring = bpy.context.active_object
        ring.location = head
        ring.rotation_euler = (math.radians(76), 0, math.radians(18))
        mat = c.emission(f"Wave {i}", c.FLAME, 8.0)
        c.assign(ring, mat)
        rings.append((ring, mat))

    c.area_light("Key", (-3.5, -4.0, 3.5), (0, 0, 1.6), 600, (1.0, 0.88, 0.76), size=3.0)
    c.area_light("Rim", (2.5, 3.5, 3.0), (0, 0, 1.6), 900, (1.0, 0.45, 0.15), size=2.5)
    c.area_light("Front", (0.5, -6.0, 5.0), (0, 0, 1.6), 350, (1, 0.95, 0.9), size=5.0, size_y=2.0)
    c.camera((2.2, -6.4, 1.5), (0.35, 0, 1.4), lens=42, fstop=2.4, focus=6.5)
    return {"rings": rings}


def update(state, frame):
    n = SETTINGS["frames"]
    for i, (ring, mat) in enumerate(state["rings"]):
        p = (frame / n + i / RINGS) % 1.0  # each ring's life, staggered evenly so it loops
        r = 0.6 + p * 2.6
        ring.scale = (r, r, r)
        fade = math.sin(math.pi * p) ** 1.5  # fade in out of the grille, fade away at the edge
        c.set_emission(mat, 18.0 * fade * (1 - p * 0.6))
