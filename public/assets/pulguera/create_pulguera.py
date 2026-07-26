import math
from pathlib import Path

import bpy


OUT_DIR = Path(__file__).resolve().parent
OUT_BLEND = str(OUT_DIR / "pulguera.blend")
OUT_GLB = str(OUT_DIR / "pulguera.glb")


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


def connector(name, loc):
    bpy.ops.object.empty_add(type="ARROWS", location=loc, rotation=(math.radians(90), 0, 0))
    obj = bpy.context.object
    obj.name = f"CONNECTOR__{name}"
    obj.empty_display_size = 0.055
    obj["typeId"] = "mooring-eye"
    obj["name"] = name.replace("-", " ").title()


def cut_hole(target, loc, radius, thickness):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64,
        radius=radius,
        depth=thickness * 4,
        location=loc,
        rotation=(math.radians(90), 0, 0),
    )
    cutter = bpy.context.object
    boolean = target.modifiers.new("round eye cut", "BOOLEAN")
    boolean.operation = "DIFFERENCE"
    boolean.object = cutter
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=boolean.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


reset()
steel = material("galvanized cast steel", (0.58, 0.60, 0.56, 1), 0.75, 0.32)

width = 0.316
height = 0.290
thickness = 0.032
corner_radius = 0.048
hole_radius = 0.021
hole_centers = {
    "top-eye": (0.0, 0.0, 0.080),
    "left-eye": (-0.076, 0.0, -0.058),
    "right-eye": (0.076, 0.0, -0.058),
}

corners = [
    (0.0, height / 2),
    (-width / 2, -height / 2),
    (width / 2, -height / 2),
]
outline = []
for i, corner in enumerate(corners):
    prev = corners[i - 1]
    nxt = corners[(i + 1) % len(corners)]
    to_prev = (prev[0] - corner[0], prev[1] - corner[1])
    to_next = (nxt[0] - corner[0], nxt[1] - corner[1])
    prev_len = math.hypot(*to_prev)
    next_len = math.hypot(*to_next)
    prev_unit = (to_prev[0] / prev_len, to_prev[1] / prev_len)
    next_unit = (to_next[0] / next_len, to_next[1] / next_len)
    p0 = (corner[0] + prev_unit[0] * corner_radius, corner[1] + prev_unit[1] * corner_radius)
    p1 = (corner[0] + next_unit[0] * corner_radius, corner[1] + next_unit[1] * corner_radius)
    outline.append(p0)
    for step in range(1, 8):
        t = step / 8
        x = (1 - t) * (1 - t) * p0[0] + 2 * (1 - t) * t * corner[0] + t * t * p1[0]
        z = (1 - t) * (1 - t) * p0[1] + 2 * (1 - t) * t * corner[1] + t * t * p1[1]
        outline.append((x, z))
    outline.append(p1)

verts = [(x, -thickness / 2, z) for x, z in outline] + [(x, thickness / 2, z) for x, z in outline]
n = len(outline)
faces = [tuple(range(n)), tuple(range(n, n * 2))[::-1]]
faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
mesh = bpy.data.meshes.new("triangular pulguera mesh")
mesh.from_pydata(verts, [], faces)
mesh.update()
plate = bpy.data.objects.new("pulguera convex rounded triangular 3-eye plate", mesh)
bpy.context.collection.objects.link(plate)
plate.data.materials.append(steel)

for loc in hole_centers.values():
    cut_hole(plate, loc, hole_radius, thickness)

for name, loc in hole_centers.items():
    connector(name, loc)

bpy.ops.object.light_add(type="AREA", location=(0.35, -0.55, 0.45))
bpy.context.object.data.energy = 260
bpy.context.object.data.size = 0.7
bpy.ops.object.camera_add(location=(0.34, -0.46, 0.30), rotation=(math.radians(60), 0, math.radians(38)))
bpy.context.scene.camera = bpy.context.object

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format="GLB", export_extras=True)
