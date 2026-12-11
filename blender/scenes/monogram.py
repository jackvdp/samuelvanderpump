"""Gold 'SV' monogram in a dark studio, ringed by orbiting currency symbols.

Two cuts share this set:
  hero  scroll-scrubbed: the camera glides from a macro on the gold down to a
        low frontal hero shot (played back frame-by-frame as the page scrolls)
  fx    seamless loop: locked camera while the currency ring orbits
"""

import math
import random

import bpy
from mathutils import Vector

import common as c

SYMBOLS = ["£", "$", "€", "¥"] * 3  # 12 around the ring
RING_RADIUS = 2.9
RING_HEIGHT = 1.45
RING_TILT = math.radians(14)


def build():
    random.seed(7)
    c.floor()

    gold = c.metal("Gold", c.GOLD, roughness=0.16, coat=0.3)
    chrome = c.metal("Chrome", (0.9, 0.9, 0.92), roughness=0.08)
    smoked = c.glass("Smoked glass", (0.95, 0.75, 0.6), roughness=0.08)
    flame = c.metal("Flame", c.FLAME, roughness=0.25)

    mono = c.text("SV", size=2.6, extrude=0.22, bevel=0.025)
    mono.rotation_euler = (math.radians(90), 0, 0)
    c.assign(mono, gold)
    # stand the letters on the plinth
    bpy.context.view_layer.update()
    zs = [(mono.matrix_world @ Vector(corner)).z for corner in mono.bound_box]
    mono.location.z += 0.12 - min(zs)

    # a slim plinth under the monogram so it reads as a sculpture
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.55, depth=0.12, location=(0, 0, 0.06))
    plinth = bpy.context.active_object
    c.assign(plinth, c.glossy("Plinth", (0.02, 0.02, 0.022), roughness=0.12, coat=1.0))
    bevel = plinth.modifiers.new("Bevel", "BEVEL")
    bevel.width = 0.03
    bevel.segments = 3
    for p in plinth.data.polygons:
        p.use_smooth = True

    # thin glowing ring inset into the plinth edge
    bpy.ops.mesh.primitive_torus_add(major_radius=1.56, minor_radius=0.012, location=(0, 0, 0.12),
                                     major_segments=128, minor_segments=12)
    c.assign(bpy.context.active_object, c.emission("Plinth glow", c.FLAME, 12))

    pivot = c.link(bpy.data.objects.new("Ring", None))
    pivot.location = (0, 0, RING_HEIGHT)
    pivot.rotation_euler = (RING_TILT, 0, 0)

    mats = [chrome, smoked, gold, flame]
    symbols = []
    for i, ch in enumerate(SYMBOLS):
        sym = c.text(ch, size=0.7, extrude=0.11, bevel=0.015)
        sym.parent = pivot
        a = i / len(SYMBOLS) * c.TAU
        c.assign(sym, mats[i % len(mats)])
        symbols.append({
            "obj": sym,
            "angle": a,
            "spin": random.choice([-1, 1]),
            "bob": random.uniform(0, c.TAU),
            "tilt": random.uniform(-0.4, 0.4),
        })

    # lighting: warm key, flame rim from behind, cool top fill
    c.area_light("Key", (-4.5, -5.0, 4.2), (0, 0, 1.4), 900, (1.0, 0.86, 0.72), size=3.5)
    c.area_light("Rim", (3.5, 5.5, 2.6), (0, 0, 1.4), 1400, (1.0, 0.42, 0.12), size=3.0)
    c.area_light("Rim L", (-4.0, 4.5, 1.2), (0, 0, 1.2), 500, (1.0, 0.55, 0.25), size=2.0)
    c.area_light("Top", (0, 0, 7.5), (0, 0, 0), 500, (0.75, 0.82, 1.0), size=5.0)
    # long strip reflected in the gold for that showroom glint
    # big soft card behind camera so the front faces catch a gradient
    c.area_light("Front", (0, -9, 5.5), (0, 0, 1.6), 700, (1.0, 0.92, 0.82), size=7.0, size_y=2.5)
    c.area_light("Strip", (5.5, -3.0, 2.2), (0, 0, 1.6), 300, (1, 1, 1), size=0.15, size_y=4.0)

    return {"mono": mono, "pivot": pivot, "symbols": symbols}


def place_symbols(state, phase: float):
    """phase in [0, 1): one full ring orbit; every term is periodic so it loops."""
    for s in state["symbols"]:
        a = s["angle"] + phase * c.TAU
        obj = s["obj"]
        obj.location = (math.cos(a) * RING_RADIUS, math.sin(a) * RING_RADIUS,
                        0.12 * math.sin(s["bob"] + phase * c.TAU * 3))
        # stand upright relative to the tilted ring and face outward, spinning
        obj.rotation_euler = (math.radians(90) - RING_TILT,
                              s["tilt"],
                              a + math.radians(90) + s["spin"] * phase * c.TAU)


# ---- hero: scroll-scrubbed camera move ----------------------------------

HERO = dict(width=1600, height=900, frames=96, samples=20)


def hero_build():
    state = build()
    cam = c.camera((0, -9, 1.6), (0, 0, 1.5), lens=50, fstop=2.0, focus=4.0)
    state["cam"] = cam
    return state


def hero_update(state, frame):
    t = frame / (HERO["frames"] - 1)
    e = c.ease(t)
    # ring keeps drifting while scrubbing
    place_symbols(state, 0.08 + t * 0.35)

    cam = state["cam"]
    # macro start: tight on the S curve from above-left
    start_pos = Vector((-1.25, -2.3, 2.55))
    start_tgt = Vector((-0.45, 0.0, 1.95))
    # finish: low, wide frontal hero
    end_pos = Vector((0.0, -8.4, 1.05))
    end_tgt = Vector((0.0, 0.0, 1.62))
    # swing round on an arc rather than a straight dolly
    angle = c.lerp(-2.1, -math.pi / 2, e)
    radius = c.lerp(start_pos.xy.length, end_pos.xy.length, c.ease_out_cubic(t))
    z = c.lerp(start_pos.z, end_pos.z, e)
    cam.location = (math.cos(angle) * radius, math.sin(angle) * radius, z)
    target = c.lerp(start_tgt, end_tgt, e)
    c.look_at(cam, target)
    cam.data.lens = c.lerp(70, 38, e)
    cam.data.dof.focus_distance = (Vector(cam.location) - Vector((target.x, 0, target.z))).length
    cam.data.dof.aperture_fstop = c.lerp(1.4, 4.0, e)


# ---- fx: seamless orbit loop ------------------------------------------------

FX = dict(width=1280, height=720, frames=120, samples=16)


def fx_build():
    state = build()
    state["cam"] = c.camera((2.6, -7.8, 2.3), (0, 0, 1.35), lens=42, fstop=2.8, focus=8.2)
    return state


def fx_update(state, frame):
    place_symbols(state, frame / FX["frames"] / 3)  # a third of an orbit: the 4-symbol pattern repeats
