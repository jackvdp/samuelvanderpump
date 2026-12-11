"""Shared helpers for the site's Blender scenes.

Every scene is built from code so the films can be re-rendered, tweaked and
version-controlled. Animation is driven frame-by-frame from Python (each
scene exposes ``update(frame)``) rather than through keyframes, which keeps
loops mathematically seamless and the scripts independent of Blender's
action API.
"""

from __future__ import annotations

import math
import os

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)
FONT_PATH = os.path.join(ROOT, "fonts", "InstrumentSerif-Italic.ttf")

# Brand palette (linear-ish RGB)
FLAME = (1.0, 0.27, 0.035)
GOLD = (0.98, 0.70, 0.36)
NIGHT = (0.004, 0.004, 0.006)


def reset_scene(width: int, height: int, samples: int = 24) -> bpy.types.Scene:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.transmission_bounces = 8
    scene.cycles.glossy_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.sample_clamp_indirect = 6.0
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.fps = 24
    try:
        scene.view_settings.view_transform = "AgX"
        for look in ("AgX - Punchy", "Punchy"):
            try:
                scene.view_settings.look = look
                break
            except TypeError:
                continue
    except TypeError:
        pass

    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*NIGHT, 1)
    bg.inputs["Strength"].default_value = 1.0
    return scene


def _bsdf(mat: bpy.types.Material):
    mat.use_nodes = True
    return mat.node_tree.nodes["Principled BSDF"]


def _set(node, name: str, value):
    if name in node.inputs:
        node.inputs[name].default_value = value


def metal(name: str, color, roughness: float = 0.2, coat: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    b = _bsdf(mat)
    _set(b, "Base Color", (*color, 1))
    _set(b, "Metallic", 1.0)
    _set(b, "Roughness", roughness)
    _set(b, "Coat Weight", coat)
    return mat


def glossy(name: str, color, roughness: float = 0.3, coat: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    b = _bsdf(mat)
    _set(b, "Base Color", (*color, 1))
    _set(b, "Roughness", roughness)
    _set(b, "Coat Weight", coat)
    return mat


def glass(name: str, color=(1, 1, 1), roughness: float = 0.05, ior: float = 1.45) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    b = _bsdf(mat)
    _set(b, "Base Color", (*color, 1))
    _set(b, "Transmission Weight", 1.0)
    _set(b, "Roughness", roughness)
    _set(b, "IOR", ior)
    return mat


def emission(name: str, color, strength: float = 4.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    b = _bsdf(mat)
    _set(b, "Base Color", (0, 0, 0, 1))
    _set(b, "Emission Color", (*color, 1))
    _set(b, "Emission Strength", strength)
    return mat


def set_emission(mat: bpy.types.Material, strength: float):
    _set(mat.node_tree.nodes["Principled BSDF"], "Emission Strength", strength)


def image_screen(name: str, path: str, strength: float = 1.6) -> bpy.types.Material:
    """Emissive material showing an image, for glowing screens."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    _set(b, "Emission Strength", strength)
    _set(b, "Roughness", 0.15)
    _set(b, "Coat Weight", 1.0)
    return mat


def assign(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def floor(mat=None, size: float = 60.0, z: float = 0.0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    obj = bpy.context.active_object
    obj.name = "Floor"
    assign(obj, mat or glossy("Floor", (0.012, 0.012, 0.014), roughness=0.22))
    return obj


def area_light(name, location, target, energy, color=(1, 1, 1), size=2.0, shape="RECTANGLE", size_y=None):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.color = color
    data.shape = shape
    data.size = size
    if size_y is not None:
        data.size_y = size_y
    obj = link(bpy.data.objects.new(name, data))
    obj.location = location
    look_at(obj, target)
    return obj


def point_light(name, location, energy, color=(1, 1, 1), radius=0.1):
    data = bpy.data.lights.new(name, "POINT")
    data.energy = energy
    data.color = color
    data.shadow_soft_size = radius
    obj = link(bpy.data.objects.new(name, data))
    obj.location = location
    return obj


def camera(location, target, lens: float = 50.0, fstop: float | None = None, focus=None):
    data = bpy.data.cameras.new("Camera")
    data.lens = lens
    data.clip_start = 0.05
    data.clip_end = 200
    obj = link(bpy.data.objects.new("Camera", data))
    obj.location = location
    look_at(obj, target)
    bpy.context.scene.camera = obj
    if fstop:
        data.dof.use_dof = True
        data.dof.aperture_fstop = fstop
        if isinstance(focus, bpy.types.Object):
            data.dof.focus_object = focus
        elif focus is not None:
            data.dof.focus_distance = focus
    return obj


def look_at(obj, target):
    direction = Vector(target) - Vector(obj.location)
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def text(body: str, size: float = 1.0, extrude: float = 0.1, bevel: float = 0.01, font_path: str = FONT_PATH):
    curve = bpy.data.curves.new(body, "FONT")
    curve.body = body
    curve.font = bpy.data.fonts.load(font_path, check_existing=True)
    curve.size = size
    curve.extrude = extrude
    curve.bevel_depth = bevel
    curve.bevel_resolution = 4
    curve.resolution_u = 24
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    return link(bpy.data.objects.new(body, curve))


def smooth(obj, levels: int = 2):
    for poly in obj.data.polygons:
        poly.use_smooth = True
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = levels
    mod.render_levels = levels
    return obj


def ease(t: float) -> float:
    """Smooth ease-in-out on [0, 1]."""
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def lerp(a, b, t):
    if isinstance(a, (tuple, list, Vector)):
        return Vector([x + (y - x) * t for x, y in zip(a, b)])
    return a + (b - a) * t


TAU = math.tau
