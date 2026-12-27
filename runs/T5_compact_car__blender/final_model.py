import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from mathutils.interpolate import poly_3d_calc

# ---------------------------------------------------------------- materials
def mat(name, col, metal=0.0, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*col, 1)
    return m

PAINT = mat("paint_blue", (0.05, 0.33, 0.56), 0.1, 0.28)
DARK = mat("black_plastic", (0.022, 0.023, 0.025), 0, 0.6)
GLASS = mat("dark_glass", (0.025, 0.035, 0.045), 0.1, 0.08)
RUBBER = mat("tyre_rubber", (0.015, 0.015, 0.016), 0, 0.85)
ALLOY = mat("alloy", (0.68, 0.70, 0.72), 0.5, 0.3)
STEEL = mat("brake_steel", (0.25, 0.26, 0.27), 0.6, 0.45)
LENS = mat("headlight_lens", (0.86, 0.91, 0.95), 0, 0.12)
RED = mat("taillight_red", (0.60, 0.012, 0.015), 0, 0.2)
AMBER = mat("indicator_amber", (0.9, 0.33, 0.03), 0, 0.25)
PLATE = mat("plate_white", (0.8, 0.8, 0.76), 0, 0.5)

# ---------------------------------------------------------------- helpers
def pchip(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; n = len(xs)
    h = [xs[i+1]-xs[i] for i in range(n-1)]
    d = [(ys[i+1]-ys[i])/h[i] for i in range(n-1)]
    m = [d[0]] + [0]*(n-2) + [d[-1]]
    for i in range(1, n-1):
        if d[i-1]*d[i] > 0:
            a, b = 2*h[i]+h[i-1], h[i]+2*h[i-1]
            m[i] = (a+b)/(a/d[i-1]+b/d[i])
    def f(x):
        x = min(max(x, xs[0]), xs[-1])
        i = 0
        while i < n-2 and x > xs[i+1]: i += 1
        t = (x-xs[i])/h[i]
        return ((2*t**3-3*t*t+1)*ys[i] + (t**3-2*t*t+t)*h[i]*m[i]
                + (3*t*t-2*t**3)*ys[i+1] + (t**3-t*t)*h[i]*m[i+1])
    return f

def finish(name, bm, mats, angle=38):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(angle))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o

# ---------------------------------------------------------------- body surface
T = pchip([(-1.97,.79),(-1.9,.815),(-1.75,.85),(-1.5,.89),(-1.2,.93),(-1.0,.955),
           (-.86,.975),(-.78,1.015),(-.6,1.13),(-.4,1.255),(-.2,1.37),(-.05,1.43),
           (.1,1.465),(.3,1.49),(.55,1.5),(.9,1.485),(1.2,1.455),(1.4,1.42),(1.5,1.39),
           (1.6,1.31),(1.72,1.19),(1.84,1.06),(1.9,.99),(1.97,.92)])
S = pchip([(.15,.785),(.22,.812),(.3,.826),(.42,.834),(.55,.836),(.67,.844),(.735,.850),
           (.78,.845),(.88,.829),(.93,.815),(.97,.79),(1.02,.768),(1.2,.70),(1.4,.625),(1.5,.585)])
CR, RT, RB, BOT = 0.04, 0.08, 0.04, 0.18

def plan(y):
    u = max(0, (abs(y)-1.45)/.52)
    return 1 - (.29 if y < 0 else .17)*min(u, 1)**3

def xtop(y): return S(T(y)-CR)*plan(y) - RT

def warp(x, y, z):
    a = min(1, max(0, (abs(y)-1.4)/.57)); w = a*a*(3-2*a)
    if y < 0:
        s = .11*(x/.8)**2 + .30*max(0, z-.56) + .35*max(0, .32-z)
    else:
        s = .08*(x/.8)**2 + .10*max(0, z-.6) + .35*max(0, .36-z)
    return Vector((x, y - math.copysign(w*s, y), z))

def section(y, ins=0.0):
    t, b, p = T(y)-ins, BOT+ins, plan(y)
    te = t-CR
    W = lambda z: S(z)*p - ins
    pts = [(W(b)-RB)*i/6 for i in range(6)]
    pts = [(x, b) for x in pts]
    def bez(a, c, d, n):
        return [((1-k)**2*a[0]+2*k*(1-k)*c[0]+k*k*d[0], (1-k)**2*a[1]+2*k*(1-k)*c[1]+k*k*d[1])
                for k in [i/n for i in range(n)]]
    pts += bez((W(b)-RB, b), (W(b), b), (W(b+RB), b+RB), 5)
    z0, z1 = b+RB, te-RT
    pts += [(W(z0+(z1-z0)*i/40), z0+(z1-z0)*i/40) for i in range(40)]
    xe = W(te)-RT
    pts += bez((W(z1), z1), (W(te), te), (xe, te+.004), 9)
    pts += [(xe*(1-i/10), te+.004+(CR-.004)*(1-(1-i/10)**2)) for i in range(11)]
    return pts + [(-x, z) for x, z in reversed(pts[1:-1])]

L0, RE = 1.91, 0.06
rings = []
caps = [(L0+RE*math.sin(a), RE*(1-math.cos(a))) for a in [math.radians(k*15) for k in range(1, 7)]]
def capring(sg, f):
    pts = section(sg*(L0+RE), RE); c = .5
    return [warp(x*f, sg*(L0+RE), c+(z-c)*f) for x, z in pts]
shr = [.9, .78, .64, .5, .36, .22, .1]
for f in reversed(shr): rings.append(capring(-1, f))
for y, i in reversed(caps): rings.append([warp(x, -y, z) for x, z in section(-y, i)])
n = round(2*L0/.02)
for k in range(n+1):
    y = -L0+2*L0*k/n
    rings.append([warp(x, y, z) for x, z in section(y)])
for y, i in caps: rings.append([warp(x, y, z) for x, z in section(y, i)])
for f in shr: rings.append(capring(1, f))

bm = bmesh.new()
vr = [[bm.verts.new(p) for p in r] for r in rings]
N = len(vr[0])
for a, b in zip(vr, vr[1:]):
    for i in range(N): bm.faces.new((a[i], a[(i+1) % N], b[(i+1) % N], b[i]))
for r, sg in ((vr[0], -1), (vr[-1], 1)):
    c = bm.verts.new(warp(0, sg*(L0+RE), .5))
    for i in range(N): bm.faces.new((r[i], r[(i+1) % N], c))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.normal_update()
for f in bm.faces: f.material_index = 1 if f.normal.z < -.8 else 0
bm.verts.index_update()
BV = [v.co.copy() for v in bm.verts]; BN = [v.normal.copy() for v in bm.verts]
BF = [[v.index for v in f.verts] for f in bm.faces]
BVH = BVHTree.FromPolygons(BV, BF)
body = finish("body", bm, [PAINT, DARK], 40)

# wheel wells
for sx in (-1, 1):
    for yy in (-1.25, 1.25):
        cb = bmesh.new()
        bmesh.ops.create_cone(cb, cap_ends=True, segments=72, radius1=.37, radius2=.37, depth=.5,
            matrix=Matrix.Translation((sx*.85, yy, .31)) @ Matrix.Rotation(math.pi/2, 4, 'Y'))
        for f in cb.faces: f.material_index = 1
        c = finish("cut", cb, [PAINT, DARK])
        md = body.modifiers.new("b", 'BOOLEAN'); md.object = c; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.modifier_apply(modifier=md.name)
        bpy.data.objects.remove(c, do_unlink=True)
body.data.set_sharp_from_angle(angle=math.radians(40))

# ---------------------------------------------------------------- conformal patches
def cast(u, v, mode):
    for e in (0, 2e-4, -3e-4, 7e-4):
        u2, v2 = u+e, v+e*.7
        o, d = {'L': ((-3, u2, v2), (1, 0, 0)), 'R': ((3, u2, v2), (-1, 0, 0)),
                'F': ((u2, -4, v2), (0, 1, 0)), 'B': ((u2, 4, v2), (0, -1, 0)),
                'T': ((u2, v2, 4), (0, 0, -1))}[mode]
        p, nn, i, _ = BVH.ray_cast(Vector(o), Vector(d))
        if p:
            f = BF[i]; w = poly_3d_calc([BV[k] for k in f], p)
            nm = Vector((0, 0, 0))
            for k, q in zip(f, w): nm += BN[k]*q
            return p, nm.normalized()
    raise RuntimeError(f"miss {mode} {u:.3f} {v:.3f}")

def outline(poly, rad, step):
    P = [Vector(p) for p in poly]; out = []
    for i, p in enumerate(P):
        a, b = P[i-1]-p, P[(i+1) % len(P)]-p
        ang = math.pi - a.angle(b)
        if ang < math.radians(22) or rad <= 0: out.append(p); continue
        t = min(rad*math.tan(ang/2), .45*a.length, .45*b.length)
        s, e = p+a.normalized()*t, p+b.normalized()*t
        for k in range(7):
            k /= 6; out.append((1-k)**2*s+2*k*(1-k)*p+k*k*e)
    res = []
    for i, p in enumerate(out):
        q = out[(i+1) % len(out)]; l = (q-p).length
        if l < 1e-5: continue
        m = max(1, math.ceil(l/step))
        res += [p.lerp(q, k/m) for k in range(m)]
    return res

def inside(p, O):
    c = False
    for i in range(len(O)):
        a, b = O[i-1], O[i]
        if (a.y > p.y) != (b.y > p.y) and p.x < (b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x: c = not c
    return c

def patch(name, poly, mode, off, m, rad=.03, inn=-.012, step=.026, grow=0):
    O = outline(poly, rad, step)
    if grow:
        ar = sum(O[i-1].x*O[i].y-O[i].x*O[i-1].y for i in range(len(O)))
        sg = 1 if ar > 0 else -1; G = []
        for i in range(len(O)):
            t = (O[(i+1) % len(O)]-O[i-1]).normalized()
            G.append(O[i]+Vector((t.y, -t.x))*sg*grow)
        O = G
    pts = list(O)
    x0, x1 = min(p.x for p in O), max(p.x for p in O); y0, y1 = min(p.y for p in O), max(p.y for p in O)
    nx, ny = max(1, round((x1-x0)/step)), max(1, round((y1-y0)/step))
    for i in range(1, nx):
        for j in range(1, ny):
            p = Vector((x0+(x1-x0)*i/nx, y0+(y1-y0)*j/ny))
            if inside(p, O) and min((p-q).length_squared for q in O) > (.6*step)**2: pts.append(p)
    k = len(O)
    r = delaunay_2d_cdt(pts, [], [list(range(k))], 1, 1e-6)
    V, F = r[0], r[2]
    hit = [cast(p.x, p.y, mode) for p in V]
    bm = bmesh.new()
    A = [bm.verts.new(p+nn*off) for p, nn in hit]; B = [bm.verts.new(p+nn*inn) for p, nn in hit]
    ed = {}
    for f in F:
        bm.faces.new([A[i] for i in f]); bm.faces.new([B[i] for i in reversed(f)])
        for a, b in zip(f, list(f[1:])+[f[0]]): ed[(a, b)] = 1
    for a, b in ed:
        if (b, a) not in ed: bm.faces.new((A[b], A[a], B[a], B[b]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    return finish(name, bm, m)

def arc(cy, cz, r, a0, a1, n):
    return [(cy+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]

def top(ys, d): return [(y, T(y)-d) for y in ys]

door_f = [(-.70,.285),(.192,.285)] + top([.192,.05,-.1,-.25,-.4,-.55,-.66], .098) + [(-.735,.90),(-.745,.70)]
ar = [p for p in arc(1.25, .31, .445, 176, 112, 9)]
door_r = [(.206,.285),(.80,.285)] + ar + [(1.125,.85),(1.135,.95)] + top([1.03,.85,.6,.4,.206], .098)
win_f = [(-.52,.975),(.135,.975)] + top([.135,0,-.13,-.28,-.42], .152)
win_r = [(.255,.975),(1.06,.985)] + top([.965,.8,.6,.4,.255], .152)
win_q = [(1.165,.99),(1.36,1.0),(1.25,1.27),(1.09,1.305)]
for s, md, sx in (('l', 'L', -1), ('r', 'R', 1)):
    for e, d, w, hy in (('f', door_f, win_f, .06), ('r', door_r, win_r, .93)):
        k = e+s
        patch("doorseal_"+k, d, md, .0035, DARK, .035, grow=.008)
        patch("door_"+k, d, md, .010, PAINT, .035)
        patch("windowseal_"+k, w, md, .0125, DARK, .035, grow=.012)
        patch("window_"+k, w, md, .015, GLASS, .035)
        patch("handle_%s_recess" % k, [(hy-.095,.785),(hy+.095,.785),(hy+.095,.845),(hy-.095,.845)], md, .0125, DARK, .028, step=.02)
        patch("handle_"+k, [(hy-.085,.803),(hy+.085,.803),(hy+.085,.833),(hy-.085,.833)], md, .031, ALLOY, .014, step=.015)
    patch("quarterseal_"+s, win_q, md, .004, DARK, .03, grow=.012)
    patch("window_quarter_"+s, win_q, md, .008, GLASS, .03)
    patch("sill_"+s, [(-.83,.2),(.83,.2),(.81,.268),(-.81,.268)], md, .020, DARK, .01, step=.022)
    for e, cy in (('front', -1.25), ('rear', 1.25)):
        a0, a1 = -14, 194
        patch(f"arch_trim_{e}_{s}", arc(cy, .31, .366, a0, a1, 44)+arc(cy, .31, .415, a1, a0, 44), md, .022, DARK, 0, step=.024)

def sym(half): return half + [(-x, y) for x, y in reversed(half)]
# windscreen, bonnet
ys = [-.80,-.65,-.5,-.35,-.2,-.13]
ws = sym([(xtop(y)+.012, y) for y in ys])
patch("windshield_seal", sym([(xtop(-.865)+.01, -.865)]+[(xtop(y)+.026, y) for y in ys]+[(xtop(-.115)+.02, -.115)]), 'T', .004, DARK, .04)
patch("windshield", ws, 'T', .009, GLASS, .05)
hood = sym([(.50,-1.84),(xtop(-1.7)+.0,-1.70),(xtop(-1.4)+.02,-1.4),(xtop(-1.1)+.02,-1.1),(xtop(-.89)+.02,-.885)])
patch("bonnet_seal", hood, 'T', .0035, DARK, .05, grow=.008)
patch("bonnet", hood, 'T', .009, PAINT, .05)
# tailgate + rear window
tg = sym([(.585,.585),(.60,.80),(.635,.95),(.575,1.20),(.525,1.345)])
patch("tailgate_seal", tg, 'B', .0035, DARK, .05, grow=.008)
patch("tailgate", tg, 'B', .010, PAINT, .05)
rw = sym([(.565,1.0),(.515,1.19),(.475,1.315)])
patch("window_rear_seal", rw, 'B', .0125, DARK, .05, grow=.014)
patch("window_rear", rw, 'B', .0155, GLASS, .05)
# front end
XF = S(.45)*plan(-1.775)-.004
bf = sym([(.62,.235),(XF-.03,.265),(XF,.42),(XF-.005,.56),(.55,.585)])
patch("bumper_front_seal", bf, 'F', .004, DARK, .03, grow=.009)
patch("bumper_front", bf, 'F', .020, PAINT, .03)
patch("intake_lower", sym([(.50,.27),(.56,.40)]), 'F', .024, DARK, .03)
patch("splitter", sym([(.60,.205),(.64,.255)]), 'F', .026, DARK, .01, step=.02)
patch("plate_front", sym([(.23,.425),(.23,.525)]), 'F', .030, PLATE, .01)
patch("grille", sym([(.385,.611),(.405,.708)]), 'F', .009, DARK, .02, step=.02)
patch("grille_bar", sym([(.375,.645),(.38,.660)]), 'F', .015, ALLOY, .005, step=.012)
XB = S(.45)*plan(1.80)-.002
br = sym([(.68,.235),(XB-.03,.265),(XB,.42),(XB-.004,.55),(.66,.565)])
patch("bumper_rear_seal", br, 'B', .004, DARK, .03, grow=.009)
patch("bumper_rear", br, 'B', .020, PAINT, .03)
patch("diffuser", sym([(.58,.245),(.53,.35)]), 'B', .025, DARK, .02)
patch("plate_rear", sym([(.23,.40),(.23,.50)]), 'B', .030, PLATE, .01)
patch("tailgate_grip", sym([(.17,.845),(.17,.87)]), 'B', .018, ALLOY, .01, step=.015)
for s, sx in (('l', -1), ('r', 1)):
    m = lambda pts: [(sx*x, z) for x, z in pts]
    hl = m([(.435,.622),(.70,.635),(.765,.70),(.755,.762),(.60,.742),(.44,.70)])
    patch(f"headlight_{s}_bezel", hl, 'F', .007, DARK, .02, step=.018, grow=.007)
    patch(f"headlight_{s}", hl, 'F', .012, LENS, .02, step=.018)
    patch(f"headlight_{s}_indicator", m([(.47,.632),(.69,.645),(.70,.655),(.47,.645)]), 'F', .015, AMBER, .003, step=.012)
    patch(f"foglight_{s}", m([(.60,.335),(.665,.345),(.67,.40),(.605,.395)]), 'F', .025, DARK, .015, step=.02)
    patch(f"foglight_{s}_lens", m([(.612,.352),(.655,.358),(.658,.388),(.615,.384)]), 'F', .028, LENS, .01, step=.015)
    tl = m([(.625,.70),(.75,.70),(.792,.78),(.775,.90),(.665,.915),(.625,.82)])
    patch(f"taillight_{s}_bezel", tl, 'B', .007, DARK, .02, step=.018, grow=.007)
    patch(f"taillight_{s}", tl, 'B', .014, RED, .02, step=.018)
    patch(f"taillight_{s}_reverse", m([(.645,.765),(.765,.765),(.77,.79),(.65,.79)]), 'B', .018, LENS, .008, step=.015)

# ---------------------------------------------------------------- mirrors
def box(bm, c, d, rot=Matrix.Identity(4)):
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ rot @ Matrix.Diagonal((*d, 1)))

def pw(v, e): return math.copysign(abs(v)**e, v)
def superell(c, r, e, taper=0, nu=40, nv=20):
    bm = bmesh.new(); R = []
    for j in range(1, nv):
        b = -math.pi/2+math.pi*j/nv; row = []
        for i in range(nu):
            a = 2*math.pi*i/nu
            # poles along Y
            row.append(bm.verts.new((c[0]+r[0]*pw(math.cos(b), e)*pw(math.cos(a), e), c[1]+r[1]*pw(math.sin(b), e),
                                     c[2]+r[2]*pw(math.cos(b), e)*pw(math.sin(a), e))))
        R.append(row)
    for p, q in zip(R, R[1:]):
        for i in range(nu): bm.faces.new((p[i], p[(i+1) % nu], q[(i+1) % nu], q[i]))
    for r_, y in ((R[0], c[1]-r[1]), (R[-1], c[1]+r[1])):
        v = bm.verts.new((c[0], y, c[2]))
        for i in range(nu): bm.faces.new((r_[i], r_[(i+1) % nu], v))
    return bm
for s, sx in (('l', -1), ('r', 1)):
    finish("mirror_"+s, superell((sx*.935, -.545, 1.035), (.095, .055, .066), .6), PAINT, 60)
    finish(f"mirror_{s}_glass", superell((sx*.935, -.496, 1.035), (.078, .010, .051), .5), GLASS, 60)
    bm = bmesh.new()
    box(bm, (sx*.83, -.55, .968), (.15, .05, .028), Matrix.Rotation(-sx*math.radians(20), 4, 'Y'))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.008, segments=2, affect='EDGES')
    finish(f"mirror_{s}_stalk", bm, DARK)

# ---------------------------------------------------------------- wheels
def lathe(bm, prof, M, seg=72):
    R = [[bm.verts.new(M @ Vector((x, r*math.sin(2*math.pi*i/seg), -r*math.cos(2*math.pi*i/seg)))) for i in range(seg)] for x, r in prof]
    for k in range(len(R)):
        a, b = R[k-1], R[k]
        for i in range(seg): bm.faces.new((a[i], a[(i+1) % seg], b[(i+1) % seg], b[i]))
def disc(bm, x0, x1, r, M, r2=None, seg=48):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r2 or r, depth=x1-x0,
        matrix=M @ Matrix.Translation(((x0+x1)/2, 0, 0)) @ Matrix.Rotation(math.pi/2, 4, 'Y'))
half = [(.031,.31),(.033,.302),(.043,.302),(.045,.31),(.068,.308),(.086,.299),(.098,.277),(.100,.255),(.097,.232),(.086,.212)]
tyre = [(-x, r) for x, r in reversed(half)] + [(-.006,.31),(-.004,.302),(.004,.302),(.006,.31)] + half
for nm, sx, yy in (('fl', -1, -1.25), ('fr', 1, -1.25), ('rl', -1, 1.25), ('rr', 1, 1.25)):
    M = Matrix.Translation((sx*.737, yy, .31)) @ Matrix.Diagonal((sx, 1, 1, 1))
    bm = bmesh.new(); lathe(bm, tyre, M, 96); finish(f"wheel_{nm}_tyre", bm, RUBBER, 35)
    bm = bmesh.new()
    lathe(bm, [(-.085,.219),(-.085,.198),(.074,.194),(.088,.200),(.094,.208),(.094,.217),(.088,.221)], M)
    disc(bm, .02, .076, .058, M, .050)
    for i in range(5):
        for da in (-13, 13):
            a = math.radians(72*i+da)
            # paired spokes: converge slightly at hub
            R = M @ Matrix.Rotation(a, 4, 'X')
            vs = []
            for r, w, xo, th in ((.035, .013, .074, .035), (.12, .0125, .080, .028), (.203, .016, .085, .024)):
                vs.append([bm.verts.new(R @ Vector(p)) for p in ((xo-th, -w, r), (xo-.004, -w, r), (xo, -w+.004, r), (xo, w-.004, r), (xo-.004, w, r), (xo-th, w, r))])
            for p, q in zip(vs, vs[1:]):
                for k in range(6): bm.faces.new((p[k], p[(k+1) % 6], q[(k+1) % 6], q[k]))
            bm.faces.new(vs[0]); bm.faces.new(vs[-1][::-1])
    finish(f"wheel_{nm}_rim", bm, ALLOY, 30)
    bm = bmesh.new(); disc(bm, -.03, -.01, .205, M, seg=72); disc(bm, -.145, -.02, .06, M); disc(bm, .07, .081, .030, M, .027)
    finish(f"wheel_{nm}_hub", bm, DARK)
    bm = bmesh.new(); disc(bm, -.015, .012, .15, M, seg=64); finish(f"wheel_{nm}_brake", bm, STEEL)
# self-check: overall size and closed meshes
pts = [v.co for o in bpy.data.objects if not o.name.startswith("mirror") for v in o.data.vertices]
lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
for i, (a, b) in enumerate(((-.875, .875), (-2, 2), (0, 1.5))):
    if abs(lo[i]-a) > .006 or abs(hi[i]-b) > .006: raise RuntimeError(f"size {lo} {hi}")
for o in bpy.data.objects:
    bm = bmesh.new(); bm.from_mesh(o.data)
    bad = sum(not e.is_manifold for e in bm.edges); bm.free()
    if bad: raise RuntimeError(f"{o.name} nonmanifold {bad}")
