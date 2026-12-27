import bpy, bmesh, math, random
from math import sin, cos, pi, radians
random.seed(4)

# ---------------------------------------------------------------- materials
def mat(name, rgb, rough=0.88):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*rgb, 1)
    return m

WALL = [mat("sandstone_a", (0.50, 0.37, 0.235)), mat("sandstone_b", (0.41, 0.285, 0.17)),
        mat("sandstone_c", (0.60, 0.465, 0.315))]
MORTAR = mat("mortar_shadow", (0.17, 0.13, 0.095))
LIME = mat("limestone_light", (0.68, 0.61, 0.49))
LIME2 = mat("limestone_warm", (0.60, 0.52, 0.40))
RED = mat("sandstone_red", (0.41, 0.215, 0.135))
GREY = [mat("greystone_a", (0.40, 0.375, 0.335)), mat("greystone_b", (0.34, 0.317, 0.282)),
        mat("greystone_c", (0.46, 0.43, 0.385))]

# ---------------------------------------------------------------- helpers
def to_obj(name, bm, mats, smooth=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=radians(smooth))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o

def loft(bm, rings):
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])

def prism(bm, pts, f0, f1):
    loft(bm, [[f0(*p) for p in pts], [f1(*p) for p in pts]])

def box(bm, x0, x1, y0, y1, z0, z1):
    loft(bm, [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)])

def bevel(bm, w, ang=25, seg=1):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    es = [e for e in bm.edges if e.calc_face_angle(0) > radians(ang)]
    bmesh.ops.bevel(bm, geom=es, offset=w, segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)

def cut(o, bm):
    c = to_obj("cutter", bm, [])
    md = o.modifiers.new("b", 'BOOLEAN')
    md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = c
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    o.data = me
    bpy.data.objects.remove(c, do_unlink=True)

def saddle_cuts(xs, w, hy, ztop, zlo, zhi):
    """thin inverted-U cutters: joints running up the front, over the top and down the back"""
    bm = bmesh.new()
    prof = [(-2, zlo), (-2, zhi), (2, zhi), (2, zlo), (hy, zlo), (hy, ztop), (-hy, ztop), (-hy, zlo)]
    for x in xs:
        prism(bm, prof, lambda y, z: (x - w / 2, y, z), lambda y, z: (x + w / 2, y, z))
    return bm

def join(name, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name; objs[0].data.name = name
    return objs[0]

# ---------------------------------------------------------------- plinth
def step(hx, hy, z0, z1, joints, seq):
    bm = bmesh.new(); box(bm, -hx, hx, -hy, hy, z0, z1); bevel(bm, 0.018, seg=2)
    o = to_obj("step", bm, GREY + [MORTAR])
    d = 0.026
    cut(o, saddle_cuts(joints, 0.014, hy - d, z1 - d, z0 - 0.1 if z0 == 0 else z0 - 0.05, z1 + 0.2))
    for p in o.data.polygons:
        c = p.center
        if abs(p.normal.x) > 0.95 and abs(c.x) < hx - 0.03 or \
           (abs(c.y) < hy - d + 1e-3 and abs(c.z - (z1 - d)) < 1e-3) or \
           (abs(abs(c.y) - (hy - d)) < 1e-3 and abs(p.normal.y) > .9):
            p.material_index = 3
        else:
            p.material_index = seq[sum(c.x > j for j in joints) % len(seq)]
    return o
s1 = step(3.6, 0.9, 0.0, 0.2, [-2.7, -1.8, -0.9, 0, 0.9, 1.8, 2.7], [0, 1, 2, 0, 1, 0, 2, 1])
s2 = step(3.4, 0.7, 0.2, 0.4, [-2.5, -1.5, -0.5, 0.5, 1.5, 2.5], [2, 0, 1, 2, 0, 2, 1])
join("plinth", [s1, s2])

# ---------------------------------------------------------------- columns
N = 64
def ring(x, r, z, n=2.0):
    out = []
    for i in range(N):
        a = 2 * pi * (i + 0.5) / N
        R = r / (abs(cos(a)) ** n + abs(sin(a)) ** n) ** (1 / n)
        out.append((x + R * cos(a), R * sin(a), z))
    return out

def torus(r, z0, z1, k=9):
    h = (z1 - z0) / 2
    return [(r - h + h * sin(pi * i / k), z0 + h - h * cos(pi * i / k)) for i in range(k + 1)]

def sq(x, h, z):
    return [(x - h, -h, z), (x + h, -h, z), (x + h, h, z), (x - h, h, z)]

BZ0, BZ1 = 2.085, 2.405            # capital bell
def bell(a, t):
    r = 0.178 + 0.122 * t ** 2.0
    n = 2 + 5 * t ** 2
    return r / (abs(cos(a)) ** n + abs(sin(a)) ** n) ** (1 / n)

def leaf(bm, x, a0, T, w0, curl):
    nu, nv = 20, 8
    def P(u, v):
        s = min(u / 0.72, 1); k = max(0, (u - 0.72) / 0.28)
        t = T * s
        wd = w0 * (0.80 + 0.35 * sin(pi * min(u, .8))) * math.sqrt(max(0.05, 1 - max(0, (u - 0.55) / 0.45) ** 2.4))
        a = a0 + v * wd / 0.22
        rho = bell(a, t) + 0.006 + curl * sin(k * pi / 2)
        z = BZ0 + (BZ1 - BZ0) * t + 0.022 * sin(k * pi * 0.75) - 0.040 * k ** 2.5
        return a, rho, z
    F, B = [], []
    for i in range(nu + 1):
        u = i / nu; f, b = [], []
        for j in range(nv + 1):
            v = -1 + 2 * j / nv
            a, r, z = P(u, v)
            _, r1, z1 = P(min(1, u + .02), v); _, r0, z0 = P(max(0, u - .02), v)
            dr, dz = r1 - r0, z1 - z0
            l = math.hypot(dr, dz); nr, nz = dz / l, -dr / l
            th = 0.007 + 0.012 * (1 - abs(v)) ** 1.0 + 0.004 * cos(v * pi * 2)
            for lst, d in ((f, th), (b, -0.012)):
                R, Z = r + nr * d, z + nz * d
                lst.append(bm.verts.new((x + R * cos(a), R * sin(a), Z)))
        F.append(f); B.append(b)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((F[i][j], F[i][j+1], F[i+1][j+1], F[i+1][j]))
            bm.faces.new((B[i][j], B[i+1][j], B[i+1][j+1], B[i][j+1]))
        for j in (0, nv):
            bm.faces.new((F[i][j], F[i+1][j], B[i+1][j], B[i][j]))
    for i in (0, nu):
        for j in range(nv):
            bm.faces.new((F[i][j], F[i][j+1], B[i][j+1], B[i][j]))

for ci, x in enumerate((-3, -1, 1, 3), 1):
    nm = f"column_{ci}"
    bm = bmesh.new(); box(bm, x - .33, x + .33, -.33, .33, 0.4, 0.5); bevel(bm, 0.012, seg=2)
    prof = [(0.29, 0.498)] + torus(0.318, 0.50, 0.575) + [(0.272, 0.577), (0.272, 0.588)]
    prof += [(0.272 - 0.030 * sin(pi / 2 * i / 6) , 0.588 + 0.036 * (i / 6)) for i in range(1, 7)]
    prof += [(0.256, 0.630), (0.256, 0.638)] + torus(0.268, 0.640, 0.690) + [(0.236, 0.692), (0.236, 0.705)]
    loft(bm, [ring(x, r, z) for r, z in prof])
    to_obj(nm + "_base", bm, [LIME2], 35)

    # shaft: apophyge at the foot, entasis, slight taper
    bm = bmesh.new(); prof = []
    for i in range(6):
        k = i / 5; prof.append((0.210 + 0.020 * (1 - k) ** 2.2, 0.705 + 0.05 * k))
    for i in range(1, 17):
        k = i / 16; prof.append((0.210 - 0.030 * k ** 1.6, 0.755 + (2.045 - 0.755) * k))
    loft(bm, [ring(x, r, z) for r, z in prof])
    to_obj(nm + "_shaft", bm, [LIME], 35)

    # capital: astragal, bell blending round -> square, eight leaves, moulded abacus
    bm = bmesh.new()
    loft(bm, [ring(x, r, z) for r, z in [(0.182, 2.045)] + torus(0.208, 2.047, 2.085) + [(0.180, 2.087)]])
    rings = []
    for i in range(17):
        t = i / 16
        rings.append([(x + bell(a, t) * cos(a), bell(a, t) * sin(a), BZ0 + (BZ1 - BZ0) * t)
                      for a in (2 * pi * (j + .5) / N for j in range(N))])
    loft(bm, rings)
    for q in range(4):
        leaf(bm, x, q * pi / 2 + pi / 4, 0.84, 0.062, 0.050)
        leaf(bm, x, q * pi / 2, 0.56, 0.062, 0.050)
    ab = [(0.318, 2.402), (0.318, 2.414)]
    ab += [(0.350 - 0.030 * cos(pi / 2 * i / 5), 2.414 + 0.026 * sin(pi / 2 * i / 5)) for i in range(6)]
    ab += [(0.358, 2.440), (0.358, 2.492), (0.350, 2.5)]
    loft(bm, [sq(x, h, z) for h, z in ab])
    to_obj(nm + "_capital", bm, [LIME2], 35)

# ---------------------------------------------------------------- arches
ZS, RI, RO = 2.5, 0.78, 0.99
KH = radians(9)                       # keystone half angle
KTOP = 1.16
NV = 5                                # voussoirs each side of the keystone
SUB = 4
dA = (pi / 2 - KH) / NV
def pol(r, a): return (r * cos(a), r * sin(a))
for ai, cx in enumerate((-2, 0, 2), 1):
    k = 0
    for side in (0, 1):
        for i in range(NV):
            k += 1
            a0 = i * dA if side == 0 else pi / 2 + KH + i * dA
            an = [a0 + dA * j / SUB for j in range(SUB + 1)]
            pts = [pol(RI, a) for a in an] + [pol(RO, a) for a in reversed(an)]
            hy = 0.335
            bm = bmesh.new()
            prism(bm, pts, lambda u, v: (cx + u, -hy, ZS + v), lambda u, v: (cx + u, hy, ZS + v))
            bevel(bm, 0.012)
            lvl = i if side == 0 else NV - 1 - i
            to_obj(f"arch_{ai}_voussoir_{k:02d}", bm, [LIME if lvl % 2 == 1 else RED], 20)
    an = [pi / 2 - KH + 2 * KH * j / SUB for j in range(SUB + 1)]
    t = KTOP * math.tan(KH)
    pts = [pol(RI - 0.018, a) for a in an] + [(-t, KTOP), (t, KTOP)]
    yk = lambda v: 0.365 + 0.045 * (v - 0.75) / 0.41
    bm = bmesh.new()
    prism(bm, pts, lambda u, v: (cx + u, -yk(v), ZS + v), lambda u, v: (cx + u, yk(v), ZS + v))
    bevel(bm, 0.016)
    to_obj(f"arch_{ai}_keystone", bm, [LIME], 20)

# ---------------------------------------------------------------- wall
WX, WY, RW = 3.3, 0.3, RO - 0.005
pts = [(-WX, 3.8), (-WX, ZS)]
KA = KH - radians(0.2)
for cx in (-2, 0, 2):
    left = [pi - i * dA / SUB for i in range(NV * SUB)] + [pi / 2 + KA]
    pts += [(cx + RW * cos(a), ZS + RW * sin(a)) for a in left]
    h = KTOP - 0.005
    pts += [(cx - h * math.tan(KA), ZS + h), (cx + h * math.tan(KA), ZS + h)]
    pts += [(cx - RW * cos(a), ZS + RW * sin(a)) for a in reversed(left)]
pts += [(WX, ZS), (WX, 3.8)]
bm = bmesh.new()
prism(bm, pts, lambda u, v: (u, -WY, v), lambda u, v: (u, WY, v))
wall = to_obj("wall", bm, WALL + [MORTAR])
HZ = [2.82, 3.14, 3.46]
D, G = 0.022, 0.015
bm = bmesh.new()                       # bed joints: rings around the whole wall
for z in HZ:
    q = []
    for hx, hy, zz in ((4, 1, z - G/2), (4, 1, z + G/2), (WX - D, WY - D, z + G/2), (WX - D, WY - D, z - G/2)):
        q.append([bm.verts.new(p) for p in ((-hx, -hy, zz), (hx, -hy, zz), (hx, hy, zz), (-hx, hy, zz))])
    for i in range(4):
        A, B = q[i], q[(i + 1) % 4]
        for j in range(4):
            bm.faces.new((A[j], A[(j+1) % 4], B[(j+1) % 4], B[j]))
cut(wall, bm)
VJ = {2: [-2.65, -1.35, -0.65, 0.65, 1.35, 2.65],
      3: [-2.82, -2.34, -1.66, -1.0, -0.34, 0.34, 1.0, 1.66, 2.34, 2.82]}
bm = bmesh.new()                       # head joints, staggered between courses
for x in VJ[2]:
    for s in (-1, 1): box(bm, x - G/2, x + G/2, *sorted((s * (WY - D + .002), s)), HZ[1], HZ[2])
for x in VJ[3]:
    for s in (-1, 1): box(bm, x - G/2, x + G/2, *sorted((s * (WY - D + .002), s)), HZ[2], 3.9)
cut(wall, bm)
tone = {}
last = -1
for p in wall.data.polygons:
    c = p.center
    if abs(abs(c.y) - WY) < 1e-4 or abs(abs(c.x) - WX) < 1e-4:
        cr = sum(c.z > z for z in HZ)
        # below the fourth course each spandrel is its own block
        j = VJ.get(cr, [-2, 0, 2])
        b = sum(c.x > v for v in j)
        p.material_index = (b * 2 + cr + (b * cr) // 3) % 3
    else:
        p.material_index = 3

# ---------------------------------------------------------------- cornice
prof = [(0.025, 3.80), (0.025, 3.835), (0.035, 3.842), (0.035, 3.915), (0.050, 3.915)]
prof += [(0.050 + 0.045 * sin(pi / 2 * i / 6), 3.915 + 0.030 * (1 - cos(pi / 2 * i / 6))) for i in range(1, 7)]
prof += [(0.150, 3.945), (0.150, 4.005), (0.160, 4.005), (0.160, 4.015)]
for i in range(1, 11):                 # cyma recta crown
    k = i / 10
    prof.append((0.160 + 0.065 * (k - sin(2 * pi * k) / (2 * pi) * 0.9), 4.015 + 0.055 * k))
prof += [(0.232, 4.072), (0.232, 4.094), (0.226, 4.10)]
bm = bmesh.new()
loft(bm, [[(-WX - o, -WY - o, z), (WX + o, -WY - o, z), (WX + o, WY + o, z), (-WX - o, WY + o, z)] for o, z in prof])
corn = to_obj("cornice", bm, [LIME2, MORTAR])
CJ = [-2.56, -1.28, 0, 1.28, 2.56]
cut(corn, saddle_cuts(CJ, 0.010, 0.31, 4.085, 3.7, 4.3))
for p in corn.data.polygons:
    inner = abs(p.normal.x) > .99 and abs(p.center.x) < 3.2 or \
        any(abs(p.center.x - j) < 0.004 for j in CJ) and p.area < 0.05
    p.material_index = 1 if inner else 0
corn.data.polygons.foreach_set("use_smooth", [True] * len(corn.data.polygons))
corn.data.set_sharp_from_angle(angle=radians(28))
bm = bmesh.new()                       # dentil course under the corona
pit, dw, z0, z1 = 0.16, 0.045, 3.850, 3.9175
n = 20
for i in range(-n - 1, n + 1):
    xx = (i + .5) * pit
    for s in (-1, 1): box(bm, xx - dw, xx + dw, *sorted((s * (WY + .030), s * (WY + .092))), z0, z1)
for i in range(-2, 3):
    yy = i * 0.15
    for s in (-1, 1): box(bm, *sorted((s * (WX + .030), s * (WX + .092))), yy - dw, yy + dw, z0, z1)
dent = to_obj("dentils", bm, [LIME2])
join("cornice", [corn, dent])
