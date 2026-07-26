import math
from pathlib import Path

import bpy


OUT_DIR = Path(__file__).resolve().parent
OUT_BLEND = str(OUT_DIR / "grillete.blend")
OUT_GLB = str(OUT_DIR / "grillete.glb")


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


def connector(name, loc, type_id):
    bpy.ops.object.empty_add(type="ARROWS", location=loc, rotation=(math.radians(90), 0, 0))
    obj = bpy.context.object
    obj.name = f"CONNECTOR__{name}"
    obj.empty_display_size = 0.045
    obj["typeId"] = type_id
    obj["name"] = name.replace("-", " ").title()


def tube_curve(name, points, radius, mat):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 6
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, co in zip(spline.points, points):
        point.co = (*co, 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


reset()
steel = material("galvanized bent steel bar", (0.56, 0.58, 0.55, 1), 0.82, 0.26)
orange = material("painted screw pin orange", (1.0, 0.28, 0.02, 1), 0.25, 0.38)

points = []
for i in range(48):
    a = math.radians(210 - 240 * i / 47)
    points.append((0.060 * math.cos(a), 0, 0.056 + 0.088 * math.sin(a)))
points = [(-0.052, 0, -0.040), (-0.052, 0, -0.018)] + points + [(0.052, 0, -0.018), (0.052, 0, -0.040)]
tube_curve("bent cylindrical steel bar", points, 0.014, steel)

bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=0.010, depth=0.137, location=(0, 0, -0.028), rotation=(0, math.radians(90), 0))
pin = bpy.context.object
pin.name = "separate screw pin through holes"
pin.data.materials.append(orange)

bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.068, 0, -0.028))
tab = bpy.context.object
tab.name = "flat turning tab"
tab.dimensions = (0.006, 0.014, 0.017)
tab.rotation_euler.z = math.radians(88)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
tab.data.materials.append(orange)
bevel = tab.modifiers.new("rounded tab corners", "BEVEL")
bevel.width = 0.002
bevel.segments = 2
tab.modifiers.new("weighted normals", "WEIGHTED_NORMAL")

connector("bow", (0, 0, 0.115), "shackle-bow")
connector("pin", (0, 0, -0.040), "shackle-pin")

bpy.ops.object.light_add(type="AREA", location=(0.25, -0.35, 0.25))
bpy.context.object.data.energy = 190
bpy.context.object.data.size = 0.45
bpy.ops.object.camera_add(location=(0.22, -0.32, 0.18), rotation=(math.radians(63), 0, math.radians(35)))
bpy.context.scene.camera = bpy.context.object

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format="GLB", export_extras=True)
