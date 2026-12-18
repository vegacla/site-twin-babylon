import math
import sys
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector

sys.path.append(str(Path(__file__).resolve().parent))

from _asset_build_parser import load_asset_build_spec  # noqa: E402
from _blender_helpers import (  # noqa: E402
    connector,
    curve_tube,
    cube,
    cylinder,
    export_asset,
    material,
    reset_scene,
)


def dimensions_tuple(dimensions):
    return (
        dimensions["width"],
        dimensions["height"],
        dimensions["depth"],
    )


def make_materials(spec):
    mats = {}
    for item in spec.get("materials", []):
        color = item["color"]
        alpha = color[3] if len(color) == 4 else 1
        mats[item["id"]] = material(
            item["id"],
            color,
            item.get("metallic", 0),
            item.get("roughness", 0.45),
            alpha,
        )
    return mats


def apply_quaternion(obj, quat):
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Quaternion((quat[3], quat[0], quat[1], quat[2]))


def quat_from_spec(quat):
    return Quaternion((quat[3], quat[0], quat[1], quat[2]))


def direction_vector(axis):
    sign = -1 if axis.startswith("-") else 1
    name = axis[-1]
    values = {
        "X": (1, 0, 0),
        "Y": (0, 1, 0),
        "Z": (0, 0, 1),
    }[name]
    return Vector((values[0] * sign, values[1] * sign, values[2] * sign))


def local_direction(world_axis, rot):
    return quat_from_spec(rot).inverted() @ direction_vector(world_axis)


def sign_from(value):
    return 1 if value >= 0 else -1


def part_transform(part):
    transform = part["transform"]
    return transform["position"], transform["rotation"]


def parent_to_root(root, children, loc, rot):
    for obj in children:
        obj.parent = root
    root.location = loc
    apply_quaternion(root, rot)
    return root


def build_box_part(part, mat):
    loc, rot = part_transform(part)
    geometry = part["geometry"]
    obj = cube(
        part["name"],
        loc,
        dimensions_tuple(part["dimensionsMeters"]),
        mat,
        geometry.get("bevel", 0),
    )
    apply_quaternion(obj, rot)
    return obj


def build_cylinder_part(part, mat):
    loc, rot = part_transform(part)
    dims = part["dimensionsMeters"]
    geometry = part["geometry"]
    obj = cylinder(
        part["name"],
        geometry.get("radius", min(dims["width"], dims["height"]) / 2),
        dims["depth"],
        loc,
        mat,
        48,
        (math.radians(90), 0, 0),
    )
    apply_quaternion(obj, rot)
    return obj


def build_hollow_cylinder_part(part, mat):
    loc, rot = part_transform(part)
    dims = part["dimensionsMeters"]
    geometry = part["geometry"]
    outer_radius = geometry.get("outerRadius", geometry.get("radius", min(dims["width"], dims["height"]) / 2))
    inner_radius = geometry["innerRadius"]
    depth = dims["depth"]

    obj = cylinder(part["name"], outer_radius, depth, loc, mat, 64)
    cutter = cylinder(f"{part['name']} bore cutter", inner_radius, depth * 1.1, loc, mat, 64)
    apply_quaternion(obj, rot)
    apply_quaternion(cutter, rot)

    boolean = obj.modifiers.new("real bore", "BOOLEAN")
    boolean.operation = "DIFFERENCE"
    boolean.object = cutter
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=boolean.name)
    bpy.data.objects.remove(cutter, do_unlink=True)
    return obj


def build_c_channel_part(part, mat):
    loc, rot = part_transform(part)
    dims = part["dimensionsMeters"]
    geometry = part["geometry"]
    wall = geometry.get("wallThickness", 0.008)
    bevel = geometry.get("bevel", 0)
    opening = local_direction(part["physicalRole"]["openSide"], rot)
    web_x = -sign_from(opening.x) * (dims["width"] / 2 - wall / 2)

    root = bpy.data.objects.new(part["name"], None)
    bpy.context.collection.objects.link(root)

    web = cube(
        f"{part['name']} web",
        (web_x, 0, 0),
        (wall, dims["height"], dims["depth"]),
        mat,
        bevel,
    )
    top = cube(
        f"{part['name']} top flange",
        (0, dims["height"] / 2 - wall / 2, 0),
        (dims["width"], wall, dims["depth"]),
        mat,
        bevel,
    )
    bottom = cube(
        f"{part['name']} bottom flange",
        (0, -dims["height"] / 2 + wall / 2, 0),
        (dims["width"], wall, dims["depth"]),
        mat,
        bevel,
    )

    return parent_to_root(root, (web, top, bottom), loc, rot)


def build_lug_part(part, mat):
    loc, rot = part_transform(part)
    dims = part["dimensionsMeters"]
    geometry = part["geometry"]
    obj = cube(
        part["name"],
        loc,
        dimensions_tuple(dims),
        mat,
        geometry.get("bevel", 0),
    )
    apply_quaternion(obj, rot)

    radius = geometry.get("holeRadius")
    if radius:
        cylinder(
            f"{part['name']} hole marker",
            radius,
            dims["depth"] * 1.1,
            loc,
            mat,
            32,
            (math.radians(90), 0, 0),
        )
    return obj


def build_tube_path_part(part, mat):
    loc, rot = part_transform(part)
    geometry = part["geometry"]
    obj = curve_tube(part["name"], geometry["points"], geometry["tubeRadius"], mat, geometry.get("resolution", 4))
    obj.location = loc
    apply_quaternion(obj, rot)
    return obj


PART_BUILDERS = {
    "box": build_box_part,
    "cylinder": build_cylinder_part,
    "hollow-cylinder": build_hollow_cylinder_part,
    "c-channel": build_c_channel_part,
    "lug": build_lug_part,
    "tube-path": build_tube_path_part,
}


def connector_manifest(conn):
    return {
        "id": conn["id"],
        "name": conn["name"],
        "typeId": conn["typeId"],
        "source": "blender-node",
        "transform": {
            "position": conn["position"],
            "rotation": conn["rotation"],
        },
    }


def build_from_spec(spec):
    reset_scene()
    mats = make_materials(spec)

    for part in spec.get("parts", []):
        primitive = part["geometry"]["primitive"]
        builder = PART_BUILDERS.get(primitive)
        if not builder:
            raise ValueError(f"Unsupported part primitive: {primitive}")
        builder(part, mats[part["materialId"]])

    connectors = []
    for item in spec.get("connectors", []):
        connector(item["id"], item["position"], item["typeId"])
        connectors.append(connector_manifest(item))

    export_asset(
        spec["id"],
        connectors,
        dimensions_tuple(spec["dimensionsMeters"]),
        {
            "schemaVersion": spec["schemaVersion"],
            "id": spec["id"],
            "name": spec["name"],
            "assetTypeId": spec["assetTypeId"],
            "spatial": spec["spatial"],
        },
    )


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not argv:
        raise SystemExit("Usage: blender --background --python build_asset_from_spec.py -- specs/asset.asset-build.json")

    spec = load_asset_build_spec(argv[0])
    build_from_spec(spec)


if __name__ == "__main__":
    main()
