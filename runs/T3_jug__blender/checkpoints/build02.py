import bpy, bmesh, math
from mathutils import Vector

NSEG = 176
WALL = 0.10
FLOOR = 0.17

# ---------- outer profile: C2 quintic Hermite pieces (z, r, r', r'') ----------
KN = [(0.0, 0.60, 0.56, 0.0), (1.1, 1.0, 0.0, -1.45),
      (2.3, 0.50, 0.0, 1.5), (3.0, 0.65, 0.34, 0.2)]

def R(z):
    z = max(-0.1, min(3.1, z))
    k = 0 if z < KN[1][0] else (1 if z < KN[2][0] else 2)
    z0, p0, v0, a0 = KN[k]
    z1, p1, v1, a1 = KN[k + 1]
    h = z1 - z0
    t = (z - z0) / h
    v0, v1, a0, a1 = v0 * h, v1 * h, a0 * h * h, a1 * h * h
    t2, t3 = t * t, t ** 3
    t4, t5 = t ** 4, t ** 5
    return (p0 * (1 - 10*t3 + 15*t4 - 6*t5) + v0 * (t - 6*t3 + 8*t4 - 3*t5)
            + a0 * (t2 - 3*t3 + 3*t4 - t5) / 2 + a1 * (t3 - 2*t4 + t5) / 2
            + v1 * (-4*t3 + 7*t4 - 3*t5) + p1 * (10*t3 - 15*t4 + 6*t5))

def dR(z):
    return (R(z + 1e-4) - R(z - 1e-4)) / 2e-4

def spout(th, z):
    """radial pull towards -X, with a slight pinch either side"""
    s = max(0.0, (z - 2.28) / (3.0 - 2.28))
    w = s * s * (1.6 - 0.6 * s)
    phi = abs((th - math.pi + math.pi) % (2 * math.pi) - math.pi)
    g = math.exp(-(phi / 0.40) ** 2)
    pinch = math.exp(-((phi - 0.95) / 0.33) ** 2)
    return w * (0.262 * g - 0.022 * pinch)

def P(th, z):
    r = R(z) + spout(th, z)
    return Vector((r * math.cos(th), r * math.sin(th), z))

def frame(th, z):
    e = 1e-4
    u = (P(th, z + e) - P(th, z - e)).normalized()
    a = (P(th + e, z) - P(th - e, z)).normalized()
    return a.cross(u).normalized(), u

# ---------- body ----------
def column(th):
    rad = Vector((math.cos(th), math.sin(th), 0))
    ze = 2.95
    for _ in range(12):                       # crest of the round lip lands on z = 3
        n, u = frame(th, ze)
        ze += 3.0 - (ze - WALL / 2 * n.z + WALL / 2)
    pts = []
    # recessed underside and rounded foot ring
    for r, z in ((0.22, 0.025), (0.42, 0.025), (0.475, 0.022), (0.495, 0.012), (0.51, 0.003), (0.525, 0.0),
                 (0.55, 0.0)):
        pts.append(rad * r + Vector((0, 0, z)))
    fr, zf = 0.035, 0.035
    rf = R(zf)
    for i in range(0, 6):
        a = math.pi / 2 * i / 6
        pts.append(rad * (rf - fr + fr * math.sin(a)) + Vector((0, 0, zf - fr * math.cos(a))))
    N = 100
    zs = [zf + (ze - zf) * i / N for i in range(N + 1)]
    pts += [P(th, z) for z in zs]
    n, u = frame(th, ze)
    c = P(th, ze) - n * WALL / 2
    for i in range(1, 12):
        a = math.pi * i / 12
        pts.append(c + (n * math.cos(a) + u * math.sin(a)) * WALL / 2)
    zlow = 0.42
    last = None
    for z in reversed(zs):
        if z < zlow:
            break
        n, u = frame(th, z)
        last = P(th, z) - n * WALL
        lu = u
        pts.append(last)
    # inner floor fillet (cubic Bezier), then the flat floor
    r0, z0 = last.dot(rad), last.z
    tr, tz = lu.dot(rad), lu.z
    L = (z0 - FLOOR) * 0.75
    B = [(r0, z0), (r0 - tr * L, z0 - tz * L), (0.46, FLOOR), (0.28, FLOOR)]
    for i in range(1, 15):
        t = i / 14
        k = ((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3)
        pts.append(rad * sum(a*b[0] for a, b in zip(k, B)) + Vector((0, 0, sum(a*b[1] for a, b in zip(k, B)))))
    pts.append(rad * 0.13 + Vector((0, 0, FLOOR)))
    return pts

def mesh_obj(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob

cols = [column(2 * math.pi * i / NSEG) for i in range(NSEG)]
M = len(cols[0])
V = [p for c in cols for p in c]
F = []
for i in range(NSEG):
    j = (i + 1) % NSEG
    for k in range(M - 1):
        F.append((i*M + k, j*M + k, j*M + k + 1, i*M + k + 1))
b0 = len(V); V.append(Vector((0, 0, 0.025)))
b1 = len(V); V.append(Vector((0, 0, FLOOR)))
for i in range(NSEG):
    j = (i + 1) % NSEG
    F.append((b0, j*M, i*M))
    F.append((b1, i*M + M - 1, j*M + M - 1))
jug = mesh_obj("jug", V, F)

# ---------- handle: oval sweep whose ends flare into the wall ----------
S1 = [(0.36, 2.405), (0.80, 2.51), (1.212, 2.50), (1.212, 2.06)]
S2 = [(1.212, 2.06), (1.212, 1.72), (1.09, 1.57), (0.74, 1.35)]

def bez(B, t):
    k = ((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3)
    return Vector((sum(a*b[0] for a, b in zip(k, B)), 0, sum(a*b[1] for a, b in zip(k, B))))

line = [bez(S1, i / 400) for i in range(400)] + [bez(S2, i / 400) for i in range(401)]
acc = [0.0]
for a, b in zip(line, line[1:]):
    acc.append(acc[-1] + (b - a).length)
LEN = acc[-1]

import bisect
def path(s):
    s = max(1e-6, min(LEN - 1e-6, s))
    i = min(len(line) - 2, bisect.bisect_right(acc, s) - 1)
    f = (s - acc[i]) / (acc[i+1] - acc[i])
    i0, i1 = max(0, i - 4), min(len(line) - 1, i + 5)
    return line[i].lerp(line[i+1], f), (line[i1] - line[i0]).normalized()

def depth(p):          # signed distance to the outer wall, >0 outside
    return (math.hypot(p.x, p.y) - R(p.z)) / math.sqrt(1 + dR(p.z) ** 2)

FL, FW = 0.22, 0.075     # flare length along the handle, extra radius at the wall
def flare(d):
    d = max(0.006, d)
    return 0.0 if d >= FL else FW * (1 - math.sqrt(1 - (1 - d / FL) ** 2))
FMAX = flare(0)
SINK = 0.045

def pt(s, a, off):
    c, t = path(s)
    n = Vector((t.z, 0, -t.x))
    d = n * math.cos(a) * 0.088 + Vector((0, 1, 0)) * math.sin(a) * 0.135
    e = (n * math.cos(a) + Vector((0, 1, 0)) * math.sin(a))
    return c + d + e * off

HS, HL = 56, 130
rings = [[None] * HS for _ in range(HL + 1)]
for i in range(HS):
    a = 2 * math.pi * i / HS
    ends = []
    for lo, hi in ((0.0, 0.5), (LEN, LEN - 0.5)):
        for _ in range(40):
            m = (lo + hi) / 2
            if depth(pt(m, a, FMAX)) < -SINK:
                lo = m
            else:
                hi = m
        ends.append(lo)
    for j in range(HL + 1):
        x = j / HL
        x = x - 0.11 * math.sin(2 * math.pi * x)      # denser near the joints
        s = ends[0] + (ends[1] - ends[0]) * x
        lo, hi = 0.0, FMAX
        for _ in range(30):
            m = (lo + hi) / 2
            if flare(depth(pt(s, a, m))) > m:
                lo = m
            else:
                hi = m
        rings[j][i] = pt(s, a, (lo + hi) / 2)

HV = [p for r in rings for p in r]
HF = []
for j in range(HL):
    for i in range(HS):
        k = (i + 1) % HS
        HF.append((j*HS + i, j*HS + k, (j+1)*HS + k, (j+1)*HS + i))

def sink(p):
    r = R(p.z) - SINK * math.sqrt(1 + dR(p.z) ** 2)
    q = Vector((p.x, p.y, 0)).normalized() * r
    return Vector((q.x, q.y, p.z))

for j in (0, HL):
    base = j * HS
    c = sum(rings[j], Vector()) / HS
    for f in (0.7, 0.35):
        nb = len(HV)
        HV += [sink(c.lerp(p, f)) for p in rings[j]]
        for i in range(HS):
            k = (i + 1) % HS
            q = (base + i, base + k, nb + k, nb + i)
            HF.append(q)
        base = nb
    nb = len(HV)
    HV.append(sink(c))
    for i in range(HS):
        HF.append((base + i, base + (i + 1) % HS, nb))
handle = mesh_obj("handle_tmp", HV, HF)

# ---------- fuse ----------
md = jug.modifiers.new("fuse", 'BOOLEAN')
md.operation = 'UNION'
md.solver = 'EXACT'
md.object = handle
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(jug.evaluated_get(dg))
jug.modifiers.clear()
jug.data = me
me.name = "jug"
bpy.data.objects.remove(handle, do_unlink=True)

# relax the joint so the clay looks luted on rather than intersected
bm = bmesh.new()
bm.from_mesh(me)
def outside(v):
    return v.co.x > 0.3 and 1.0 < v.co.z < 2.8 and depth(v.co) > -0.01
near = [v for v in bm.verts if outside(v) and abs(v.co.y) < 0.33
        and depth(v.co) < 0.035 and (1.15 < v.co.z < 1.85 or 2.12 < v.co.z < 2.7)]
seam = {v for v in near if any(len(f.verts) != 4 for f in v.link_faces)}
grow = set(seam)
for _ in range(3):
    grow |= {e.other_vert(v) for v in list(grow) for e in v.link_edges}
grow = [v for v in grow if outside(v)]
for _ in range(12):
    bmesh.ops.smooth_vert(bm, verts=grow, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
for f in bm.faces:
    f.smooth = True
print("seam", len(seam), "relaxed", len(grow),
      "nonmanifold", sum(not e.is_manifold for e in bm.edges),
      "short edges", sum(e.calc_length() < 1e-4 for e in bm.edges))
bm.to_mesh(me)
bm.free()

# ---------- glaze ----------
mat = bpy.data.materials.new("celadon_glaze")
mat.use_nodes = True
bs = mat.node_tree.nodes["Principled BSDF"]
col = (0.13, 0.33, 0.34, 1)
bs.inputs["Base Color"].default_value = col
bs.inputs["Roughness"].default_value = 0.22
bs.inputs["Metallic"].default_value = 0.0
mat.diffuse_color = col
me.materials.clear()
me.materials.append(mat)
for p in me.polygons:
    p.material_index = 0

CLOSEUP = True
if CLOSEUP:
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not (v.co.x > 0.2 and abs(v.co.y) < 0.45 and 1.05 < v.co.z < 2.75)], context='VERTS')
    bm.to_mesh(me); bm.free()
