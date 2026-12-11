"""Charitable work: a glass heart beating over drifting embers (loop).

A nod to Sam's work with the UK Sepsis Trust and NHS organ donation.
"""

import math
import random

import bmesh
import bpy

import common as c

SETTINGS = dict(width=1280, height=720, frames=96, samples=16)  # 4s, two heartbeats
EMBERS = 70


def heart_mesh():
    """Deform a sphere into a heart: sweep the classic heart curve in the XZ plane."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        rho = math.hypot(x, z)
        t = math.atan2(x, z)  # 0 at the top, sweeping round
        hx = 16 * math.sin(t) ** 3
        hz = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        v.co = (rho * hx / 16, y * 0.55, rho * (hz + 2) / 16)
    mesh = bpy.data.meshes.new("Heart")
    bm.to_mesh(mesh)
    bm.free()
    obj = c.link(bpy.data.objects.new("Heart", mesh))
    c.smooth(obj, 1)
    return obj


def build():
    random.seed(11)
    c.floor()
    heart = heart_mesh()
    heart.location = (0, 0, 1.55)
    mat = c.glass("Heart glass", (1.0, 0.18, 0.12), roughness=0.28, ior=1.45)
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1.0, 0.12, 0.05, 1)
    c.assign(heart, mat)

    # a warm core light inside the heart that pulses with the beat
    core = c.point_light("Core", (0, -0.05, 1.6), 30, (1.0, 0.3, 0.15), radius=0.6)

    ember_mat = c.emission("Ember", (1.0, 0.45, 0.15), 10)
    embers = []
    for _ in range(EMBERS):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
        e = bpy.context.active_object
        c.assign(e, ember_mat)
        embers.append({
            "obj": e,
            "x": random.uniform(-4.5, 4.5),
            "y": random.uniform(-1.5, 3.5),
            "offset": random.random(),
            "size": random.uniform(0.012, 0.03),
            "sway": random.uniform(0, c.TAU),
        })

    c.area_light("Key", (-3.0, -4.0, 3.5), (0, 0, 1.5), 400, (1.0, 0.9, 0.85), size=3.0)
    c.area_light("Rim", (2.0, 3.5, 3.0), (0, 0, 1.5), 1100, (1.0, 0.35, 0.2), size=2.5)
    c.area_light("Front", (0, -6, 5), (0, 0, 1.5), 300, (1, 0.95, 0.9), size=5.0, size_y=2.0)
    c.camera((0, -5.2, 1.7), (0, 0, 1.45), lens=50, fstop=1.8, focus=5.2)
    return {"heart": heart, "mat": mat, "core": core, "embers": embers}


def beat(t: float) -> float:
    """lub-dub pulse on t in [0, 1)."""
    def bump(center, width, height):
        return height * math.exp(-((t - center) / width) ** 2)
    return bump(0.08, 0.035, 1.0) + bump(0.24, 0.04, 0.6)


def update(state, frame):
    n = SETTINGS["frames"]
    t = (frame / n * 2) % 1.0  # two beats per loop
    b = beat(t)
    s = 1.0 + 0.07 * b
    state["heart"].scale = (s, s, s)
    state["heart"].rotation_euler = (0, 0, 0.18 * math.sin(frame / n * c.TAU))
    c.set_emission(state["mat"], 0.2 + 1.2 * b)
    state["core"].data.energy = 30 + 140 * b

    for e in state["embers"]:
        p = (frame / n + e["offset"]) % 1.0  # rise and wrap, shrinking at the ends so nothing pops
        z = p * 3.6
        sway = 0.12 * math.sin(e["sway"] + frame / n * c.TAU)
        e["obj"].location = (e["x"] + sway, e["y"], z)
        k = e["size"] * math.sin(math.pi * p)
        e["obj"].scale = (k, k, k)
