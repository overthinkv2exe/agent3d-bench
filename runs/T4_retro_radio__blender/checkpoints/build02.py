import bpy, bmesh, math
from mathutils import Vector

# ---------- materials ----------
def mat(name, rgb, metal=0.0, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*rgb, 1)
    return m

TEAL = mat("teal_case", (0.025, 0.20, 0.21), 0, 0.42)
TEAL_D = mat("teal_dark", (0.015, 0.11, 0.12), 0, 0.55)
CREAM = mat("cream_panel", (0.93, 0.83, 0.63), 0, 0.45)
CHROME = mat("chrome", (0.78, 0.79, 0.80), 0.85, 0.22)
BRASS = mat("brass", (0.78, 0.54, 0.24), 0.7, 0.32)
BLACK = mat("black_plastic", (0.018, 0.018, 0.02), 0, 0.4)
CLOTH = mat("speaker_cloth", (0.035, 0.024, 0.016), 0, 0.95)
DIAL = mat("dial_face", (0.012, 0.02, 0.028), 0, 0.35)
IVORY = mat("ivory_marks", (0.90, 0.84, 0.68), 0, 0.5)
RED = mat("pointer_red", (0.80, 0.03, 0.02), 0, 0.35)
AMBER = mat("amber_jewel", (0.95, 0.38, 0.03), 0, 0.2)
RUBBER = mat("rubber", (0.03, 0.03, 0.03), 0, 0.85)

# ---------- helpers ----------
def loft(name, loops, m, ring=False, smooth=35, weighted=True):
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in l] for l in loops]
    n = len(loops[0])
    pairs = list(zip(vs, vs[1:])) + ([(vs[-1], vs[0])] if ring else [])
    for a, b in pairs:
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if not ring:
        bm.faces.new(vs[0][::-1])
        bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    finish(ob, smooth, weighted)
    return ob

def finish(ob, smooth=35, weighted=True):
    me = ob.data
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(smooth))
    if weighted:
        w = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
        w.keep_sharp = True

def rrect(w, h, r, n=8):
    """Rounded rectangle outline, centred on the origin."""
    r = max(min(r, w / 2 - 1e-4, h / 2 - 1e-4), 0.0015)
    out = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(n + 1):
            a = math.pi / 2 * (k + i / n)
            out.append((sx * (w / 2 - r) + r * math.cos(a), sy * (h / 2 - r) + r * math.sin(a)))
    return out

def rr(name, cx, cz, w, h, r, sections, m, ring=False, n=8, axis="Y"):
    """Loft rounded rectangles; sections = [(depth, inset)...]."""
    loops = []
    for d, ins in sections:
        pts = rrect(w - 2 * ins, h - 2 * ins, r - ins, n)
        if axis == "Y":
            loops.append([(cx + a, d, cz + b) for a, b in pts])
        else:  # Z axis; cx, cz are x, y
            loops.append([(cx + a, cz + b, d) for a, b in pts])
    return loft(name, loops, m, ring)

def lathe(name, o, axis, prof, m, n=40, rib=None, smooth=35):
    """prof = [(height, radius[, rib_depth])]."""
    o, z = Vector(o), Vector(axis).normalized()
    x = Vector((0, 1, 0)) if abs(z.y) < 0.9 else Vector((1, 0, 0))
    x = (x - z * x.dot(z)).normalized()
    y = z.cross(x)
    pat = (0, 0, 0, 0.7, 1, 0.7)
    if rib:
        n = rib * 6
    loops = []
    for p in prof:
        h, r = p[0], p[1]
        d = p[2] if len(p) > 2 else 0
        l = []
        for i in range(n):
            a = 2 * math.pi * i / n
            q = r - d * pat[i % 6]
            l.append(o + z * h + (x * math.cos(a) + y * math.sin(a)) * q)
        loops.append(l)
    return loft(name, loops, m, smooth=smooth)

def box(name, x0, x1, y0, y1, z0, z1, m):
    return loft(name, [[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)] for y in (y0, y1)], m, weighted=False)

def arc(n, a0=0, a1=90):
    return [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]

# ---------- case ----------
E = 0.10
sec = [(-0.36, 0.125), (-0.44, 0.125), (-0.45, 0.115)]
sec += [(-0.45 + E * (1 - math.cos(a)), E * (1 - math.sin(a))) for a in arc(8)]
sec += [(0.150, 0), (0.156, 0.016), (0.178, 0.016), (0.184, 0)]      # seam of the rear shell
sec += [(0.45 - E * (1 - math.sin(a)), E * (1 - math.cos(a))) for a in arc(8)]
rr("body", 0, 1.0, 3.0, 1.8, 0.24, sec, TEAL, n=12)

for i, (x, y) in enumerate(((-1.15, -0.24), (1.15, -0.24), (-1.15, 0.24), (1.15, 0.24)), 1):
    lathe(f"foot_{i}", (x, y, 0), (0, 0, 1), [(0, 0.085), (0.012, 0.097), (0.13, 0.11)], RUBBER)

# ---------- fascia ----------
rr("trim", 0, 1.0, 2.752, 1.552, 0.117,
   [(-0.355, 0), (-0.437, 0), (-0.445, 0.007), (-0.445, 0.02), (-0.437, 0.027), (-0.355, 0.027)],
   CHROME, ring=True, n=12)
panel = rr("front_panel", 0, 1.0, 2.71, 1.51, 0.10, [(-0.35, 0), (-0.425, 0), (-0.426, 0.001)], CREAM, n=12)

GX, GZ, GW, GH = -0.66, 1.0, 1.28, 1.2
DX, DZ, DW, DH = 0.72, 1.35, 1.14, 0.50
for (cx, cz, w, h) in ((GX, GZ, GW - 0.05, GH - 0.05), (DX, DZ, DW - 0.05, DH - 0.05)):
    cut = rr("cutter", cx, cz, w, h, 0.05, [(-0.6, 0), (-0.2, 0)], CREAM)
    cut.modifiers.clear()
    panel.modifiers.clear()
    b = panel.modifiers.new("b", "BOOLEAN")
    b.operation, b.solver, b.object = "DIFFERENCE", "EXACT", cut
    bpy.context.view_layer.objects.active = panel
    bpy.ops.object.modifier_apply(modifier="b")
    bpy.data.objects.remove(cut)
finish(panel)

# ---------- speaker grille ----------
def bezel(name, cx, cz, w, h, r, t, top, m):
    return rr(name, cx, cz, w, h, r,
              [(-0.40, 0), (top + 0.012, 0), (top + 0.003, 0.004), (top, 0.012), (top, t * 0.55),
               (top + 0.006, t * 0.75), (top + 0.03, t), (-0.40, t)], m, ring=True)

bezel("grille_frame", GX, GZ, GW, GH, 0.075, 0.042, -0.468, CHROME)
rr("grille_cloth", GX, GZ, GW - 0.03, GH - 0.03, 0.06, [(-0.350, 0), (-0.378, 0)], CLOTH)
NS = 15
inner = GH - 0.084
pitch = inner / NS
for i in range(NS):
    z = GZ - inner / 2 + pitch * (i + 0.5)
    half = GW / 2 - 0.03 - (0.012 if i in (0, NS - 1) else 0)
    prof = rrect(0.075, 0.042, 0.018, 5)
    loft(f"grille_slat_{i+1:02d}",
         [[(x, -0.4085 + a, z + b) for a, b in prof] for x in (GX - half, GX + half)], BRASS)
# vertical support ribs behind the slat fronts
for i, x in enumerate((GX - 0.31, GX, GX + 0.31), 1):
    box(f"grille_rib_{i}", x - 0.011, x + 0.011, -0.425, -0.37, GZ - inner / 2 - 0.01, GZ + inner / 2 + 0.01, BLACK)

# ---------- tuning dial ----------
bezel("dial_bezel", DX, DZ, DW, DH, 0.075, 0.045, -0.475, CHROME)
rr("dial_face", DX, DZ, DW - 0.03, DH - 0.03, 0.06, [(-0.350, 0), (-0.385, 0)], DIAL)
X0, X1 = DX - 0.44, DX + 0.44
F0, F1 = -0.392, -0.380
box("dial_scale_upper", X0 - 0.02, X1 + 0.02, F0, F1, 1.392, 1.400, IVORY)
box("dial_scale_lower", X0 - 0.02, X1 + 0.02, F0, F1, 1.300, 1.308, BRASS)
for i in range(25):
    x = X0 + (X1 - X0) * i / 24
    big = i % 4 == 0
    t = 0.0055 if big else 0.0032
    box(f"dial_tick_{i+1:02d}", x - t, x + t, F0, F1, 1.396, 1.495 if big else 1.445, IVORY)
for i in range(17):
    x = X0 + (X1 - X0) * i / 16
    big = i % 4 == 0
    t = 0.0055 if big else 0.0032
    box(f"dial_tick_{i+26:02d}", x - t, x + t, F0, F1, 1.215 if big else 1.260, 1.304, BRASS)
PX = DX + 0.165
rr("dial_pointer", PX, DZ, 0.020, 0.385, 0.006, [(-0.380, 0), (-0.412, 0), (-0.416, 0.004)], RED, n=3)

# ---------- knobs ----------
def knob(name, x, z, ang):
    o, ax = (x, 0, z), (0, -1, 0)
    lathe(name + "_ring", o, ax, [(0.41, 0.25), (0.432, 0.25), (0.440, 0.242), (0.440, 0.225), (0.434, 0.215)], CHROME, 72)
    lathe(name, o, ax, [(0.42, 0.212), (0.462, 0.212), (0.470, 0.206), (0.470, 0.200, 0.016), (0.600, 0.192, 0.016),
                        (0.614, 0.187, 0.012), (0.624, 0.176, 0.0), (0.626, 0.165)], BLACK, rib=28)
    lathe(name + "_cap", o, ax, [(0.61, 0.150), (0.632, 0.150), (0.639, 0.144), (0.639, 0.132), (0.631, 0.122),
                                 (0.633, 0.06), (0.634, 0.01)], CHROME, 64)
    u = Vector((math.sin(ang), 0, math.cos(ang)))
    v = Vector((math.cos(ang), 0, -math.sin(ang)))
    c = Vector((x, 0, z))
    loft(name + "_mark", [[c + u * a + v * b + Vector((0, y, 0)) for a, b in
                           ((0.045, -0.009), (0.118, -0.009), (0.118, 0.009), (0.045, 0.009))]
                          for y in (-0.625, -0.640)], RED, weighted=False)

knob("knob_left", 0.41, 0.66, math.radians(-40))
knob("knob_right", 1.03, 0.66, math.radians(28))

lathe("indicator_ring", (DX, 0, 0.455), (0, -1, 0), [(0.41, 0.036), (0.436, 0.036), (0.442, 0.030), (0.442, 0.02)], CHROME, 32)
lathe("indicator", (DX, 0, 0.455), (0, -1, 0),
      [(0.43, 0.025)] + [(0.440 + 0.018 * math.sin(a), 0.025 * math.cos(a)) for a in arc(6, 0, 84)], AMBER, 32)

# ---------- carrying handle ----------
HX, HT, HR = 1.10, 2.35, 0.20
path = [(-HX, 1.90, -90)]
path += [(-HX + HR - HR * math.cos(a), HT - HR + HR * math.sin(a), math.degrees(a) - 90) for a in arc(12)]
path += [(-x, z, -t) for x, z, t in reversed(path)]
loops = []
for x, z, t in path:
    # t = signed lean of the outward normal away from +Z
    nx, nz = math.sin(math.radians(t)), math.cos(math.radians(t))
    loops.append([(x + nx * b, a, z + nz * b) for a, b in rrect(0.17, 0.05, 0.022, 5)])
loft("handle", loops, CHROME)

GL = 0.74
gs = [(-GL, 0.022), (-GL + 0.007, 0.009), (-GL + 0.022, 0)]
NG = 13
for i in range(NG):
    x = -0.60 + 1.2 * i / (NG - 1)
    gs += [(x - 0.013, 0), (x - 0.006, 0.009), (x + 0.006, 0.009), (x + 0.013, 0)]
gs += [(GL - 0.022, 0), (GL - 0.007, 0.009), (GL, 0.022)]
loft("handle_grip", [[(x, a, HT + b) for a, b in rrect(0.25 - 2 * i, 0.115 - 2 * i, 0.05 - i, 7)] for x, i in gs], BLACK)

for s, tag in ((-1, "left"), (1, "right")):
    rr(f"handle_bracket_{tag}", s * HX, 0, 0.17, 0.25, 0.04,
       [(1.88, 0), (1.995, 0), (2.006, 0.004), (2.010, 0.014)], CHROME, axis="Z")
    lathe(f"handle_pin_{tag}", (s * HX, 0, 1.955), (0, -1, 0),
          [(-0.142, 0.022), (-0.136, 0.030), (0.136, 0.030), (0.142, 0.022)], BRASS, 28)

# ---------- telescopic antenna ----------
AX, AY = 1.22, 0.27
lathe("antenna_base", (AX, AY, 0), (0, 0, 1), [(1.88, 0.075), (1.915, 0.075), (1.925, 0.066), (1.925, 0.052), (1.965, 0.046)], BLACK, 40)
lathe("antenna_joint", (AX, AY, 1.985), (0, 0, 1),
      [(0.047 * math.sin(a), 0.047 * math.cos(a)) for a in arc(14, -82, 82)], CHROME, 32)
tilt = math.radians(9)
d = Vector((math.sin(tilt), 0, math.cos(tilt)))
p = Vector((AX, AY, 1.985))
s0 = 0.02
for i, (r, L) in enumerate(((0.034, 0.42), (0.027, 0.34), (0.021, 0.32), (0.0155, 0.30), (0.0105, 0.26)), 1):
    lathe(f"antenna_segment_{i}", p, d,
          [(s0, r), (s0 + L - 0.022, r), (s0 + L - 0.018, r * 1.1), (s0 + L - 0.005, r * 1.1), (s0 + L, r * 0.9)],
          CHROME, 28)
    s0 += L - 0.02
s0 += 0.02
lathe("antenna_tip", p + d * (s0 + 0.012), d,
      [(0.024 * math.sin(a), 0.024 * math.cos(a)) for a in arc(12, -80, 80)], BLACK, 24)

# ---------- rear and side details ----------
rr("back_cover", 0, 0.98, 2.4, 1.3, 0.12, [(0.43, 0), (0.458, 0), (0.465, 0.008)], TEAL_D)
for i in range(9):
    z = 1.05 + i * 0.05
    rr(f"back_vent_{i+1}", 0, z, 1.5, 0.022, 0.010, [(0.455, 0), (0.472, 0), (0.475, 0.003)], BLACK, n=4)
for i, (x, z) in enumerate(((-1.08, 0.45), (1.08, 0.45), (-1.08, 1.51), (1.08, 1.51)), 1):
    lathe(f"back_screw_{i}", (x, 0, z), (0, 1, 0), [(0.455, 0.034), (0.470, 0.034), (0.477, 0.022)], CHROME, 24)
lathe("jack_ring", (0, -0.08, 0.62), (1, 0, 0), [(1.48, 0.055), (1.512, 0.055), (1.52, 0.047), (1.52, 0.03)], CHROME, 32)
lathe("jack_socket", (0, -0.08, 0.62), (1, 0, 0), [(1.50, 0.026), (1.5225, 0.026)], BLACK, 24)

# ---------- self-check: closed solids, positive volume, antenna height ----------
top = 0
for ob in bpy.data.objects:
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bad = sum(not e.is_manifold for e in bm.edges)
    vol = bm.calc_volume(signed=True)
    top = max(top, max(v.co.z for v in bm.verts))
    bm.free()
    if bad or vol <= 0:
        raise RuntimeError(f"{ob.name}: bad edges {bad}, volume {vol}")
if not 3.1 < top < 3.9:
    raise RuntimeError(f"antenna top {top}")
