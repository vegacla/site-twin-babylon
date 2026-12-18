import json
import math
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parent


def reset_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.length_unit = "METERS"
    bpy.context.scene.unit_settings.scale_length = 1.0


def material(name, color, metallic=0.0, roughness=0.45, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color[:3], alpha)
    mat.use_nodes = True
    bsdf = next(node for node in mat.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = mat.diffuse_color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if alpha < 1:
        bsdf.inputs["Alpha"].default_value = alpha
        mat.blend_method = "BLEND"
    return mat


def connector(name, loc, type_id, size=0.12, rotation=(math.radians(90), 0, 0)):
    bpy.ops.object.empty_add(type="ARROWS", location=loc, rotation=rotation)
    obj = bpy.context.object
    obj.name = f"CONNECTOR__{name}"
    obj.empty_display_size = size
    obj["typeId"] = type_id
    obj["name"] = name.replace("-", " ").title()
    return obj


def cube(name, loc, dims, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("soft edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new("weighted normals", "WEIGHTED_NORMAL")
    return obj


def cylinder(name, radius, depth, loc, mat, vertices=48, rotation=(0, 0, 0)):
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


def curve_tube(name, points, radius, mat, resolution=3):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = resolution
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, co in zip(spline.points, points):
        point.co = (*co, 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def export_asset(asset_name, connectors, dimensions, manifest_base=None):
    out = ROOT / asset_name
    out.mkdir(exist_ok=True)

    blend = out / f"{asset_name}.blend"
    glb = out / f"{asset_name}.glb"
    render = out / f"{asset_name}-render.png"
    manifest = out / f"{asset_name}.json"

    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", export_extras=True)

    bpy.ops.object.light_add(type="AREA", location=(3, -5, 4))
    light = bpy.context.object
    light.data.energy = 520
    light.data.size = 4

    bpy.ops.object.light_add(type="AREA", location=(-3, 4, 3))
    fill = bpy.context.object
    fill.data.energy = 120
    fill.data.size = 5

    bpy.ops.object.camera_add(location=(4.2, -5.6, 3.2))
    camera = bpy.context.object
    look_at(camera, (0, 0, 0))
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = max(max(dimensions) * 1.8, 0.8)
    bpy.context.scene.camera = camera

    engines = [item.identifier for item in bpy.context.scene.render.bl_rna.properties["engine"].enum_items]
    bpy.context.scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    bpy.context.scene.render.resolution_x = 900
    bpy.context.scene.render.resolution_y = 650
    bpy.context.scene.render.film_transparent = True
    bpy.context.scene.render.image_settings.file_format = "PNG"
    bpy.context.scene.view_settings.view_transform = "Standard"
    bpy.context.scene.view_settings.look = "None"
    bpy.context.scene.view_settings.exposure = 0
    bpy.context.scene.view_settings.gamma = 1
    bpy.context.scene.world.color = (0.60, 0.64, 0.68)
    bpy.context.scene.world.use_nodes = True
    bg = bpy.context.scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.60, 0.64, 0.68, 1)
        bg.inputs["Strength"].default_value = 0.8
    bpy.ops.render.render(write_still=True)
    bpy.data.images["Render Result"].save_render(str(render))

    base = manifest_base or {
        "schemaVersion": "1.0.0",
        "id": asset_name,
        "name": asset_name.replace("-", " "),
        "assetTypeId": asset_name,
        "spatial": {
            "unit": "meter",
            "upAxis": "Y",
            "forwardAxis": "Z",
            "handedness": "right",
        },
    }

    manifest.write_text(json.dumps({
        **base,
        "model": {
            "file": f"{asset_name}.glb",
            "thumbnail": f"{asset_name}-render.png",
            "dimensionsMeters": {
                "width": dimensions[0],
                "height": dimensions[1],
                "depth": dimensions[2],
            },
        },
        "connectors": connectors,
        "allowedConnections": [],
    }, indent=2), encoding="utf8")
