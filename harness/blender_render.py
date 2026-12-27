import bpy, sys, math, pathlib
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
mode, glb, out, size = a[0], a[1], pathlib.Path(a[2]), int(a[3])
sphere = [float(x) for x in a[4].split(",")] if len(a) > 4 else None   # cx,cy,cz,r fixed per task for final renders
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type in {"LIGHT", "CAMERA"}: bpy.data.objects.remove(o)
pts = [o.matrix_world @ Vector(c) for o in sc.objects if o.type == "MESH" for c in o.bound_box]
if not pts: sys.exit(3)
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
if sphere: C, R = Vector(sphere[:3]), sphere[3]
else: C, R = (lo + hi) / 2, max((hi - lo).length / 2, 1e-6)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 85; cam.data.sensor_width = 36; cam.data.clip_end = 1e5; cam.data.clip_start = R * 0.01
dist = R / math.sin(math.atan(18 / 85)) * 1.03
VIEWS = {"front": (0, -1, 0.08), "right": (1, 0, 0.08), "top": (0, -0.001, 1), "threequarter": (0.75, -1, 0.55)}
if mode == "final": VIEWS = {k: VIEWS[k] for k in ("front", "right", "threequarter")}
sc.render.resolution_x = sc.render.resolution_y = size; sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
def shoot(tag):
    for k, d in VIEWS.items():
        cam.location = C + Vector(d).normalized() * dist
        cam.rotation_euler = (C - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(out / f"{tag}{k}.png"); bpy.ops.render.render(write_still=True)
world = bpy.data.worlds.new("w"); sc.world = world
if mode == "preview":
    sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
    sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.show_shadows = False
    sh.show_object_outline = True; sc.display.render_aa = "5"; world.color = (0.8, 0.8, 0.8)
    for m in bpy.data.materials:
        b = m.node_tree and next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b: m.diffuse_color = b.inputs["Base Color"].default_value
    shoot("")
else:
    sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = 48
    sc.view_settings.view_transform = "AgX"
    world.use_nodes = True; world.node_tree.nodes["Background"].inputs[0].default_value = (0.80, 0.82, 0.85, 1); world.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    for d, p, s in (((-1.2, -1.4, 1.6), 9, 1.6), ((1.6, -0.8, 0.8), 4, 2.0), ((0.3, 1.6, 1.4), 5, 1.5)):
        l = bpy.data.lights.new("k", "AREA"); l.energy = p * 30 * R * R; l.size = s * R
        o = bpy.data.objects.new("k", l); o.location = C + Vector(d) * 2.2 * R; o.rotation_euler = (C - o.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=60 * R, location=(C.x, C.y, min(lo.z, C.z - R) if not sphere else lo.z - 1e-4)); g = bpy.context.object
    gm = bpy.data.materials.new("ground"); gm.use_nodes = True; gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.56, 0.58, 1); gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9; g.data.materials.append(gm)
    shoot("original_")
    clay = bpy.data.materials.new("clay"); clay.use_nodes = True; clay.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.62, 0.56, 0.50, 1); clay.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.75
    for o in sc.objects:
        if o.type == "MESH" and o is not g:
            for i in range(len(o.data.materials)): o.data.materials[i] = clay
            if not o.data.materials: o.data.materials.append(clay)
    shoot("clay_")
