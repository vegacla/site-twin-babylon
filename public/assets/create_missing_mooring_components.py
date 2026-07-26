import math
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


def build_boya_cilindrica_acero():
    steel = material("painted steel buoy", (0.85, 0.20, 0.12, 1), 0.45, 0.36)
    dark = material("black rubber band", (0.02, 0.02, 0.018, 1), 0, 0.65)
    cyl("steel cylindrical support buoy body", 0.23, 0.80, (0, 0, 0), steel, 64)
    torus("upper welded eye", 0.075, 0.012, (0, 0, 0.47), steel, (math.radians(90), 0, 0))
    torus("lower welded eye", 0.075, 0.012, (0, 0, -0.47), steel, (math.radians(90), 0, 0))
    torus("center bumper band", 0.23, 0.012, (0, 0, 0), dark)
    connector("top-eye", (0, 0, 0.47), "mooring-eye")
    connector("bottom-eye", (0, 0, -0.47), "mooring-eye")


def build_destorcedor():
    steel = material("galvanized swivel steel", (0.54, 0.56, 0.54, 1), 0.8, 0.26)
    cyl("swivel central barrel", 0.055, 0.28, (0, 0, 0), steel, 48)
    cyl("top swivel neck", 0.030, 0.12, (0, 0, 0.20), steel, 32)
    cyl("bottom swivel neck", 0.030, 0.12, (0, 0, -0.20), steel, 32)
    torus("top swivel eye", 0.075, 0.012, (0, 0, 0.31), steel, (math.radians(90), 0, 0))
    torus("bottom swivel eye", 0.075, 0.012, (0, 0, -0.31), steel, (math.radians(90), 0, 0))
    connector("top-eye", (0, 0, 0.31), "mooring-eye")
    connector("bottom-eye", (0, 0, -0.31), "mooring-eye")


def build_cadena_mallete():
    steel = material("heavy chain galvanized steel", (0.46, 0.48, 0.46, 1), 0.8, 0.35)
    z0 = -0.7
    for i in range(7):
        z = z0 + i * 0.23
        rot = (math.radians(90), 0, 0 if i % 2 == 0 else math.radians(90))
        torus(f"stud link {i + 1}", 0.080, 0.013, (0, 0, z), steel, rot)
        cyl(f"mallete stud {i + 1}", 0.010, 0.105, (0, 0, z), steel, 16, (0, math.radians(90), 0))
    connector("start", (0, 0, z0 - 0.08), "mooring-eye")
    connector("end", (0, 0, z0 + 6 * 0.23 + 0.08), "mooring-eye")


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
    concrete = material("rough concrete anchor", (0.31, 0.30, 0.27, 1), 0, 0.9)
    steel = material("embedded galvanized eye", (0.55, 0.57, 0.55, 1), 0.8, 0.28)
    cube("concrete mooring deadweight", (0, 0, 0.25), (1.25, 1.25, 0.50), concrete, 0.035)
    torus("embedded lifting eye", 0.12, 0.018, (0, 0, 0.58), steel, (math.radians(90), 0, 0))
    connector("top-eye", (0, 0, 0.58), "mooring-eye")


ASSETS = {
    "oreja-cercha": build_oreja_cercha,
    "pata-gallo": build_pata_gallo,
    "cabo-amarra": lambda: build_straight_rope("5 m mooring rope", 5.0, 0.012),
    "placa-fondeo": build_placa_fondeo,
    "pata-boya": lambda: build_straight_rope("2 m vertical buoy leg", 2.0, 0.012),
    "boya-cilindrica-acero": build_boya_cilindrica_acero,
    "linea-principal": lambda: build_straight_rope("50 m principal mooring line", 50.0, 0.015),
    "destorcedor": build_destorcedor,
    "cadena-mallete": build_cadena_mallete,
    "grillete-maestro": build_grillete_maestro,
    "muerto-ancla": build_muerto_ancla,
}


for asset_name, builder in ASSETS.items():
    export_asset(asset_name, builder)
