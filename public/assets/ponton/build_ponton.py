#!/usr/bin/env python3
"""Construye un pontón salmonero paramétrico en Blender.

Uso:
  blender --background --python build_ponton.py -- \
    --output ponton.blend --export-glb ponton.glb --render ponton.png

Las unidades de la escena son metros. El modelo es una reconstrucción aproximada,
basada en la fotografía suministrada y en dimensiones típicas del documento:
25 m de eslora, 14 m de manga y 3.70 m de puntal.
"""

from __future__ import annotations

import argparse
import math
import os
import sys
from dataclasses import dataclass
from typing import Iterable, Sequence

import bpy
from mathutils import Vector


@dataclass(frozen=True)
class PontoonConfig:
    length: float = 25.0
    beam: float = 14.0
    hull_height: float = 3.70
    house_length: float = 18.0
    house_width: float = 10.4
    wall_height: float = 4.8
    roof_rise: float = 2.0
    deck_overhang: float = 0.25
    rail_height: float = 1.05
    rail_radius: float = 0.035
    post_spacing: float = 2.0
    tire_major_radius: float = 0.47
    tire_minor_radius: float = 0.14


# -----------------------------------------------------------------------------
# Utilidades generales
# -----------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Genera un pontón salmonero paramétrico")
    parser.add_argument("--output", default="ponton.blend", help="Archivo .blend de salida")
    parser.add_argument("--export-glb", default="", help="Exportación opcional .glb")
    parser.add_argument("--render", default="", help="Render opcional .png")
    parser.add_argument("--length", type=float, default=25.0, help="Eslora en metros")
    parser.add_argument("--beam", type=float, default=14.0, help="Manga en metros")
    parser.add_argument("--hull-height", type=float, default=3.70, help="Puntal en metros")
    parser.add_argument("--house-length", type=float, default=18.0)
    parser.add_argument("--house-width", type=float, default=10.4)
    parser.add_argument("--wall-height", type=float, default=4.8)
    parser.add_argument("--roof-rise", type=float, default=2.0)
    parser.add_argument("--no-tires", action="store_true", help="No crear defensas de neumáticos")
    parser.add_argument("--no-details", action="store_true", help="Modelo simplificado")
    return parser.parse_args(argv)


def reset_scene() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        # No eliminar materiales aquí: se recrean tras limpiar objetos y Blender gestiona huérfanos.
        if datablocks is bpy.data.materials:
            continue


def material(name: str, rgba: Sequence[float], metallic: float = 0.0, roughness: float = 0.5):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*rgba[:3], rgba[3] if len(rgba) > 3 else 1.0)
    mat.use_nodes = True
    bsdf = next((node for node in mat.node_tree.nodes if node.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = mat.diffuse_color
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = mat.diffuse_color[3]
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def assign(obj: bpy.types.Object, mat) -> bpy.types.Object:
    if obj.data and hasattr(obj.data, "materials"):
        obj.data.materials.append(mat)
    return obj


def add_box(name: str, location: Sequence[float], dimensions: Sequence[float], mat=None, bevel: float = 0.0):
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    if mat:
        assign(obj, mat)
    return obj


def add_cylinder(name: str, location: Sequence[float], radius: float, depth: float, mat=None,
                 rotation: Sequence[float] = (0.0, 0.0, 0.0), vertices: int = 24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    if mat:
        assign(obj, mat)
    return obj


def add_torus(name: str, location: Sequence[float], major_radius: float, minor_radius: float,
              rotation: Sequence[float], mat=None):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_radius,
        minor_radius=minor_radius,
        major_segments=32,
        minor_segments=12,
        location=location,
        rotation=rotation,
    )
    obj = bpy.context.object
    obj.name = name
    if mat:
        assign(obj, mat)
    return obj


def add_beam_between(name: str, p1: Sequence[float], p2: Sequence[float], radius: float, mat=None):
    a, b = Vector(p1), Vector(p2)
    delta = b - a
    length = delta.length
    mid = (a + b) * 0.5
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=length, location=mid)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(delta.normalized())
    if mat:
        assign(obj, mat)
    return obj


def add_curve(name: str, points: Iterable[Sequence[float]], radius: float, mat=None):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 2
    spline = curve.splines.new("BEZIER")
    pts = list(points)
    spline.bezier_points.add(len(pts) - 1)
    for bp, co in zip(spline.bezier_points, pts):
        bp.co = co
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    if mat:
        assign(obj, mat)
    return obj


def add_gable_end(name: str, x: float, width: float, base_z: float, wall_h: float, rise: float, thickness: float, mat):
    y0 = -width / 2
    y1 = width / 2
    verts = [
        (x - thickness / 2, y0, base_z), (x - thickness / 2, y1, base_z),
        (x - thickness / 2, y1, base_z + wall_h), (x - thickness / 2, 0, base_z + wall_h + rise),
        (x - thickness / 2, y0, base_z + wall_h),
        (x + thickness / 2, y0, base_z), (x + thickness / 2, y1, base_z),
        (x + thickness / 2, y1, base_z + wall_h), (x + thickness / 2, 0, base_z + wall_h + rise),
        (x + thickness / 2, y0, base_z + wall_h),
    ]
    faces = [
        (0, 1, 2, 3, 4), (5, 9, 8, 7, 6),
        (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0),
    ]
    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    assign(obj, mat)
    return obj


def add_window(name: str, location: Sequence[float], size: Sequence[float], rotation=(0, 0, 0), frame=None, glass=None):
    outer = add_box(name + "_frame", location, size, frame, bevel=0.03)
    outer.rotation_euler = rotation
    glass_size = (size[0] * 1.03, max(0.035, size[1] * 1.04), size[2] * 0.82)
    if size[0] < size[1]:
        glass_size = (max(0.035, size[0] * 1.04), size[1] * 1.03, size[2] * 0.82)
    inset = Vector((0, 0, 0))
    if size[1] < 0.2:
        inset.y = -0.015
    else:
        inset.x = -0.015
    pane = add_box(name + "_glass", Vector(location) + inset, glass_size, glass)
    pane.rotation_euler = rotation
    return outer


def add_wall_with_openings(
    name: str,
    axis: str,
    fixed: float,
    span: float,
    z_min: float,
    z_max: float,
    thickness: float,
    openings: Sequence[tuple[float, float, float, float]],
    mat,
):
    xs = sorted({-span / 2, span / 2, *[edge for opening in openings for edge in opening[:2]]})
    zs = sorted({z_min, z_max, *[edge for opening in openings for edge in opening[2:]]})

    for i, a in enumerate(xs[:-1]):
        b = xs[i + 1]
        if b <= a:
            continue
        for j, z0 in enumerate(zs[:-1]):
            z1 = zs[j + 1]
            if z1 <= z0:
                continue
            cx = (a + b) / 2
            cz = (z0 + z1) / 2
            covered = any(a >= ox0 and b <= ox1 and z0 >= oz0 and z1 <= oz1 for ox0, ox1, oz0, oz1 in openings)
            if covered:
                continue
            part = f"{name}_{i}_{j}"
            if axis == "x":
                add_box(part, (fixed, cx, cz), (thickness, b - a, z1 - z0), mat, bevel=0.01)
            else:
                add_box(part, (cx, fixed, cz), (b - a, thickness, z1 - z0), mat, bevel=0.01)


def add_floor_with_opening(name, z, length, width, thickness, opening, mat):
    ox0, ox1, oy0, oy1 = opening
    pieces = [
        ("popa", -length / 2, ox0, -width / 2, width / 2),
        ("proa", ox1, length / 2, -width / 2, width / 2),
        ("babor", ox0, ox1, oy1, width / 2),
        ("estribor", ox0, ox1, -width / 2, oy0),
    ]
    for suffix, x0, x1, y0, y1 in pieces:
        if x1 <= x0 or y1 <= y0:
            continue
        add_box(f"{name}_{suffix}", ((x0 + x1) / 2, (y0 + y1) / 2, z), (x1 - x0, y1 - y0, thickness), mat, bevel=0.01)


# -----------------------------------------------------------------------------
# Construcción del pontón
# -----------------------------------------------------------------------------

def build_pontoon(cfg: PontoonConfig, tires: bool = True, details: bool = True):
    concrete = material("Hormigon ponton", (0.38, 0.40, 0.38, 1), roughness=0.85)
    house_mat = material("Casa verde industrial", (0.075, 0.18, 0.17, 1), metallic=0.10, roughness=0.55)
    roof_mat = material("Techo galvanizado", (0.34, 0.39, 0.38, 1), metallic=0.65, roughness=0.35)
    door_mat = material("Puerta corredera blanca", (0.78, 0.80, 0.76, 1), roughness=0.55)
    glass = material("Vidrio transparente", (0.35, 0.58, 0.68, 0.34), metallic=0.02, roughness=0.06)
    glass.blend_method = "BLEND"
    glass.use_nodes = True
    glass.use_screen_refraction = True

    L, B, H = cfg.length, cfg.beam, cfg.hull_height
    waterline_z = H / 2
    deck_z = H

    add_box("base_concreto_mitad_sumergida", (0, 0, H / 2), (L, B, H), concrete, bevel=0.04)
    add_box("linea_de_agua_referencia", (0, 0, waterline_z), (L + 0.04, B + 0.04, 0.045), roof_mat)

    head_len = L / 6
    head_h = 0.85
    head_z = deck_z + head_h / 2
    for name, x in (("cabecera_popa", -L / 2 + head_len / 2), ("cabecera_proa", L / 2 - head_len / 2)):
        add_box(name, (x, 0, head_z), (head_len, B, head_h), concrete, bevel=0.035)

    house_len = min(cfg.house_length, L - 2 * head_len - 1.0)
    house_width = min(cfg.house_width, B - 1.8)
    wall = 0.16
    floor_h = 2.4
    house_h = floor_h * 2
    base_z = deck_z + 0.12
    top_z = base_z + house_h
    door_w = 1.35
    door_h = 2.05
    second_floor_z = base_z + floor_h + 1.25
    window_xs = [-house_len * 0.34, -house_len * 0.17, house_len * 0.17, house_len * 0.34]
    long_window_openings = [(x - 0.55, x + 0.55, second_floor_z - 0.45, second_floor_z + 0.45) for x in window_xs]
    door_opening = (-door_w / 2, door_w / 2, base_z, base_z + door_h)

    for y, side in ((house_width / 2, "babor"), (-house_width / 2, "estribor")):
        add_wall_with_openings(
            f"muro_largo_{side}",
            "z",
            y,
            house_len,
            base_z,
            top_z,
            wall,
            [door_opening, *long_window_openings],
            house_mat,
        )

    end_window_w = house_width * 0.82
    end_window = (-end_window_w / 2, end_window_w / 2, second_floor_z - 0.50, second_floor_z + 0.50)
    for x, side in ((-house_len / 2, "popa"), (house_len / 2, "proa")):
        add_wall_with_openings(
            f"muro_testero_{side}",
            "x",
            x,
            house_width,
            base_z,
            top_z,
            wall,
            [end_window],
            house_mat,
        )

    stair_x0 = 1.15
    stair_x1 = 2.45
    stair_y0 = house_width * 0.08
    stair_y1 = house_width * 0.40
    stair_opening = (stair_x0, stair_x1, stair_y0, stair_y1)
    add_box("piso_primer_nivel", (0, 0, base_z - 0.055), (house_len, house_width, 0.11), roof_mat, bevel=0.01)
    add_floor_with_opening("losa_segundo_piso", base_z + floor_h, house_len, house_width, 0.12, stair_opening, roof_mat)
    add_box("techo_plano", (0, 0, top_z + 0.10), (house_len + 0.35, house_width + 0.35, 0.20), roof_mat, bevel=0.025)

    steps = 11
    stair_width = stair_x1 - stair_x0
    for i in range(steps):
        t = i / (steps - 1)
        y = stair_y1 - (stair_y1 - stair_y0) * t
        z = base_z + 0.16 + (floor_h - 0.22) * t
        add_box(f"escalera_peldano_{i:02d}", ((stair_x0 + stair_x1) / 2, y, z), (stair_width, (stair_y1 - stair_y0) / steps * 0.82, 0.10), roof_mat, bevel=0.006)
    add_box("escalera_larguero_izquierdo", (stair_x0, (stair_y0 + stair_y1) / 2, base_z + floor_h / 2), (0.055, stair_y1 - stair_y0, floor_h), roof_mat, bevel=0.006)
    add_box("escalera_larguero_derecho", (stair_x1, (stair_y0 + stair_y1) / 2, base_z + floor_h / 2), (0.055, stair_y1 - stair_y0, floor_h), roof_mat, bevel=0.006)

    second_floor_min = base_z + floor_h + 0.08
    add_wall_with_openings(
        "tabique_segundo_piso",
        "x",
        0,
        house_width - wall * 2,
        second_floor_min,
        top_z,
        0.12,
        [(-0.52, 0.52, second_floor_min, second_floor_min + 2.0)],
        house_mat,
    )

    for y, side in ((house_width / 2 + 0.025, "babor"), (-house_width / 2 - 0.025, "estribor")):
        add_box(f"puerta_corredera_{side}_abierta", (door_w * 0.88, y, base_z + door_h / 2), (door_w, 0.055, door_h), door_mat, bevel=0.015)

    for y, side in ((house_width / 2 + 0.035, "babor"), (-house_width / 2 - 0.035, "estribor")):
        for i, x in enumerate(window_xs):
            add_box(f"ventana_segundo_piso_{side}_{i}", (x, y, second_floor_z), (1.05, 0.045, 0.85), glass, bevel=0.015)

    for x, side in ((-house_len / 2 - 0.035, "popa"), (house_len / 2 + 0.035, "proa")):
        add_box(f"ventana_grande_{side}", (x, 0, second_floor_z), (0.045, house_width * 0.82, 0.95), glass, bevel=0.015)

    return {"deck_z": deck_z, "house_center_x": 0}


def setup_world_and_camera(cfg: PontoonConfig, render_path: str = "") -> None:
    world = bpy.context.scene.world
    world.color = (0.055, 0.07, 0.085)
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.10, 0.14, 0.18, 1)
    bg.inputs["Strength"].default_value = 0.55

    bpy.ops.object.light_add(type="SUN", location=(8, -12, 20))
    sun = bpy.context.object
    sun.name = "Sol"
    sun.rotation_euler = (math.radians(28), math.radians(-22), math.radians(32))
    sun.data.energy = 2.0
    sun.data.angle = math.radians(12)

    bpy.ops.object.light_add(type="AREA", location=(-12, -16, 18))
    area = bpy.context.object
    area.data.energy = 1400
    area.data.shape = "DISK"
    area.data.size = 10
    area.rotation_euler = (math.radians(45), 0, math.radians(-35))

    bpy.ops.object.camera_add(location=(-30, -31, 20))
    cam = bpy.context.object
    cam.name = "Camara_diagonal"
    target = Vector((0, 0, cfg.hull_height + 2.5))
    direction = target - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 52
    bpy.context.scene.camera = cam

    scene = bpy.context.scene
    engines = [item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items]
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    if render_path:
        scene.render.filepath = os.path.abspath(render_path)


def main() -> None:
    args = parse_args()
    cfg = PontoonConfig(
        length=args.length,
        beam=args.beam,
        hull_height=args.hull_height,
        house_length=min(args.house_length, args.length - 3.0),
        house_width=min(args.house_width, args.beam - 2.4),
        wall_height=args.wall_height,
        roof_rise=args.roof_rise,
    )
    reset_scene()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.length_unit = "METERS"
    bpy.context.scene.unit_settings.scale_length = 1.0

    build_pontoon(cfg, tires=not args.no_tires, details=not args.no_details)
    setup_world_and_camera(cfg, args.render)

    output = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=output)

    if args.export_glb:
        glb = os.path.abspath(args.export_glb)
        os.makedirs(os.path.dirname(glb) or ".", exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", export_apply=True)

    if args.render:
        render = os.path.abspath(args.render)
        os.makedirs(os.path.dirname(render) or ".", exist_ok=True)
        bpy.context.scene.render.filepath = render
        bpy.ops.render.render(write_still=True)

    print(f"Pontón creado: {output}")


if __name__ == "__main__":
    main()
