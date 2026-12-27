"""Synthetic fixtures that calibrate the validator and the tools. Hand-written, NOT model output and NOT benchmark results."""
import sys, json, pathlib, tempfile, subprocess, time, concurrent.futures as cf
H = pathlib.Path(__file__).resolve().parent.parent / "harness"; sys.path.insert(0, str(H))
import numpy as np, trimesh, validate as V
from common import CFG
tmp = pathlib.Path(tempfile.mkdtemp())
def save(parts, name, colors=None):
    sc = trimesh.Scene(); R = trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])
    for i, (k, m) in enumerate(parts.items()):
        m = m.copy(); m.apply_transform(R); m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=k, baseColorFactor=[40 * (i % 6) + 10, 90, 200 - 20 * (i % 8), 255])); sc.add_geometry(m, node_name=k, geom_name=k)
    p = tmp / name; sc.export(p); return p
def expect(label, r, want):
    ok = r["pass"] == want; print("ok  " if ok else "BAD ", label, "pass" if r["pass"] else "fail", r["score"], [] if ok else [c for c in r["checks"] if not c["ok"]]); return ok
res = []
f = {k: V.tm(v) for k, v in V.ref("T1").items()}; res.append(expect("T1 reference", V.run("T1", save(f, "a.glb")), True))
w = V.tm(V.ref("T1")["flange"] - V.cy(.1, "z", (0.9, 0), -1, 1)); res.append(expect("T1 extra hole", V.run("T1", save({"flange": w}, "b.glb")), False))
w = f["flange"].copy(); w.faces = w.faces[1:]; res.append(expect("T1 missing face", V.run("T1", save({"flange": w}, "c.glb")), False))
j = {k: V.tm(v) for k, v in V.ref("T2").items()}; res.append(expect("T2 reference", V.run("T2", save(j, "d.glb")), True))
w = dict(j); w["arm"] = j["arm"].copy(); w["arm"].apply_translation([0.05, 0, 0]); res.append(expect("T2 arm shifted into pin", V.run("T2", save(w, "e.glb")), False))

import manifold3d as m3
def B(x, y, z): return trimesh.creation.box(bounds=[[x[0], y[0], z[0]], [x[1], y[1], z[1]]])
def C(r, a, c, lo, hi, n=48): return V.tm(V.cy(r, a, c, lo, hi, n))
def U(*ms): return trimesh.util.concatenate(ms)
# T3: revolved jug with a loop handle
import scipy.interpolate as si
z = np.linspace(0, 3, 60); ro = si.PchipInterpolator([0, 1.1, 2.3, 3], [.6, 1, .5, .65])(z)
rev = lambda P: m3.CrossSection([P]).revolve(96)
outer = rev([(0, 0)] + list(zip(ro, z)) + [(0, 3)]); zi = np.r_[.15, z[z > .2][:-1], 3.05]; inner = rev([(0, .15)] + list(zip(np.interp(zi, z, ro) - .1, zi)) + [(0, 3.05)])
t = np.linspace(-1.25, 1.65, 24); pts = [(.55 + .7 * np.cos(a), 0, 1.75 + .75 * np.sin(a)) for a in t]; sp = m3.Manifold.sphere(.07, 24)
hd = m3.Manifold(); 
for p, q in zip(pts, pts[1:]): hd += m3.Manifold.batch_hull([sp.translate(p), sp.translate(q)])
jug = V.tm(outer + hd - inner)
res.append(expect("T3 jug", V.run("T3", save({"jug": jug}, "t3.glb")), True))
res.append(expect("T3 jug without handle", V.run("T3", save({"jug": V.tm(outer - inner)}, "t3b.glb")), False))
# T4
P = {"body": B((-1.5, 1.5), (-.45, .45), (.1, 1.9)), "grille": U(*[B((-1.3, -.1), (-.5, -.44), (.4 + .1 * i, .45 + .1 * i)) for i in range(12)]), "dial": B((.2, 1.3), (-.5, -.44), (1.1, 1.7)), "dial_pointer": B((.7, .72), (-.52, -.49), (1.15, 1.65)),
     "knob_left": C(.15, "y", (.4, .6), -.6, -.44), "knob_right": C(.15, "y", (1.1, .6), -.6, -.44), "handle": U(B((-1.1, -1), (-.1, .1), (1.85, 2.3)), B((1, 1.1), (-.1, .1), (1.85, 2.3)), B((-1.1, 1.1), (-.1, .1), (2.25, 2.4))),
     "antenna": U(C(.05, "z", (1.3, .3), 1.85, 2.4), C(.035, "z", (1.3, .3), 2.4, 3), C(.02, "z", (1.3, .3), 3, 3.5))}
for i, (x, y) in enumerate(((-1.2, -.3), (1.2, -.3), (-1.2, .3), (1.2, .3)), 1): P[f"foot_{i}"] = C(.08, "z", (x, y), 0, .12)
res.append(expect("T4 radio", V.run("T4", save(P, "t4.glb")), True)); P["foot_1"].apply_translation([0, 0, -.2]); P["foot_1"].apply_translation([5, 0, .2]); res.append(expect("T4 floating foot", V.run("T4", save(P, "t4b.glb")), False))
# T5
P = {"body": U(B((-.6, .6), (-1.95, 1.95), (.2, .8)), B((-.875, .875), (-.85, .85), (.2, .8)), B((-.6, .6), (-.7, 1.5), (.75, 1.5))), "windshield": B((-.5, .5), (-.75, -.69), (.9, 1.4)), "window_rear": B((-.5, .5), (1.49, 1.55), (.9, 1.4)), "bumper_front": B((-.6, .6), (-2, -1.9), (.25, .45)), "bumper_rear": B((-.6, .6), (1.9, 2), (.25, .45))}
for sd, k in ((-1, "l"), (1, "r")):
    f = lambda x0, x1: tuple(sorted((sd * x0, sd * x1)))
    P[f"headlight_{k}"] = B(f(.4, .55), (-1.98, -1.94), (.5, .6)); P[f"taillight_{k}"] = B(f(.4, .55), (1.94, 1.98), (.5, .6)); P[f"mirror_{k}"] = B(f(.59, .95), (-.6, -.5), (.95, 1.05))
    for e, y, w in (("f", -1.25, (-.6, .2)), ("r", 1.25, (.25, 1))):
        x = f(.58, .8); P[f"wheel_{e}{k}"] = U(V.tm(V.cy(.31, "z", (0, 0), *x, 48).rotate((90, 0, 0)).rotate((0, 0, 90)).translate((0, y, .31))))
        m = V.cy(.31, "y", (0, .31), *x, 48); m = V.tm(m.rotate((0, 0, -90)).translate((0, y, 0))); P[f"wheel_{e}{k}"] = m
        P[f"window_{e}{k}"] = B(f(.59, .62), w, (.9, 1.4)); P[f"door_{e}{k}"] = B(f(.86, .89), (w[0], min(w[1], .84)), (.3, .78)); P[f"handle_{e}{k}"] = B(f(.88, .91), (w[1] - .3, w[1] - .2), (.65, .68))
res.append(expect("T5 block car", V.run("T5", save(P, "t5.glb")), True)); w = P["wheel_fl"]; P["wheel_fl"] = P["wheel_fr"]; P["wheel_fr"] = w; res.append(expect("T5 wheels swapped", V.run("T5", save(P, "t5b.glb")), False))
# T6
P = {"plinth": U(B((-3.6, 3.6), (-.9, .9), (0, .2)), B((-3.4, 3.4), (-.7, .7), (.2, .4))), "cornice": B((-3.5, 3.5), (-.45, .45), (3.8, 4.1))}
wall = V.bx((-3.3, 3.3), (-.3, .3), (2.5, 3.8))
for i, x in enumerate((-3, -1, 1, 3), 1): P[f"column_{i}"] = U(B((x - .3, x + .3), (-.3, .3), (.4, .6)), C(.2, "z", (x, 0), .6, 2.3), B((x - .28, x + .28), (-.3, .3), (2.3, 2.5)))
for i, x in enumerate((-2, 0, 2), 1):
    wall -= V.cy(.95, "y", (x, 2.5), -1, 1); a = np.linspace(0, np.pi, 12); st = []
    for q in range(11):
        o = m3.CrossSection([[(r * np.cos(h), r * np.sin(h)) for r, h in ((.8, a[q] + .003), (.96, a[q] + .003), (.96, a[q + 1] - .003), (.8, a[q + 1] - .003))]]); st.append(V.tm(o.extrude(.6).rotate((90, 0, 0)).translate((x, .3, 2.5))))
    P[f"arch_{i}_keystone"] = st.pop(5); P[f"arch_{i}"] = U(*st)
P["wall"] = V.tm(wall)
res.append(expect("T6 arcade", V.run("T6", save(P, "t6.glb")), True)); P["arch_2"] = B((-1, 1), (-.2, .2), (.4, 3)); res.append(expect("T6 blocked bay", V.run("T6", save(P, "t6b.glb")), False))
# T7
S_ = lambda r, c: trimesh.creation.icosphere(2, r).apply_translation(c)
P = {"pedestal": C(.8, "z", (0, 0), 0, .3), "body": S_(.5, (0, .1, .8)), "head": S_(.35, (0, -.1, 1.6)), "snout": S_(.15, (0, -.45, 1.55)), "nose": S_(.05, (0, -.6, 1.55)), "tail": S_(.25, (.4, .5, .5)), "tail_tip": S_(.15, (.6, .6, .7)), "chest": S_(.25, (0, -.25, .9))}
for sd, k in ((-1, "l"), (1, "r")): P[f"ear_{k}"] = B(sorted((sd * .1, sd * .25)), (-.15, -.05), (1.8, 2.4)); P[f"eye_{k}"] = S_(.04, (sd * .15, -.4, 1.7)); P[f"leg_f{k}"] = B(sorted((sd * .1, sd * .25)), (-.45, -.25), (.3, .9))
P["body"].apply_translation([0, 0, .25]); res.append(expect("T7 block fox", V.run("T7", save(P, "t7.glb")), True)); P["ear_l"].apply_translation([-.5, 0, .3]); res.append(expect("T7 floating ear", V.run("T7", save(P, "t7b.glb")), False))
if len(sys.argv) > 1: import shutil; [shutil.copy(p, sys.argv[1]) for p in tmp.glob("*.glb")]
sys.exit(not all(res))
