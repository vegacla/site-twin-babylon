import math
from pathlib import Path

import bpy


OUT_DIR = Path(__file__).resolve().parent
OUT_BLEND = str(OUT_DIR / "contrapeso-boya.blend")
OUT_GLB = str(OUT_DIR / "contrapeso-boya.glb")


def reset():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.length_unit = "METERS"
    bpy.context.scene.unit_settings.scale_length = 1.0


def material(name, color, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(node for node in mat.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def connector(name, loc, type_id):
    bpy.ops.object.empty_add(type="ARROWS", location=loc, rotation=(math.radians(90), 0, 0))
    obj = bpy.context.object
    obj.name = f"CONNECTOR__{name}"
    obj.empty_display_size = 0.090
    obj["typeId"] = type_id
    obj["name"] = name.replace("-", " ").title()


def make_curve_rope(name, points, radius, mat):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 5
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, co in zip(spline.points, points):
        point.co = (*co, 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def make_truncated_sphere(name, radius, center_z, top_z, mat):
    verts = [(0, 0, center_z - radius)]
    rings = 18
    segments = 48
    max_phi = math.acos((top_z - center_z) / radius)
    for r in range(1, rings + 1):
        phi = math.pi - (math.pi - max_phi) * r / rings
        z = center_z + radius * math.cos(phi)
        ring_radius = radius * math.sin(phi)
        for s in range(segments):
            a = 2 * math.pi * s / segments
            verts.append((ring_radius * math.cos(a), ring_radius * math.sin(a), z))
    top_center = len(verts)
    verts.append((0, 0, top_z))

    faces = []
    for s in range(segments):
        faces.append((0, 1 + s, 1 + ((s + 1) % segments)))
    for r in range(rings - 1):
        base = 1 + r * segments
        next_base = base + segments
        for s in range(segments):
            faces.append((base + s, next_base + s, next_base + ((s + 1) % segments), base + ((s + 1) % segments)))
    top_base = 1 + (rings - 1) * segments
    for s in range(segments):
        faces.append((top_base + s, top_center, top_base + ((s + 1) % segments)))

    mesh = bpy.data.meshes.new(name + " mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    obj.modifiers.new("weighted normals", "WEIGHTED_NORMAL")
    return obj


reset()
concrete = material("dark concrete ballast", (0.20, 0.20, 0.18, 1), 0.0, 0.92)
painted_steel = material("painted blue top hardware", (0.32, 0.78, 0.94, 1), 0.55, 0.34)

top_z = 0.54
make_truncated_sphere("buoy truncated spherical concrete counterweight", 0.30, 0.30, top_z, concrete)

u_points = [
    (-0.060, 0, top_z),
    (-0.060, 0, 0.685),
    (-0.045, 0, 0.730),
    (0.000, 0, 0.755),
    (0.045, 0, 0.730),
    (0.060, 0, 0.685),
    (0.060, 0, top_z),
]
make_curve_rope("counterweight U lifting link", u_points, 0.014, painted_steel)

connector("top-eye", (0, 0, 0.650), "mooring-eye")

bpy.ops.object.light_add(type="AREA", location=(0.55, -0.65, 0.75))
bpy.context.object.data.energy = 260
bpy.context.object.data.size = 0.7
bpy.ops.object.camera_add(location=(0.78, -0.88, 0.62), rotation=(math.radians(62), 0, math.radians(40)))
bpy.context.scene.camera = bpy.context.object

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format="GLB", export_extras=True)
