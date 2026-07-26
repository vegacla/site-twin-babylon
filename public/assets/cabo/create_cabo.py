import math
from pathlib import Path

import bpy


OUT_DIR = Path(__file__).resolve().parent
OUT_BLEND = str(OUT_DIR / "cabo.blend")
OUT_GLB = str(OUT_DIR / "cabo.glb")


def reset():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.length_unit = "METERS"
    bpy.context.scene.unit_settings.scale_length = 1.0


def material(name, color, roughness=0.65):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(node for node in mat.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def connector(name, loc, rot_z):
    bpy.ops.object.empty_add(type="ARROWS", location=loc, rotation=(0, math.radians(90), rot_z))
    obj = bpy.context.object
    obj.name = f"CONNECTOR__{name}"
    obj.empty_display_size = 0.080
    obj["typeId"] = "rope-terminal"
    obj["name"] = name.title()


reset()
rope_mat = material("polyolefin rope blue", (0.02, 0.18, 0.55, 1), 0.78)

curve = bpy.data.curves.new("24 mm rope segment curve", "CURVE")
curve.dimensions = "3D"
curve.bevel_depth = 0.012
curve.bevel_resolution = 5
spline = curve.splines.new("POLY")
points = [(-0.55, 0, 0), (-0.20, 0, 0.035), (0.20, 0, -0.035), (0.55, 0, 0)]
spline.points.add(len(points) - 1)
for point, co in zip(spline.points, points):
    point.co = (*co, 1)
obj = bpy.data.objects.new("cabo 24 mm reusable segment", curve)
bpy.context.collection.objects.link(obj)
obj.data.materials.append(rope_mat)

connector("start", points[0], math.pi)
connector("end", points[-1], 0)

bpy.ops.object.light_add(type="AREA", location=(0.4, -0.6, 0.35))
bpy.context.object.data.energy = 180
bpy.context.object.data.size = 0.7
bpy.ops.object.camera_add(location=(0.85, -0.9, 0.45), rotation=(math.radians(63), 0, math.radians(43)))
bpy.context.scene.camera = bpy.context.object

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format="GLB", export_extras=True)
