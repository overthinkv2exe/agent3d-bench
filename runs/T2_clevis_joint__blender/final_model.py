import bpy, bmesh
from math import cos, sin, pi, asin, radians
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

SEG = 96
PZ = 1.5


def circle(cx, cy, r, n=SEG):
    return [(cx + r * cos(2 * pi * i / n), cy + r * sin(2 * pi * i / n)) for i in range(n)]


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * cos(a0 + (a1 - a0) * i / n), cy + r * sin(a0 + (a1 - a0) * i / n))
            for i in range(n + 1)]


def material(name, rgb, metallic, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*rgb, 1)
    return m


def cap(bm, loops, to3d):
    """Planar face with holes; loops[0] is the outline."""
    pts = [[Vector((x, y, 0)) for x, y in lp] for lp in loops]
    flat = [bm.verts.new(to3d(x, y)) for lp in loops for x, y in lp]
    for t in tessellate_polygon(pts):
        bm.faces.new([flat[i] for i in t])


def wall(bm, loop, a, b, skip=(), smooth=False):
    """Side wall between two mappings of a closed loop."""
    n = len(loop)
    va = [bm.verts.new(a(*p)) for p in loop]
    vb = [bm.verts.new(b(*p)) for p in loop]
    for i in range(n):
        if i in skip:
            continue
        j = (i + 1) % n
        f = bm.faces.new((va[i], va[j], vb[j], vb[i]))
        # only short facets belong to curved surfaces
        f.smooth = (Vector(loop[i]) - Vector(loop[j])).length < 0.05


def finish(bm, name, mat):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges:
        assert len(e.link_faces) == 2, (name, [v.co[:] for v in e.verts])
        f, g = e.link_faces
        e.smooth = f.smooth and g.smooth and e.calc_face_angle() < radians(30)
    assert bm.calc_volume(signed=True) > 0
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)


def at_y(y):
    return lambda x, z: (x, y, z)


def at_z(z):
    return lambda x, y: (x, y, z)


def prism_y(bm, loops, y0, y1, skip=()):
    for y in (y0, y1):
        cap(bm, loops, at_y(y))
    for k, lp in enumerate(loops):
        wall(bm, lp, at_y(y0), at_y(y1), skip if k == 0 else ())


paint = material("painted_blue", (0.05, 0.16, 0.33), 0.0, 0.45)
orange = material("painted_orange", (0.85, 0.27, 0.04), 0.0, 0.42)
steel = material("steel", (0.62, 0.64, 0.67), 0.6, 0.32)
brass = material("brass", (0.80, 0.56, 0.16), 0.6, 0.35)

# ---- base: plate top is pierced by the lug footprints, so all is one shell
T = 0.3
bm = bmesh.new()
outline = [(-2, -1), (2, -1), (2, 1), (-2, 1)]
bolts = [circle(sx * 1.7, sy * 0.7, 0.15, 64) for sx in (-1, 1) for sy in (-1, 1)]
lugs = [(-0.65, -0.35), (0.35, 0.65)]
feet = [[(-0.5, a), (0.5, a), (0.5, b), (-0.5, b)] for a, b in lugs]
cap(bm, [outline] + bolts, at_z(0))
cap(bm, [outline] + bolts + feet, at_z(T))
for lp in [outline] + bolts:
    wall(bm, lp, at_z(0), at_z(T))
lug = [(-0.5, T), (0.5, T)] + arc(0, PZ, 0.5, 0, pi, SEG // 2)
for a, b in lugs:
    prism_y(bm, [lug, circle(0, PZ, 0.26)], a, b, skip=(0,))
finish(bm, "base", paint)

# ---- arm
bm = bmesh.new()
t = asin(0.2 / 0.45)
prof = arc(0, PZ, 0.45, t, 2 * pi - t, 84) + [(3, 1.3), (3, 1.7)]
prism_y(bm, [prof, circle(0, PZ, 0.26), circle(2.7, PZ, 0.15, 64)], -0.3, 0.3)
finish(bm, "arm", orange)

# ---- pin: shaft + head
bm = bmesh.new()
shaft, head = circle(0, PZ, 0.25), circle(0, PZ, 0.40)
cap(bm, [head], at_y(-0.95))
wall(bm, head, at_y(-0.95), at_y(-0.8))
cap(bm, [head, shaft], at_y(-0.8))
wall(bm, shaft, at_y(-0.8), at_y(0.9))
cap(bm, [shaft], at_y(0.9))
finish(bm, "pin", steel)

# ---- clip
bm = bmesh.new()
prism_y(bm, [circle(0, PZ, 0.38), circle(0, PZ, 0.26)], 0.70, 0.80)
finish(bm, "clip", brass)
