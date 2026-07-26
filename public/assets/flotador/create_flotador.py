import bpy
from mathutils import Vector


OUT_BLEND = r"C:\Users\ceva2\Documents\Codigo\site-twin\assets\flotador\flotador.blend"
OUT_RENDER = r"C:\Users\ceva2\Documents\Codigo\site-twin\assets\flotador\flotador-render.png"
OUT_GLB = r"C:\Users\ceva2\Documents\Codigo\site-twin\assets\flotador\flotador.glb"


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()


def material(name, color, roughness=0.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(node for node in mat.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


grey = material("rotomolded medium density polyethylene grey", (0.42, 0.42, 0.37, 1), 0.62)
dark = material("recess shadow grey", (0.12, 0.12, 0.105, 1), 0.78)


def cube(name, loc, dims, mat, bevel=0.035):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("soft rotomold bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 5
        obj.modifiers.new("weighted normals", "WEIGHTED_NORMAL")
    return obj


# Real proportions in meters: 1.98 x 1.00 x 0.70.
body = cube("flotador rounded monoblock", (0, 0, 0), (1.98, 1.00, 0.70), grey, 0)

# The reference has recessed grooves on top, not raised ribs.
for i, x in enumerate((-0.34, 0.0, 0.34), 1):
    cutter = cube(f"temporary groove cutter {i}", (x, 0, 0.37), (0.13, 1.20, 0.20), grey, 0)
    boolean = body.modifiers.new(f"cut groove {i}", "BOOLEAN")
    boolean.operation = "DIFFERENCE"
    boolean.object = cutter
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier=boolean.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

body_bevel = body.modifiers.new("large molded corner radius", "BEVEL")
body_bevel.width = 0.075
body_bevel.segments = 10
body.modifiers.new("smooth molded normals", "WEIGHTED_NORMAL")

def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


bpy.ops.object.light_add(type="AREA", location=(0.4, -2.5, 2.7))
light = bpy.context.object
light.name = "large soft floating product light"
light.data.energy = 450
light.data.size = 3.2

bpy.ops.object.camera_add(location=(1.9, -1.7, 1.25))
camera = bpy.context.object
look_at(camera, (0, 0, 0.08))
camera.data.lens = 45
bpy.context.scene.camera = camera

engines = [item.identifier for item in bpy.context.scene.render.bl_rna.properties["engine"].enum_items]
bpy.context.scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
bpy.context.scene.eevee.taa_render_samples = 64
bpy.context.scene.render.resolution_x = 900
bpy.context.scene.render.resolution_y = 650
bpy.context.scene.render.film_transparent = True
bpy.context.scene.world.color = (1, 1, 1)

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format="GLB")
bpy.ops.render.render(write_still=True)
bpy.data.images["Render Result"].save_render(OUT_RENDER)
