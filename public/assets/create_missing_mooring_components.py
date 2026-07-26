import math
import sys
from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parent


def reset():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.length_unit = "METERS"
    bpy.context.scene.unit_settings.scale_length = 1.0


def material(name, color, metallic=0.0, roughness=0.45):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(node for node in mat.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def connector(name, loc, type_id, size=0.12):
    bpy.ops.object.empty_add(type="ARROWS", location=loc, rotation=(math.radians(90), 0, 0))
    obj = bpy.context.object
    obj.name = f"CONNECTOR__{name}"
    obj.empty_display_size = size
    obj["typeId"] = type_id
    obj["name"] = name.replace("-", " ").title()


def curve_tube(name, points, radius, mat):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 5
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for p, co in zip(spline.points, points):
        p.co = (*co, 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def cube(name, loc, dims, mat, bevel_width=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel_width:
        bevel = obj.modifiers.new("rounded edges", "BEVEL")
        bevel.width = bevel_width
        bevel.segments = 3
        obj.modifiers.new("weighted normals", "WEIGHTED_NORMAL")
    return obj


def cyl(name, radius, depth, loc, mat, vertices=48, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=depth,
        location=loc,
        rotation=rotation,
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def torus(name, major, minor, loc, mat, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major,
        minor_radius=minor,
        major_segments=48,
        minor_segments=10,
        location=loc,
        rotation=rotation,
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def cut_cyl(obj, name, radius, depth, loc, rotation):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=48,
        radius=radius,
        depth=depth,
        location=loc,
        rotation=rotation,
    )
    cutter = bpy.context.object
    cutter.name = name
    boolean = obj.modifiers.new(name, "BOOLEAN")
    boolean.operation = "DIFFERENCE"
    boolean.object = cutter
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=boolean.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def export_asset(asset_name, builder):
    reset()
    builder()
    bpy.ops.object.light_add(type="AREA", location=(1.4, -2.0, 1.5))
    bpy.context.object.data.energy = 280
    bpy.context.object.data.size = 1.5
    bpy.ops.object.camera_add(location=(1.8, -2.4, 1.2), rotation=(math.radians(62), 0, math.radians(38)))
    bpy.context.scene.camera = bpy.context.object
    out = ROOT / asset_name
    out.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{asset_name}.blend"))
    bpy.ops.export_scene.gltf(filepath=str(out / f"{asset_name}.glb"), export_format="GLB", export_extras=True)


def build_oreja_cercha():
    steel = material("galvanized steel", (0.50, 0.52, 0.50, 1), 0.75, 0.32)
    base = cube("welded truss lug plate", (0, 0, 0), (0.34, 0.035, 0.44), steel, 0.008)
    cut_cyl(base, "lug hole cutter", 0.075, 0.07, (0, 0, 0.075), (math.radians(90), 0, 0))
    torus("reinforced lug hole rim", 0.075, 0.009, (0, -0.020, 0.075), steel, (math.radians(90), 0, 0))
    connector("module-side", (0, 0, -0.18), "weld-point")
    connector("shackle-side", (0, 0, 0.075), "mooring-eye")


def build_pata_gallo():
    rope = material("blue polyolefin rope", (0.02, 0.18, 0.55, 1), 0, 0.78)
    curve_tube("left bridle leg", [(0, 0, -0.9), (-0.75, 0, 0.7)], 0.012, rope)
    curve_tube("right bridle leg", [(0, 0, -0.9), (0.75, 0, 0.7)], 0.012, rope)
    curve_tube("common bridle tail", [(0, 0, -1.45), (0, 0, -0.9)], 0.012, rope)
    connector("left-eye", (-0.75, 0, 0.7), "rope-terminal")
    connector("right-eye", (0.75, 0, 0.7), "rope-terminal")
    connector("common-eye", (0, 0, -1.45), "rope-terminal")


def build_straight_rope(name, length, radius):
    rope = material("blue rope", (0.02, 0.18, 0.55, 1), 0, 0.78)
    curve_tube(name, [(0, 0, length / 2), (0, 0, -length / 2)], radius, rope)
    connector("start", (0, 0, length / 2), "rope-terminal")
    connector("end", (0, 0, -length / 2), "rope-terminal")


def build_placa_fondeo():
    steel = material("galvanized distributor plate", (0.48, 0.50, 0.48, 1), 0.75, 0.30)
    plate = cyl(
        "round mooring distributor plate",
        0.42,
        0.025,
        (0, 0, 0),
        steel,
        72,
        (math.radians(90), 0, 0),
    )
    for i, name in enumerate(["north-eye", "east-eye", "south-eye", "west-eye"]):
        a = math.pi / 2 - i * math.pi / 2
        x = 0.25 * math.cos(a)
        z = 0.25 * math.sin(a)
        cut_cyl(plate, f"{name} cutter", 0.055, 0.05, (x, 0, z), (math.radians(90), 0, 0))
        torus(f"{name} rim", 0.055, 0.006, (x, -0.016, z), steel, (math.radians(90), 0, 0))
        connector(name, (x, 0, z), "mooring-eye")


def build_boya_cilindrica_acero(length=2.767):
    steel = material("weathered galvanized steel buoy", (0.58, 0.61, 0.60, 1), 0.68, 0.42)
    lug_mat = material("welded lug plates", (0.12, 0.13, 0.13, 1), 0.75, 0.38)
    radius = 0.700
    cap_depth = 0.100
    shell_length = length - cap_depth * 2

    cyl(
        "horizontal cylindrical steel buoy shell",
        radius,
        shell_length,
        (0, 0, 0),
        steel,
        96,
        (0, math.radians(90), 0),
    )

    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=16, radius=radius, location=(-shell_length / 2, 0, 0))
    left_cap = bpy.context.object
    left_cap.name = "left rounded steel end cap"
    left_cap.scale.x = cap_depth / radius
    left_cap.data.materials.append(steel)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=16, radius=radius, location=(shell_length / 2, 0, 0))
    right_cap = bpy.context.object
    right_cap.name = "right rounded steel end cap"
    right_cap.scale.x = cap_depth / radius
    right_cap.data.materials.append(steel)

    lug_x_positions = (-length / 3, 0.0, length / 3)

    for x in lug_x_positions:
        torus(f"subtle weld band {x}", radius, 0.004, (x, 0, 0), steel, (0, math.radians(90), 0))

    def lug(name, x, side, connector_name, holes):
        if side == "top":
            loc = (x, -0.026, radius + 0.040)
            dims = (0.240 if holes == 3 else 0.200, 0.032, 0.080)
            hole_locs = [(x + dx, -0.026, loc[2]) for dx in ((-0.060, 0, 0.060) if holes == 3 else (-0.050, 0.050))]
            rotation = (math.radians(90), 0, 0)
        elif side == "bottom":
            loc = (x, -0.026, -radius - 0.040)
            dims = (0.240 if holes == 3 else 0.200, 0.032, 0.080)
            hole_locs = [(x + dx, -0.026, loc[2]) for dx in ((-0.060, 0, 0.060) if holes == 3 else (-0.050, 0.050))]
            rotation = (math.radians(90), 0, 0)
        elif side == "front":
            loc = (x, -radius - 0.040, 0.026)
            dims = (0.240 if holes == 3 else 0.200, 0.080, 0.032)
            hole_locs = [(x + dx, loc[1], 0.026) for dx in ((-0.060, 0, 0.060) if holes == 3 else (-0.050, 0.050))]
            rotation = (0, 0, 0)
        else:
            loc = (x, radius + 0.040, 0.026)
            dims = (0.240 if holes == 3 else 0.200, 0.080, 0.032)
            hole_locs = [(x + dx, loc[1], 0.026) for dx in ((-0.060, 0, 0.060) if holes == 3 else (-0.050, 0.050))]
            rotation = (0, 0, 0)

        plate = cube(name, loc, dims, lug_mat, 0.008)
        for i, hole_loc in enumerate(hole_locs, 1):
            cut_cyl(plate, f"{name} hole {i}", 0.023, 0.06, hole_loc, rotation)
        connector(connector_name, loc, "mooring-eye", 0.08)

    for side in ("top", "bottom", "front", "back"):
        for i, x in enumerate(lug_x_positions, 1):
            holes = 3 if i == 2 else 2
            lug(f"{side} welded pulguera {i}", x, side, f"{side}-eye-{i}", holes)


def build_destorcedor():
    black = material("painted black thrust bearing swivel", (0.02, 0.02, 0.018, 1), 0.55, 0.34)
    steel = material("worn eye face highlights", (0.55, 0.56, 0.54, 1), 0.65, 0.30)
    total_length = 0.474
    body_length = 0.260
    body_radius = 0.118 / 2
    eye_width = 0.118
    eye_height = (total_length - body_length) / 2
    eye_thickness = 0.040
    hole_radius = 0.018

    cyl("thrust bearing central barrel", body_radius, body_length, (0, 0, 0), black, 64)
    cyl("upper bearing collar", body_radius * 1.04, 0.018, (0, 0, body_length / 2 - 0.010), steel, 64)
    cyl("lower bearing collar", body_radius * 1.04, 0.018, (0, 0, -body_length / 2 + 0.010), steel, 64)

    def eye_plate(name, z, connector_name):
        plate = cube(name, (0, 0, z), (eye_width, eye_thickness, eye_height), black, 0.044)
        hole_z = z
        cut_cyl(plate, f"{name} hole", hole_radius, eye_thickness * 1.5, (0, 0, hole_z), (math.radians(90), 0, 0))
        connector(connector_name, (0, 0, hole_z), "mooring-eye", 0.08)

    eye_plate("upper flat eye with round hole", body_length / 2 + eye_height / 2, "top-eye")
    eye_plate("lower flat eye with round hole", -body_length / 2 - eye_height / 2, "bottom-eye")


def build_cadena_mallete():
    steel = material("heavy chain galvanized steel", (0.46, 0.48, 0.46, 1), 0.8, 0.35)
    wire_radius = 0.016
    half_width = 0.070
    half_length = 0.145
    pitch = 0.205
    z0 = -0.465

    def link_points(z, rotate):
        points = []
        for s in range(73):
            a = 2 * math.pi * s / 72
            u = half_width * math.cos(a)
            v = half_length * math.sin(a)
            points.append((0, u, z + v) if rotate else (u, 0, z + v))
        return points

    for i in range(7):
        z = z0 + i * pitch
        rotate = i % 2 == 1
        curve_tube(f"elliptic stud link {i + 1}", link_points(z, rotate), wire_radius, steel)
        if rotate:
            cyl(f"mallete stud {i + 1}", wire_radius * 0.75, half_width * 2, (0, 0, z), steel, 16, (math.radians(90), 0, 0))
        else:
            cyl(f"mallete stud {i + 1}", wire_radius * 0.75, half_width * 2, (0, 0, z), steel, 16, (0, math.radians(90), 0))

    connector("start", (0, 0, z0 - half_length), "mooring-eye")
    connector("end", (0, 0, z0 + 6 * pitch + half_length), "mooring-eye")


def build_eslabon_mallete():
    steel = material("heavy chain galvanized steel", (0.46, 0.48, 0.46, 1), 0.8, 0.35)
    wire_radius = 0.016
    half_width = 0.070
    half_length = 0.145
    points = []
    for s in range(73):
        a = 2 * math.pi * s / 72
        points.append((half_width * math.cos(a), 0, half_length * math.sin(a)))
    curve_tube("elliptic stud chain link", points, wire_radius, steel)
    cyl("mallete stud", wire_radius * 0.75, half_width * 2, (0, 0, 0), steel, 16, (0, math.radians(90), 0))
    connector("start", (0, 0, -half_length), "mooring-eye")
    connector("end", (0, 0, half_length), "mooring-eye")


def build_grillete_maestro():
    steel = material("oversized galvanized shackle", (0.56, 0.58, 0.55, 1), 0.78, 0.30)
    points = []
    for i in range(36):
        a = math.radians(210 - 240 * i / 35)
        points.append((0.20 * math.cos(a), 0, 0.10 + 0.28 * math.sin(a)))
    curve_tube("master shackle bow", points, 0.030, steel)
    cube("left flattened jaw", (-0.15, 0, -0.16), (0.09, 0.06, 0.12), steel, 0.012)
    cube("right flattened jaw", (0.15, 0, -0.16), (0.09, 0.06, 0.12), steel, 0.012)
    cyl("master shackle pin", 0.025, 0.42, (0, 0, -0.16), steel, 40, (0, math.radians(90), 0))
    connector("bow", (0, 0, 0.37), "mooring-eye")
    connector("pin", (0, 0, -0.16), "mooring-eye")


def build_muerto_ancla():
    concrete = material("rough H20 concrete deadweight", (0.48, 0.47, 0.42, 1), 0, 0.92)
    recess_mat = material("shadowed recessed concrete", (0.22, 0.22, 0.20, 1), 0, 0.95)
    steel = material("embedded galvanized eye", (0.55, 0.57, 0.55, 1), 0.8, 0.28)
    base_x = 3.20
    base_y = 2.40
    top_x = 2.40
    top_y = 1.60
    height = 1.45

    verts = [
        (-base_x / 2, -base_y / 2, 0),
        (base_x / 2, -base_y / 2, 0),
        (base_x / 2, base_y / 2, 0),
        (-base_x / 2, base_y / 2, 0),
        (-top_x / 2 - 0.10, -top_y / 2, height),
        (top_x / 2, -top_y / 2 - 0.06, height),
        (top_x / 2 + 0.08, top_y / 2, height),
        (-top_x / 2, top_y / 2 + 0.04, height),
    ]
    faces = [
        (0, 1, 2, 3),
        (4, 7, 6, 5),
        (0, 4, 5, 1),
        (1, 5, 6, 2),
        (2, 6, 7, 3),
        (3, 7, 4, 0),
    ]
    mesh = bpy.data.meshes.new("walbusch truncated concrete deadweight mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    body = bpy.data.objects.new("walbusch 20 ton truncated concrete deadweight", mesh)
    bpy.context.collection.objects.link(body)
    body.data.materials.append(concrete)
    bevel = body.modifiers.new("chipped concrete edges", "BEVEL")
    bevel.width = 0.030
    bevel.segments = 2
    body.modifiers.new("weighted normals", "WEIGHTED_NORMAL")

    top_cavity = cube("top niche cutter", (0, 0, height - 0.075), (0.56, 0.46, 0.16), recess_mat)
    front_cavity = cube("front niche cutter", (0, -base_y / 2 + 0.055, 0.78), (0.50, 0.18, 0.72), recess_mat)
    right_cavity = cube("right niche cutter", (base_x / 2 - 0.055, 0, 0.78), (0.18, 0.50, 0.72), recess_mat)
    for cutter in (top_cavity, front_cavity, right_cavity):
        boolean = body.modifiers.new(cutter.name, "BOOLEAN")
        boolean.operation = "DIFFERENCE"
        boolean.object = cutter
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.modifier_apply(modifier=boolean.name)
        bpy.data.objects.remove(cutter, do_unlink=True)

    cube("top recessed eye niche back", (0, 0, height - 0.158), (0.52, 0.42, 0.012), recess_mat, 0.008)

    torus("top embedded 2 inch eye", 0.105, 0.025, (0, 0, height - 0.060), steel, (math.radians(90), 0, 0))
    connector("top-eye", (0, 0, height - 0.060), "mooring-eye", 0.18)

    torus("front embedded vertical 2 inch eye", 0.105, 0.025, (-0.0226, -1.0861, 0.6410), steel, (math.radians(90), 0, -1.6251))
    connector("front-eye", (0, -base_y / 2 + 0.035, 0.78), "mooring-eye", 0.18)

    torus("right embedded horizontal 2 inch eye", 0.105, 0.025, (1.5200, -0.0039, 0.5757), steel)
    connector("right-eye", (base_x / 2 - 0.035, 0, 0.78), "mooring-eye", 0.18)


ASSETS = {
    "oreja-cercha": build_oreja_cercha,
    "pata-gallo": build_pata_gallo,
    "cabo-amarra": lambda: build_straight_rope("5 m mooring rope", 5.0, 0.012),
    "placa-fondeo": build_placa_fondeo,
    "pata-boya": lambda: build_straight_rope("2 m vertical buoy leg", 2.0, 0.012),
    "boya-cilindrica-acero": lambda: build_boya_cilindrica_acero(2.767),
    "boya-cilindrica-acero-5000l": lambda: build_boya_cilindrica_acero(3.267),
    "boya-cilindrica-acero-7000l": lambda: build_boya_cilindrica_acero(4.767),
    "linea-principal": lambda: build_straight_rope("50 m principal mooring line", 50.0, 0.015),
    "destorcedor": build_destorcedor,
    "cadena-mallete": build_cadena_mallete,
    "eslabon-mallete": build_eslabon_mallete,
    "grillete-maestro": build_grillete_maestro,
    "muerto-ancla": build_muerto_ancla,
}


selected_assets = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
assets_to_export = selected_assets or ASSETS.keys()

for asset_name in assets_to_export:
    export_asset(asset_name, ASSETS[asset_name])
