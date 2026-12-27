import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

# ---------- materials ----------
def mat(name, rgb, rough=0.6, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*rgb, 1)
    return m

FUR = mat("fur_orange", (0.70, 0.185, 0.03))
RUST = mat("fur_rust", (0.50, 0.105, 0.018))
CREAM = mat("fur_cream", (0.86, 0.77, 0.63))
DARK = mat("fur_charcoal", (0.040, 0.028, 0.026))
BLACK = mat("nose_black", (0.010, 0.010, 0.012), 0.25)
AMBER = mat("eye_amber", (0.85, 0.42, 0.04), 0.25)
STONE = mat("pedestal_slate", (0.085, 0.105, 0.125), 0.5)
BRASS = mat("pedestal_brass", (0.62, 0.40, 0.13), 0.35, 0.6)

# ---------- helpers ----------
def mk(name, V, F, mats, pick=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], F)
    for m in mats:
        me.materials.append(m)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if pick:
        bm.normal_update()
        for f in bm.faces:
            f.material_index = pick(f.calc_center_median(), f.normal, f.index)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob

def loft(rings, a, b):
    """Staggered rings (odd rings are turned half a step) -> diamond facets."""
    n = len(rings[0]); V = [p for r in rings for p in r]; F = []
    for k in range(len(rings) - 1):
        A, B = k * n, (k + 1) * n
        for i in range(n):
            j = (i + 1) % n
            if k % 2 == 0:
                F += [(A+i, A+j, B+i), (A+j, B+j, B+i)]
            else:
                F += [(A+i, B+j, B+i), (A+i, A+j, B+j)]
    V += [a, b]; s, e = len(V) - 2, len(V) - 1; L = (len(rings) - 1) * n
    for i in range(n):
        j = (i + 1) % n
        F += [(j, i, s), (L+i, L+j, e)]
    return V, F

def zring(k, n, cx, cy, z, rx, ry):
    o = 0.5 * (k % 2)
    return [Vector((cx + rx*math.sin(2*math.pi*(i+o)/n), cy - ry*math.cos(2*math.pi*(i+o)/n), z)) for i in range(n)]

def zloft(n, rows, top=0.0):
    rings = [zring(k, n, *r) for k, r in enumerate(rows)]
    c = lambda r, dz: Vector((r[0], r[1], r[2] + dz))
    return loft(rings, c(rows[0], 0), c(rows[-1], top))

def section_loft(secs):
    """secs: list of symmetric closed profiles, equal length; mirrored diagonals."""
    n = len(secs[0]); V = [Vector(p) for s in secs for p in s]; F = []
    for k in range(len(secs) - 1):
        A, B = k*n, (k+1)*n
        for i in range(n):
            j = (i+1) % n
            if i < n // 2:
                F += [(A+i, A+j, B+j), (A+i, B+j, B+i)]
            else:
                F += [(A+i, A+j, B+i), (A+j, B+j, B+i)]
    for base in (0, (len(secs)-1)*n):
        c = sum((V[base+i] for i in range(n)), Vector()) / n
        V.append(c)
        F += [(base+i, base+(i+1) % n, len(V)-1) for i in range(n)]
    return V, F

# ---------- pedestal ----------
N = 40
prof = [(0.88, 0), (0.88, 0.075), (0.85, 0.10), (0.795, 0.12), (0.765, 0.15), (0.765, 0.185),
        (0.795, 0.21), (0.835, 0.225), (0.845, 0.245), (0.845, 0.28), (0.825, 0.30)]
V = [Vector((r*math.cos(2*math.pi*i/N), r*math.sin(2*math.pi*i/N), z)) for r, z in prof for i in range(N)]
F = [(k*N+i, k*N+(i+1) % N, (k+1)*N+(i+1) % N, (k+1)*N+i) for k in range(len(prof)-1) for i in range(N)]
F += [tuple(range(N)), tuple(range((len(prof)-1)*N, len(prof)*N))]
mk("pedestal", V, F, [STONE, BRASS],
   lambda c, n, i: 1 if 0.12 < c.z < 0.21 and abs(n.z) < 0.9 else 0)

# ---------- body ----------
BODY = [(0.27, .15, .40, .40), (0.42, .16, .47, .46), (0.62, .14, .46, .45), (0.82, .09, .40, .405),
        (1.00, .03, .345, .355), (1.18, -.02, .305, .315), (1.34, -.045, .25, .255), (1.52, -.05, .19, .19)]
V, F = zloft(12, [(0, cy, z, rx, ry) for z, cy, rx, ry in BODY], 0.03)
mk("body", V, F, [FUR, RUST], lambda c, n, i: 1 if n.y > 0.72 and abs(c.x) < 0.2 else 0)

def bodyat(z):
    for a, b in zip(BODY, BODY[1:]):
        if a[0] <= z <= b[0]:
            t = (z-a[0])/(b[0]-a[0])
            return [a[i]+(b[i]-a[i])*t for i in range(1, 4)]
    return BODY[-1][1:]

def mirror_pair(base, suffix, s, V, F, mats, pick=None, tag=""):
    mk(base + suffix + tag, [Vector((s*v.x, v.y, v.z)) for v in V], F, mats, pick)

bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
R = Matrix.Rotation(math.radians(-18), 4, 'X')
hv = []
for v in bm.verts:
    p = v.co.copy()
    p = R @ Vector((p.x*0.165, p.y*0.335, p.z*0.27)) + Vector((0.345, 0.07, 0.555))
    p.z = max(p.z, 0.285)
    hv.append(p)
hf = [tuple(v.index for v in f.verts) for f in bm.faces]
bm.free()
footV, footF = zloft(8, [(.385, -.20, .285, .085, .17), (.385, -.20, .345, .09, .175),
                         (.38, -.17, .405, .07, .13)], 0.03)
for sfx, s in (("l", -1), ("r", 1)):
    mirror_pair("body_haunch_", sfx, s, hv, hf, [FUR])
    mirror_pair("body_foot_", sfx, s, footV, footF, [DARK])

# ---------- front legs ----------
legV, legF = zloft(8, [(.17, -.12, 1.14, .08, .09), (.185, -.20, 0.99, .125, .135), (.18, -.265, 0.82, .115, .12),
                       (.172, -.30, 0.66, .098, .102), (.168, -.32, 0.52, .086, .09), (.168, -.33, 0.38, .088, .095),
                       (.168, -.34, 0.30, .08, .09)])
pawV, pawF = zloft(8, [(.17, -.405, .285, .10, .15), (.17, -.41, .345, .108, .16), (.17, -.385, .405, .09, .12),
                       (.17, -.35, .45, .055, .06)], 0.01)
for sfx, s in (("l", -1), ("r", 1)):
    mirror_pair("leg_f", sfx, s, legV, legF, [FUR, DARK], lambda c, n, i: 1 if c.z < 0.62 else 0)
    mirror_pair("leg_f", sfx, s, pawV, pawF, [DARK], tag="_paw")

# ---------- chest bib ----------
rows = [(1.47, 74), (1.35, 60), (1.25, 72), (1.13, 48), (1.02, 54), (0.90, 27), (0.79, 24), (0.66, 7)]
C = 3; W = 2*C+1
outer, inner = [], []
for j, (z, half) in enumerate(rows):
    cy, rx, ry = bodyat(z)
    for i in range(-C, C+1):
        u = i/C; a = math.radians(half*u)
        o = 0.012 + 0.058*(1-u*u)**0.8 + (0.012 if (i+j) % 2 else 0)*(1-abs(u))
        zz = z - 0.05*(1-abs(u))
        cy2, rx2, ry2 = bodyat(zz)
        outer.append(Vector((math.sin(a)*(rx2+o), cy2-math.cos(a)*(ry2+o), zz)))
        inner.append(Vector((math.sin(a)*(rx2-.07), cy2-math.cos(a)*(ry2-.07), zz)))
V = outer+inner; O = len(outer); F = []
for j in range(len(rows)-1):
    for i in range(W-1):
        a, b, c, d = j*W+i, j*W+i+1, (j+1)*W+i+1, (j+1)*W+i
        T = [(a, b, c), (a, c, d)] if (i < C) == (j % 2 == 0) else [(a, b, d), (b, c, d)]
        F += T + [tuple(x+O for x in reversed(t)) for t in T]
loop = [i for i in range(W)] + [j*W+W-1 for j in range(1, len(rows))] + \
       [(len(rows)-1)*W+i for i in range(W-2, -1, -1)] + [j*W for j in range(len(rows)-2, 0, -1)]
for p, q in zip(loop, loop[1:]+loop[:1]):
    F.append((p, q, q+O, p+O))
mk("chest", V, F, [CREAM])

# ---------- head ----------
def headsec(y, w, zt, zc, zb):
    h = [(0, zt), (w*.62, zt-.015), (w*.92, zt*.45+zc*.55), (w, zc), (w*.55, zb+.03), (0, zb)]
    return [(x, y, z) for x, z in h] + [(-x, y, z) for x, z in h[-2:0:-1]]
V, F = section_loft([headsec(.21, .13, 1.74, 1.62, 1.50), headsec(.11, .26, 1.86, 1.60, 1.42),
                     headsec(-.03, .37, 1.91, 1.56, 1.37), headsec(-.16, .325, 1.875, 1.56, 1.37),
                     headsec(-.29, .20, 1.765, 1.575, 1.40), headsec(-.37, .10, 1.67, 1.57, 1.44)])
head = mk("head", V, F, [FUR, CREAM], lambda c, n, i: 1 if c.z < 1.60 and c.y < 0.02 else 0)

def snsec(y, w, zt, zb):
    h = [(0, zt), (w*.6, zt-.008), (w, zt*.5+zb*.5), (w*.65, zb+.012), (0, zb)]
    return [(x, y, z) for x, z in h] + [(-x, y, z) for x, z in h[-2:0:-1]]
V, F = section_loft([snsec(-.20, .15, 1.74, 1.40), snsec(-.32, .135, 1.705, 1.41), snsec(-.45, .102, 1.63, 1.425),
                     snsec(-.57, .068, 1.585, 1.445), snsec(-.61, .044, 1.565, 1.465)])
snout = mk("snout", V, F, [FUR, CREAM], lambda c, n, i: 0 if n.z > 0.45 else 1)

V, F = zloft(8, [(0, -.602, 1.520, .028, .026), (0, -.612, 1.555, .060, .048), (0, -.602, 1.587, .042, .036)], 0.008)
mk("nose", V, F, [BLACK])

# ---------- eyes ----------
trees = [BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()) for o in (head, snout)]
hits = [t.ray_cast(Vector((.17, -3, 1.705)), Vector((0, 1, 0))) for t in trees]
hit = min((h for h in hits if h[0]), key=lambda h: h[0].y)
P, nrm = hit[0], (hit[1] + Vector((0, -.5, 0))).normalized()
ax = Vector((0, 0, 1)).cross(nrm).normalized()
if ax.x < 0: ax = -ax
up = nrm.cross(ax)
if up.z < 0: up = -up
t = math.radians(20)
ax, up = ax*math.cos(t)+up*math.sin(t), up*math.cos(t)-ax*math.sin(t)

def gem(outline, back, rim, front, k):
    n = len(outline)
    f = lambda q, d, s=1: P + ax*q[0]*s + up*q[1]*s + nrm*d
    V = [f(q, back) for q in outline] + [f(q, rim) for q in outline] + [f(q, front, k) for q in outline]
    F = [tuple(range(n)), tuple(range(2*n, 3*n))]
    for r in (0, n):
        F += [(r+i, r+(i+1) % n, r+n+(i+1) % n, r+n+i) for i in range(n)]
    return V, F
circ = lambda rx, ry, n: [(rx*math.cos(2*math.pi*i/n), ry*math.sin(2*math.pi*i/n)) for i in range(n)]
almond = [(-.080, -.008), (-.045, .026), (.005, .040), (.050, .030), (.082, .006), (.045, -.024), (0, -.034), (-.045, -.028)]
parts = [("", gem(almond, -.05, .012, .022, .8), BLACK),
         ("_iris", gem(circ(.029, .029, 8), 0, .024, .029, .75), AMBER),
         ("_pupil", gem(circ(.010, .020, 6), 0.01, .031, .034, .7), BLACK)]
for sfx, s in (("l", -1), ("r", 1)):
    for tag, (V, F), m in parts:
        mirror_pair("eye_", sfx, s, V, F, [m], tag=tag)

# ---------- ears ----------
def earsec(z, cx, cy, w, d, cup):
    q = [(-w, -.1*d), (-.74*w, -.62*d), (0, -.62*d+cup), (.74*w, -.62*d), (w, -.1*d), (.5*w, .75*d), (-.5*w, .75*d)]
    return [Vector((cx+x, cy+y, z)) for x, y in q]
secs = [earsec(1.74, .200, .02, .135, .16, .05), earsec(1.93, .222, .02, .145, .15, .10),
        earsec(2.12, .245, .025, .102, .11, .07), earsec(2.27, .262, .03, .052, .058, .03)]
n = 7; V = [p for s in secs for p in s]; F = []; fm = []
for k in range(3):
    for i in range(n):
        j = (i+1) % n; A, B = k*n, (k+1)*n
        F += [(A+i, A+j, B+j), (A+i, B+j, B+i)] if i % 2 else [(A+i, A+j, B+i), (A+j, B+j, B+i)]
        fm += [1 if i in (1, 2) else (2 if k == 2 else 0)]*2
V += [Vector((.272, .025, 2.40)), Vector((.2, 0, 1.74))]
for i in range(n):
    F += [(21+i, 21+(i+1) % n, 28), ((i+1) % n, i, 29)]; fm += [2, 0]
for sfx, s in (("l", -1), ("r", 1)):
    mirror_pair("ear_", sfx, s, V, F, [FUR, CREAM, DARK], lambda c, n, i: fm[i])

# ---------- tail ----------
path = [((.02, .46, .43), .07), ((.20, .585, .44), .115), ((.42, .53, .455), .155), ((.575, .33, .475), .180),
        ((.625, .08, .485), .188), ((.615, -.15, .475), .172), ((.555, -.34, .455), .142),
        ((.48, -.49, .445), .095), ((.40, -.60, .46), .045)]
pts = [Vector(p) for p, r in path]
def tring(k, scale=1, shift=0, zig=0, n=9):
    a, b = pts[max(k-1, 0)], pts[min(k+1, len(pts)-1)]
    T = (b-a).normalized(); S = T.cross(Vector((0, 0, 1))).normalized(); U = S.cross(T)
    r = path[k][1]*scale; out = []
    for i in range(n):
        w = 2*math.pi*(i+.5*(k % 2))/n
        q = pts[k] + T*(shift + (zig if i % 2 else -zig)) + (S*math.cos(w)+U*math.sin(w))*r
        q.z = max(q.z, 0.288)
        out.append(q)
    return out
M = 5
V, F = loft([tring(k) for k in range(M+2)], pts[0]+Vector((-.03, -.05, 0)), pts[M+1])
mk("tail", V, F, [FUR])
# tip: cuff ring sits over the tail with a jagged fur edge
n2 = 10
rings = [tring(6, .8, 0.0, 0, n2)] + [tring(5, 1.05, .04, .05, n2)] + [tring(k, 1.05, 0, 0, n2) for k in (6, 7, 8)]
V, F = loft(rings, pts[6]+Vector((0, 0, 0)), Vector((.345, -.665, .485)))
mk("tail_tip", V, F, [CREAM])
