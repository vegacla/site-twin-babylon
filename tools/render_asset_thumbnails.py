import math
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "public" / "assets"
SIZE = 512


def reset_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    bpy.context.scene.render.engine = "BLENDER_EEVEE"
    bpy.context.scene.eevee.taa_render_samples = 32
    bpy.context.scene.render.resolution_x = SIZE
    bpy.context.scene.render.resolution_y = SIZE
    bpy.context.scene.render.film_transparent = True
    bpy.context.scene.view_settings.view_transform = "Filmic"
    bpy.context.scene.view_settings.look = "Medium High Contrast"
    bpy.context.scene.view_settings.exposure = 0
    bpy.context.scene.view_settings.gamma = 1


def import_asset(path):
    bpy.ops.import_scene.gltf(filepath=str(path))
    meshes = [
        obj for obj in bpy.context.scene.objects
        if obj.type == "MESH" and obj.visible_get()
    ]
    if not meshes:
        raise RuntimeError(f"No mesh objects found in {path}")
    return meshes


def bounds(meshes):
    points = []
    for obj in meshes:
        for corner in obj.bound_box:
            points.append(obj.matrix_world @ Vector(corner))

    minimum = Vector((
        min(p.x for p in points),
        min(p.y for p in points),
        min(p.z for p in points),
    ))
    maximum = Vector((
        max(p.x for p in points),
        max(p.y for p in points),
        max(p.z for p in points),
    ))
    return minimum, maximum


def frame_camera(meshes):
    minimum, maximum = bounds(meshes)
    center = (minimum + maximum) * 0.5
    size = max((maximum - minimum).length, 0.2)

    bpy.ops.object.light_add(
        type="AREA",
        location=(
            center.x - size * 1.4,
            center.y - size * 1.8,
            center.z + size * 1.6,
        ),
    )
    light = bpy.context.object
    light.name = "thumbnail key light"
    light.data.energy = 450
    light.data.size = size * 1.5

    bpy.ops.object.camera_add(
        location=(
            center.x + size * 1.25,
            center.y - size * 1.8,
            center.z + size * 0.9,
        ),
        rotation=(math.radians(63), 0, math.radians(35)),
    )
    camera = bpy.context.object
    direction = center - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = size * 1.15
    bpy.context.scene.camera = camera


def render_asset(asset_dir):
    name = asset_dir.name
    glb = asset_dir / f"{name}.glb"
    if not glb.exists():
        return False

    reset_scene()
    meshes = import_asset(glb)
    frame_camera(meshes)

    out = asset_dir / f"{name}-render.png"
    bpy.context.scene.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    print(out)
    return True


def main():
    count = 0
    for asset_dir in sorted(p for p in ASSETS.iterdir() if p.is_dir()):
        if render_asset(asset_dir):
            count += 1
    print(f"Rendered {count} asset thumbnails")


if __name__ == "__main__":
    main()
