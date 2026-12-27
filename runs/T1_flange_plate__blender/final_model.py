import bpy
from math import cos, sin, pi
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

HX, HY, HZ = 2.0, 1.0, 0.2
HOLES = [(0, 0, 0.5, 128)] + [(sx * 1.4, sy * 0.5, 0.25, 96) for sx in (1, -1) for sy in (1, -1)]

# Outer loop is counter-clockwise, hole loops clockwise: material is always on the left.
loops = [[(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)]]
for cx, cy, r, n in HOLES:
    loops.append([(cx + r * cos(-2 * pi * i / n), cy + r * sin(-2 * pi * i / n)) for i in range(n)])

pts = [p for l in loops for p in l]
N = len(pts)
verts = [(x, y, HZ) for x, y in pts] + [(x, y, -HZ) for x, y in pts]
faces, smooth = [], []

for a, b, c in tessellate_polygon([[Vector((x, y, 0)) for x, y in l] for l in loops]):
    (ax, ay), (bx, by), (cx, cy) = pts[a], pts[b], pts[c]
    if (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) < 0:
        b, c = c, b
    faces += [(a, b, c), (a + N, c + N, b + N)]
    smooth += [False, False]

base = 0
for li, l in enumerate(loops):
    n = len(l)
    for i in range(n):
        a, b = base + i, base + (i + 1) % n
        faces.append((a + N, b + N, b, a))
        smooth.append(li > 0)
    base += n

me = bpy.data.meshes.new("flange")
me.from_pydata(verts, [], faces)
me.polygons.foreach_set("use_smooth", smooth)
# Crisp rims: every edge lying in the top or bottom plane is sharp.
for e in me.edges:
    i, j = e.vertices
    e.use_edge_sharp = (i < N) == (j < N)
me.validate()
me.update()

mat = bpy.data.materials.new("machined_steel")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.56, 0.58, 0.61, 1)
bsdf.inputs["Metallic"].default_value = 1.0
bsdf.inputs["Roughness"].default_value = 0.38
me.materials.append(mat)

ob = bpy.data.objects.new("flange", me)
bpy.context.scene.collection.objects.link(ob)
