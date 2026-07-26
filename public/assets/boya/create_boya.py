import bpy
from pathlib import Path
from math import radians
from mathutils import Vector


OUT_DIR = Path(__file__).resolve().parent
OUT_BLEND = str(OUT_DIR / "boya.blend")
OUT_RENDER = str(OUT_DIR / "boya-render.png")
OUT_GLB = str(OUT_DIR / "boya.glb")


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()


def material(name, color, metallic=0.0, roughness=0.45):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(node for node in mat.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


orange = material("rotomolded buoy orange", (1.0, 0.45, 0.0, 1), 0, 0.42)
metal = material("grey metal rings", (0.42, 0.42, 0.42, 1), 0.8, 0.25)


def bevel(obj, width, segments=3):
    mod = obj.modifiers.new("soft molded radius", "BEVEL")
    mod.width = width
    mod.segments = segments
    obj.modifiers.new("weighted normals", "WEIGHTED_NORMAL")


def cube(name, loc, dims, mat, radius=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if radius:
        bevel(obj, radius, 5)
    return obj


# Main buoy: 3000 L conical style, floating at origin.
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.78, depth=0.62, location=(0, 0, 0.36))
top = bpy.context.object
top.name = "boya cylindrical upper body"
top.data.materials.append(orange)
bevel(top, 0.045, 5)

bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.18, radius2=0.78, depth=1.05, location=(0, 0, -0.475), rotation=(0, 0, radians(15)))
cone = bpy.context.object
cone.name = "boya faceted lower cone"
cone.data.materials.append(orange)
bevel(cone, 0.025, 2)

bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=24, location=(0, 0, 0.72))
dome = bpy.context.object
dome.name = "boya rounded top cap"
dome.scale = (0.72, 0.72, 0.16)
dome.data.materials.append(orange)
bevel(dome, 0.005, 2)

# Small necks for lifting rings.
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.13, depth=0.12, location=(0, 0, 0.88))
top_neck = bpy.context.object
top_neck.name = "top ring lug base"
top_neck.data.materials.append(orange)
bevel(top_neck, 0.018, 3)

bpy.ops.mesh.primitive_torus_add(major_radius=0.18, minor_radius=0.018, major_segments=48, minor_segments=8, location=(0, 0, 1.03), rotation=(radians(90), 0, 0))
top_ring = bpy.context.object
top_ring.name = "top metal lifting ring"
top_ring.data.materials.append(metal)

lug_mesh = bpy.data.meshes.new("centered lower lug mesh")
lug_verts = [
    (-0.13, 0, -0.985),
    (0.13, 0, -0.985),
    (0.12, 0, -1.055),
    (0.08, 0, -1.17),
    (0.00, 0, -1.235),
    (-0.08, 0, -1.17),
    (-0.12, 0, -1.055),
]
lug_mesh.from_pydata(lug_verts, [], [(0, 1, 2, 3, 4, 5, 6)])
lug_mesh.update()
bottom_lug = bpy.data.objects.new("centered lower triangular lug", lug_mesh)
bpy.context.collection.objects.link(bottom_lug)
bottom_lug.data.materials.append(metal)
solid = bottom_lug.modifiers.new("lug thickness", "SOLIDIFY")
solid.thickness = 0.085
solid.offset = 0
bpy.context.view_layer.objects.active = bottom_lug
bpy.ops.object.modifier_apply(modifier=solid.name)
bevel(bottom_lug, 0.015, 4)

bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.045, depth=0.16, location=(0, 0, -1.135), rotation=(radians(90), 0, 0))
hole_cutter = bpy.context.object
hole_boolean = bottom_lug.modifiers.new("real centered hole", "BOOLEAN")
hole_boolean.operation = "DIFFERENCE"
hole_boolean.object = hole_cutter
bpy.context.view_layer.objects.active = bottom_lug
bpy.ops.object.modifier_apply(modifier=hole_boolean.name)
bpy.data.objects.remove(hole_cutter, do_unlink=True)

bpy.ops.mesh.primitive_torus_add(major_radius=0.047, minor_radius=0.006, major_segments=40, minor_segments=8, location=(0, -0.045, -1.135), rotation=(radians(90), 0, 0))
hole_rim = bpy.context.object
hole_rim.name = "thin centered lower lug rim"
hole_rim.data.materials.append(metal)

bpy.ops.object.empty_add(type="ARROWS", location=(0, -0.045, -1.135), rotation=(radians(90), 0, 0))
connector = bpy.context.object
connector.name = "CONNECTOR__bottom-mooring-eye"
connector.empty_display_size = 0.18
connector["typeId"] = "mooring-eye"
connector["name"] = "Bottom mooring eye"

def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


bpy.ops.object.light_add(type="AREA", location=(-1.5, -2.8, 2.8))
light = bpy.context.object
light.name = "large soft product light"
light.data.energy = 520
light.data.size = 3.2

bpy.ops.object.camera_add(location=(2.6, -3.3, 1.45))
camera = bpy.context.object
look_at(camera, (0, 0, 0.05))
camera.data.type = "ORTHO"
camera.data.ortho_scale = 3.75
bpy.context.scene.camera = camera

engines = [item.identifier for item in bpy.context.scene.render.bl_rna.properties["engine"].enum_items]
bpy.context.scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
bpy.context.scene.eevee.taa_render_samples = 64
bpy.context.scene.render.resolution_x = 900
bpy.context.scene.render.resolution_y = 650
bpy.context.scene.render.film_transparent = True
bpy.context.scene.world.color = (1, 1, 1)

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format="GLB", export_extras=True)
bpy.ops.render.render(write_still=True)
bpy.data.images["Render Result"].save_render(OUT_RENDER)
