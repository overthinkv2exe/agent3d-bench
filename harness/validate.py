"""Independent validator. usage: validate.py <task> <glb> [out.json]. Checks were fixed before any measured run.
A run passes when every REQUIRED check passes. 'score' is the share of all checks passed."""
import json, sys, itertools, numpy as np, trimesh, manifold3d as m3
from glbio import load
norm = lambda s: s.lower().replace("-", "_").replace(" ", "_").replace(".", "_").replace("/", "_")

class S:
    def __init__(s, glb, tolerant=False):
        s.g = load(glb); s.parts = s.g["parts"]; s.checks = []; s.fixed = 0
        if tolerant:
            for p in s.parts: p["mesh"], n = reorient_slivers(p["mesh"]); s.fixed += n
    def get(s, name): return [p for p in s.parts if any(norm(n) == name or norm(n).startswith(name + "_") for n in p["names"])]
    def V(s, name):
        ps = s.get(name); return np.vstack([p["mesh"].vertices for p in ps]) if ps else None
    def bb(s, name):
        v = s.V(name); return None if v is None else np.array([v.min(0), v.max(0)])
    @property
    def all(s): v = np.vstack([p["mesh"].vertices for p in s.parts]); return np.array([v.min(0), v.max(0)])
    def ck(s, id, ok, detail="", req=True): s.checks.append({"id": id, "ok": bool(ok), "required": req, "detail": str(detail)[:300]})
    def near(s, id, a, b, tol, req=True):
        if a is None: return s.ck(id, False, "missing", req)
        e = float(np.abs(np.asarray(a, float) - np.asarray(b, float)).max()); s.ck(id, e <= tol, f"max error {e:.4f}, tolerance {tol}", req)
    def names(s, need, id="named_parts", req=True):
        miss = [n for n in need if not s.get(n)]; s.ck(id, not miss, f"missing: {miss}" if miss else f"{len(need)} found", req)
    def mats(s, n):
        used = {i for p in s.parts for i in p["materials"]}; c = len({(s.g["colors"][i]) for i in used}); s.ck(f"materials_ge_{n}", c >= n, f"{c} distinct base colours")
    def topo(s, req_all):
        bad = [p["name"] for p in s.parts if not closed(p["mesh"])]; s.ck("all_meshes_closed", not bad, f"{len(s.parts)-len(bad)}/{len(s.parts)} closed; open: {bad[:8]}", req_all)
    def attached(s, tol):
        n = len(s.parts); bb = [np.array([p["mesh"].vertices.min(0) - tol, p["mesh"].vertices.max(0) + tol]) for p in s.parts]
        par = list(range(n))
        def r(i):
            while par[i] != i: i = par[i]
            return i
        # split each part into its loose pieces first, so a floating piece inside a named part is found too
        pcs = []
        for p in s.parts: pcs += pieces(p["mesh"])
        n = len(pcs); par = list(range(n)); bb = [np.array([q.vertices.min(0) - tol, q.vertices.max(0) + tol]) for q in pcs]; tri = [None] * n
        for a, b in itertools.combinations(range(n), 2):
            if r(a) == r(b) or (bb[a][0] > bb[b][1]).any() or (bb[b][0] > bb[a][1]).any(): continue
            if touch(pcs[a], pcs[b], tol): par[r(a)] = r(b)
        k = len({r(i) for i in range(n)}); s.ck("nothing_floats", k == 1, f"{k} disconnected group(s) from {n} pieces at gap tolerance {tol}")
    def ray_open(s, id, o, d, req=True, parts=None):
        h = sum(len(p["mesh"].ray.intersects_location([o], [d])[0]) for p in (parts or s.parts)); s.ck(id, h == 0, f"{h} hits", req)

def reorient_slivers(m):
    """Amendment 1: make winding consistent if, and only if, every triangle that has to flip has (nearly) zero area."""
    if m.is_winding_consistent or not len(m.faces): return m, 0
    q = m.copy(); trimesh.repair.fix_winding(q)
    a = m.area_faces
    key = lambda f: np.array([np.roll(r, -r.argmin()) for r in f]); ch = (key(m.faces) != key(q.faces)).any(1)
    if ch.mean() > .5: ch = ~ch; q.invert()
    return (q, int(ch.sum())) if (a[ch] <= 1e-8 * float(np.ptp(m.vertices, axis=0).max()) ** 2).all() else (m, 0)
def closed(m):
    if not len(m.faces): return False
    e = np.sort(m.edges, axis=1); _, c = np.unique(e, axis=0, return_counts=True); return bool((c % 2 == 0).all() and (c == 2).mean() > 0.995)
def pieces(m):
    lab = trimesh.graph.connected_component_labels(m.face_adjacency, node_count=len(m.faces)); return [trimesh.Trimesh(*sub(m, lab == k), process=False) for k in range(lab.max() + 1)] if len(m.faces) else []
def sub(m, mask): f = m.faces[mask]; u, inv = np.unique(f, return_inverse=True); return m.vertices[u], inv.reshape(-1, 3)
def sample(m, n=600): return np.vstack([m.vertices, trimesh.sample.sample_surface(m, n, seed=1)[0]])
def touch(a, b, tol):
    for x, y in ((a, b), (b, a)):
        q = sample(x); lo, hi = y.vertices.min(0) - tol, y.vertices.max(0) + tol; q = q[((q >= lo) & (q <= hi)).all(1)]
        if not len(q): continue
        if len(q) > 1500: q = q[np.random.default_rng(1).choice(len(q), 1500, False)]
        for k in range(0, len(q), 50):   # Amendment 2: small batches bound the memory; the distances are the same
            if trimesh.proximity.closest_point(y, q[k:k + 50])[1].min() <= tol: return True
        try:
            if y.is_watertight and y.contains(q[:300]).any(): return True
        except Exception: pass
    return False
def man(m): return m3.Manifold(m3.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
def genus(m): return None if not m.is_watertight else int(round((2 * len(pieces(m)) - m.euler_number) / 2))
def iou(a, b):
    try: A, B = man(a), man(b)
    except m3.ManifoldError: return None   # Amendment 1: a mesh the kernel rejects is a failed check, not a crash
    if A.status() != m3.Error.NoError or B.status() != m3.Error.NoError: return None
    i = (A ^ B).volume(); return i / (A.volume() + B.volume() - i)
def one(s, name):
    ps = s.get(name)
    if not ps: return None
    return trimesh.util.concatenate([p["mesh"] for p in ps]) if len(ps) > 1 else ps[0]["mesh"]
def solid(s, name, bbox=None, tol=0.01, g=None, vol=None, req=True):
    m = one(s, name)
    if m is None: return s.ck(f"{name}_present", False, "missing", req)
    k = len(pieces(m)); s.ck(f"{name}_single_watertight", m.is_watertight and m.is_winding_consistent and m.volume > 0 and k == 1, f"watertight={m.is_watertight} winding={m.is_winding_consistent} pieces={k} volume={m.volume:.4f}", req)
    if bbox is not None: s.near(f"{name}_bbox", m.bounds, bbox, tol, req)
    if g is not None: s.ck(f"{name}_genus", genus(m) == g, f"genus {genus(m)}, expected {g}", req)
    if vol is not None: s.ck(f"{name}_volume", abs(m.volume / vol - 1) < 0.02, f"{m.volume:.4f} vs {vol:.4f}", req)
    return m

# analytic references, built with manifold3d (not with a tested engine)
def cy(r, axis, c, a, b, n=128):
    m = m3.Manifold.cylinder(b - a, r, r, n)
    if axis == "z": return m.translate((c[0], c[1], a))
    return m.rotate((-90, 0, 0)).translate((c[0], a, c[1]))   # axis y, c=(x,z)
def bx(x, y, z): return m3.Manifold.cube((x[1] - x[0], y[1] - y[0], z[1] - z[0])).translate((x[0], y[0], z[0]))
def ref(task):
    if task.startswith("T1"):
        f = bx((-2, 2), (-1, 1), (-.2, .2)) - cy(.5, "z", (0, 0), -1, 1)
        for x in (-1.4, 1.4):
            for y in (-.5, .5): f -= cy(.25, "z", (x, y), -1, 1)
        return {"flange": f}
    b = bx((-2, 2), (-1, 1), (0, .3))
    for x in (-1.7, 1.7):
        for y in (-.7, .7): b -= cy(.15, "z", (x, y), -1, 1)
    for y in ((.35, .65), (-.65, -.35)): b += bx((-.5, .5), y, (.2, 1.5)) + cy(.5, "y", (0, 1.5), *y)
    b -= cy(.26, "y", (0, 1.5), -.9, .9)
    a = cy(.45, "y", (0, 1.5), -.3, .3) + bx((0, 3), (-.3, .3), (1.3, 1.7)); a -= cy(.26, "y", (0, 1.5), -1, 1) + cy(.15, "y", (2.7, 1.5), -1, 1)
    p = cy(.25, "y", (0, 1.5), -.81, .9) + cy(.4, "y", (0, 1.5), -.95, -.8); c = cy(.38, "y", (0, 1.5), .7, .8) - cy(.26, "y", (0, 1.5), 0, 1)
    return {"base": b, "arm": a, "pin": p, "clip": c}
def tm(m): q = m.to_mesh(); return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=False)

def radii(m, z):
    sec = m.section([0, 0, 1], [0, 0, z])
    return None if sec is None else np.linalg.norm(sec.vertices[:, :2], axis=1)

def T1(s):
    R = tm(ref("T1")["flange"]); m = solid(s, "flange", R.bounds, 0.002, 5, R.volume); s.names(["flange"]); s.mats(1)
    if m is not None and m.is_watertight:
        v = iou(m, R); s.ck("iou_ge_0.985", v is not None and v >= 0.985, f"IoU {v}")
        ok = all(not m.contains([[x, y, 0]])[0] for x, y in [(0, 0), (0.48, 0), (1.4, .5), (-1.4, .5), (1.4, -.5), (-1.4, -.5), (1.4, .73)]) and m.contains([[0.52, 0, 0], [1.4, .77, 0]]).all(); s.ck("hole_radii_and_positions", ok)
    s.ck("no_extra_parts", len(s.parts) == 1, f"{len(s.parts)} mesh node(s)", False)
def T2(s):
    R = {k: tm(v) for k, v in ref("T2").items()}; G = {"base": 6, "arm": 2, "pin": 0, "clip": 1}; M = {}
    s.names(list(R))
    for k in R: M[k] = solid(s, k, R[k].bounds, 0.01, G[k], R[k].volume)
    ok = [k for k in M if M[k] is not None and M[k].is_watertight]
    for k in ok: v = iou(M[k], R[k]); s.ck(f"{k}_iou_ge_0.97", v is not None and v >= .97, f"IoU {v}")
    try: tot = {f"{a}-{b}": (man(M[a]) ^ man(M[b])).volume() for a, b in itertools.combinations(ok, 2)}
    except m3.ManifoldError: tot = {"a mesh was rejected by the kernel": 1.0}
    s.ck("no_interference", len(ok) == 4 and max(tot.values(), default=1) < 1e-4, {k: round(v, 6) for k, v in tot.items() if v > 0} or "all intersection volumes are 0"); s.mats(3)
    s.ck("no_extra_parts", len(s.parts) == 4, f"{len(s.parts)} mesh node(s)", False)
def T3(s):
    s.names(["jug"]); m = solid(s, "jug", g=1); s.mats(1)
    if m is None: return
    b = m.bounds; s.near("height", [b[0][2], b[1][2]], [0, 3], .03); s.near("spout_reach", b[0][0], -.9, .12, False); s.near("handle_reach", b[1][0], 1.3, .15, False)
    def outer(z):   # use the +-Y side, away from handle and spout
        sec = m.section([0, 0, 1], [0, 0, z])
        if sec is None: return None
        v = sec.vertices; q = v[np.abs(np.arctan2(v[:, 0], np.abs(v[:, 1]))) < .5]; return np.linalg.norm(q[:, :2], axis=1).max() if len(q) else None
    for z, r, t in ((.03, .6, .12), (1.1, 1., .1), (2.3, .5, .08)): s.near(f"radius_z{z}", outer(z), r, t)
    h = m.ray.intersects_location([[0.01, 0.013, 5]], [[0, 0, -1]])[0]; z = sorted(h[:, 2]) if len(h) else []
    s.ck("open_and_hollow", len(z) == 2 and z[1] < .3, f"axis hits z={np.round(z,3)}"); s.ck("floor_thickness", len(z) == 2 and .07 <= z[1] - z[0] <= .27, "", False)
    w = m.ray.intersects_location([[0.01, 0.007, 1.1]], [[0, 1, 0]])[0]; y = sorted(w[:, 1]) if len(w) else []; s.ck("wall_thickness", len(y) == 2 and .06 <= y[1] - y[0] <= .15, f"{np.round(y,3)}")
    sec = m.section([0, 0, 1], [0, 0, .7]); n = len(sec.vertices) if sec is not None else 0; s.ck("smooth_ge_40_segments", n >= 80, f"{n} section vertices over inner and outer wall")
def T4(s):
    s.names(["body", "grille", "dial", "dial_pointer", "knob_left", "knob_right", "handle", "antenna"] + [f"foot_{i}" for i in range(1, 5)]); s.topo(False); s.mats(5); s.attached(.01); a = s.all
    s.ck("grounded", abs(a[0][2]) < .01, a[0][2]); b = s.bb("body")
    if b is not None: s.near("body_size", b, [[-1.5, -.45, .1], [1.5, .45, 1.9]], .06)
    s.ck("grille_detail", sum(len(pieces(p["mesh"])) for p in s.get("grille")) >= 12 or any((genus(p["mesh"]) or 0) >= 12 for p in s.get("grille")) or sum(len(p["mesh"].faces) for p in s.get("grille")) >= 300, "at least 12 pieces, 12 openings or 300 faces")
    g = s.bb("grille"); d = s.bb("dial"); kl, kr, h, an = s.bb("knob_left"), s.bb("knob_right"), s.bb("handle"), s.bb("antenna")
    if g is not None and d is not None: s.ck("grille_left_dial_right_front", g.mean(0)[0] < 0 < d.mean(0)[0] and g[0][1] < -.4 and d[0][1] < -.4)
    if kl is not None and kr is not None and d is not None: s.ck("knobs_below_dial", kl.mean(0)[0] < kr.mean(0)[0] and max(kl.mean(0)[2], kr.mean(0)[2]) < d.mean(0)[2]); s.ck("knobs_protrude", max(kl[0][1], kr[0][1]) <= -.55, f"{kl[0][1]:.3f} {kr[0][1]:.3f}")
    s.ck("knob_grip_detail", all(sum(len(p["mesh"].faces) for p in s.get(k)) >= 150 for k in ("knob_left", "knob_right")), "at least 150 triangles each", False)
    if h is not None and b is not None: s.ck("handle_span_and_gap", np.ptp(h[:, 0]) >= 1.95 and h[1][2] > b[1][2] + .15, np.round(h, 2).tolist())
    if an is not None: s.ck("antenna_height", 3 <= an[1][2] <= 4.05, an[1][2]); s.ck("antenna_segments", sum(len(pieces(p["mesh"])) for p in s.get("antenna")) >= 3 or sum(len(p["mesh"].faces) for p in s.get("antenna")) >= 100, "", False)
def T5(s):
    W = ["wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr"]; D = ["door_fl", "door_fr", "door_rl", "door_rr"]; a = s.all
    s.names(["body", "windshield", "window_rear", "window_fl", "window_fr", "window_rl", "window_rr", "headlight_l", "headlight_r", "taillight_l", "taillight_r", "bumper_front", "bumper_rear", "mirror_l", "mirror_r"] + W + D + [d.replace("door", "handle") for d in D]); s.topo(False); s.mats(5); s.attached(.015)
    s.ck("grounded", abs(a[0][2]) < .015, a[0][2]); s.near("length_and_height", [np.ptp(a[:, 1]), a[1][2]], [4, 1.5], .12); b = s.bb("body")
    if b is not None: s.near("body_width", np.ptp(b[:, 0]), 1.75, .12); s.ck("ground_clearance", .1 <= b[0][2] <= .32, b[0][2])
    for w, x, y in zip(W, (-1, 1, -1, 1), (-1.25, -1.25, 1.25, 1.25)):
        q = s.bb(w)
        if q is None: s.ck(w, False, "missing"); continue
        s.ck(w, abs(q.mean(0)[1] - y) < .04 and abs(np.ptp(q[:, 2]) / 2 - .31) < .015 and abs(q[0][2]) < .015 and q.mean(0)[0] * x > .5, np.round(q, 3).tolist())
        mats = {i for p in s.get(w) for i in p["materials"]}; s.ck(f"{w}_tyre_and_rim", len(mats) >= 2, f"{len(mats)} materials", False)
    f, r = s.bb("windshield"), s.bb("window_rear")
    if f is not None and r is not None: s.ck("front_faces_minus_y", f.mean(0)[1] < r.mean(0)[1] and s.bb("headlight_l") is not None and s.bb("headlight_l").mean(0)[1] < 0)
    for l, q in (("door_fl", "door_fr"), ("door_rl", "door_rr"), ("mirror_l", "mirror_r")):
        A, B = s.bb(l), s.bb(q); s.ck(f"symmetric_{l[:-1]}", A is not None and B is not None and A.mean(0)[0] < 0 < B.mean(0)[0] and np.abs(A.mean(0) * [-1, 1, 1] - B.mean(0)).max() < .03, "", False)
def T6(s):
    s.names(["plinth", "wall", "cornice"] + [f"column_{i}" for i in range(1, 5)] + [f"arch_{i}" for i in range(1, 4)] + [f"arch_{i}_keystone" for i in range(1, 4)]); s.topo(False); s.mats(2); s.attached(.01); a = s.all
    s.near("overall_z", [a[0][2], a[1][2]], [0, 4.1], .03); p = s.bb("plinth")
    if p is not None: s.near("plinth_size", p, [[-3.6, -.9, 0], [3.6, .9, .4]], .03)
    for i, x in enumerate((-3, -1, 1, 3), 1):
        c = s.bb(f"column_{i}"); s.ck(f"column_{i}", c is not None and abs(c.mean(0)[0] - x) < .03 and abs(c.mean(0)[1]) < .03 and abs(c[0][2] - .4) < .03 and abs(c[1][2] - 2.5) < .03, None if c is None else np.round(c, 3).tolist())
    for i, x in enumerate((-2, 0, 2), 1):
        n = sum(len(pieces(q["mesh"])) for q in s.get(f"arch_{i}")); s.ck(f"arch_{i}_voussoirs", n >= 9, f"{n} separate stones")
        s.ray_open(f"bay_{i}_open", [x + .013, -9, 1.5], [0, 1, 0]); s.ray_open(f"bay_{i}_open_under_crown", [x + .013, -9, 3.15], [0, 1, 0])
    v = s.V("cornice"); w = s.bb("wall")
    if v is not None and w is not None: s.ck("cornice_projects", v[:, 1].min() < w[0][1] - .02 and v[:, 1].max() > w[1][1] + .02, "", False)
def T7(s):
    s.names(["pedestal", "body", "head", "snout", "nose", "eye_l", "eye_r", "ear_l", "ear_r", "leg_fl", "leg_fr", "tail", "tail_tip", "chest"]); s.topo(False); s.mats(4); s.attached(.01); a = s.all
    s.near("height", [a[0][2], a[1][2]], [0, 2.4], .06); s.ck("triangle_budget", 300 <= s.g["tris"] <= 20000, s.g["tris"]); p = s.bb("pedestal")
    if p is not None: s.ck("pedestal", .68 <= np.ptp(p[:, 0]) / 2 <= .95 and .18 <= p[1][2] <= .45, np.round(p, 2).tolist())
    B = {k: s.bb(k) for k in ("head", "body", "nose", "snout", "ear_l", "ear_r", "eye_l", "eye_r", "leg_fl", "leg_fr", "tail")}
    if all(v is not None for v in B.values()):
        c = {k: v.mean(0) for k, v in B.items()}; s.ck("front_faces_minus_y", c["nose"][1] < c["head"][1] and c["tail"][1] > c["nose"][1]); s.ck("head_above_body", c["head"][2] > c["body"][2] and B["ear_l"][1][2] > B["head"][1][2] - .02)
        for x in ("ear", "eye"): s.ck(f"{x}s_mirrored", c[x + "_l"][0] < 0 < c[x + "_r"][0] and np.abs(c[x + "_l"] * [-1, 1, 1] - c[x + "_r"]).max() < .02)
        s.ck("paws_on_pedestal", p is not None and max(abs(B[l][0][2] - p[1][2]) for l in ("leg_fl", "leg_fr")) < .05, "", False)
SPHERE = {"T1": (0, 0, 0, 2.3), "T2": (.5, 0, 1, 2.9), "T3": (.2, 0, 1.5, 1.95), "T4": (0, 0, 1.8, 2.5), "T5": (0, 0, .75, 2.3), "T6": (0, 0, 2.05, 4.3), "T7": (0, 0, 1.2, 1.55)}
def run(task, glb, tolerant=False):
    try: s = S(glb, tolerant)
    except Exception as e: return {"task": task, "pass": False, "score": 0.0, "checks": [{"id": "glb_loads", "ok": False, "required": True, "detail": repr(e)}]}
    s.ck("glb_loads", len(s.parts) > 0, f"{len(s.parts)} mesh nodes")
    if s.parts:
        try: globals()[task[:2]](s)
        except MemoryError: raise   # Amendment 2: running out of memory is not a verdict about the model
        except Exception as e: s.ck("validator_exception", False, repr(e))
    c = s.checks; return {"task": task, "pass": all(x["ok"] for x in c if x["required"]), "score": round(sum(x["ok"] for x in c) / len(c), 4), "required_passed": f"{sum(x['ok'] for x in c if x['required'])}/{sum(x['required'] for x in c)}",
        "reoriented_zero_area_triangles": s.fixed, "triangles": int(s.g["tris"]), "mesh_nodes": len(s.parts), "textures": s.g["textures"], "closed_meshes": f"{sum(closed(p['mesh']) for p in s.parts)}/{len(s.parts)}", "checks": c}
if __name__ == "__main__":
    r = run(sys.argv[1], sys.argv[2]); t = json.dumps(r, indent=1, default=str)
    if len(sys.argv) > 3: open(sys.argv[3], "w", encoding="utf-8").write(t)
    print(r["task"], "PASS" if r["pass"] else "FAIL", r["score"], [c["id"] + ": " + c["detail"] for c in r["checks"] if not c["ok"]])
