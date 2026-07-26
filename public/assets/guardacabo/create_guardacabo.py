import math
from pathlib import Path

import bpy


OUT_DIR = Path(__file__).resolve().parent
OUT_BLEND = str(OUT_DIR / "guardacabo.blend")
OUT_GLB = str(OUT_DIR / "guardacabo.glb")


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
    obj.empty_display_size = 0.040
    obj["typeId"] = type_id
    obj["name"] = name.replace("-", " ").title()


def centerline():
    points = []
    for i in range(54):
        t = i / 53
        a = math.pi * (1 - t)
        upper = math.sin(a)
        half_width = 0.010 + 0.065 * (upper ** 0.55)
        points.append((half_width * math.cos(a), -0.090 + 0.202 * upper))
    return [points[0], *points, points[-1]]


def make_channel_thimble(name, path, width, depth, metal_thickness, mat):
    verts = []
    faces = []
    sections = 9
    profile = []
    for i in range(sections):
        t = -1 + 2 * i / (sections - 1)
        y = t * width / 2
        x = abs(t)
        z_offset = -depth * (1 - x * x)
        profile.append((y, z_offset))

    for i, p in enumerate(path):
        prev = path[max(i - 1, 0)]
        nxt = path[min(i + 1, len(path) - 1)]
        dx = nxt[0] - prev[0]
        dz = nxt[1] - prev[1]
        length = math.hypot(dx, dz) or 1
        nx = -dz / length
        nz = dx / length

        for side in (0, 1):
            offset = metal_thickness if side else 0
            for y, channel_z in profile:
                verts.append((
                    p[0] + nx * (channel_z + offset),
                    y,
                    p[1] + nz * (channel_z + offset),
                ))

    profile_count = len(profile)
    ring_count = profile_count * 2
    for i in range(len(path) - 1):
        for side in range(2):
            base = i * ring_count + side * profile_count
            next_base = (i + 1) * ring_count + side * profile_count
            for j in range(profile_count - 1):
                if side == 0:
                    faces.append((base + j, next_base + j, next_base + j + 1, base + j + 1))
                else:
                    faces.append((base + j + 1, next_base + j + 1, next_base + j, base + j))

        for j in (0, profile_count - 1):
            a = i * ring_count + j
            b = (i + 1) * ring_count + j
            c = (i + 1) * ring_count + profile_count + j
            d = i * ring_count + profile_count + j
            faces.append((a, b, c, d))

    for i in (0, len(path) - 1):
        base = i * ring_count
        for j in range(profile_count - 1):
            faces.append((base + j, base + j + 1, base + profile_count + j + 1, base + profile_count + j))

    mesh = bpy.data.meshes.new(name + " mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    bevel = obj.modifiers.new("soft sheet-metal edges", "BEVEL")
    bevel.width = 0.002
    bevel.segments = 2
    obj.modifiers.new("weighted normals", "WEIGHTED_NORMAL")
    return obj


reset()
steel = material("bent galvanized sheet steel", (0.57, 0.59, 0.55, 1), 0.75, 0.30)

make_channel_thimble(
    "bent sheet-metal open thimble",
    centerline(),
    width=0.034,
    depth=0.014,
    metal_thickness=0.004,
    mat=steel,
)

connector("rope-side", (0, 0, 0.000), "rope-terminal")
connector("hardware-side", (0, 0, 0.090), "mooring-eye")

bpy.ops.object.light_add(type="AREA", location=(0.25, -0.35, 0.25))
bpy.context.object.data.energy = 170
bpy.context.object.data.size = 0.4
bpy.ops.object.camera_add(location=(0.21, -0.31, 0.17), rotation=(math.radians(63), 0, math.radians(35)))
bpy.context.scene.camera = bpy.context.object

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format="GLB", export_extras=True)
